import unittest
from pathlib import Path
import shutil

from backend.services.interview_prediction_fallback_bank import InterviewPredictionFallbackQuestionBank
from backend.services.interview_prediction_provider import MockPredictionProvider
from backend.services.resume_interview_prediction_service import ResumeInterviewPredictionService
from backend.services.local_resume_import_adapter import build_resume_analysis_input_from_upload
from backend.services.resume_ocr_provider import MockOcrProvider
from backend.config import PROJECT_ROOT


class LocalResumeImportAdapterTests(unittest.IsolatedAsyncioTestCase):
    async def test_builds_analysis_input_from_txt_upload(self) -> None:
        result = await build_resume_analysis_input_from_upload(
            file_name="candidate_resume.txt",
            content_type="text/plain",
            file_bytes="李明\n应聘后端开发\n熟悉 Python 与 FastAPI".encode("utf-8"),
            ocr_provider=MockOcrProvider(),
        )

        self.assertEqual(result["source"], "local_upload")
        self.assertEqual(result["resumeTitle"], "candidate_resume")
        self.assertIn("李明", result["rawText"])
        self.assertEqual(result["metadata"]["filename"], "candidate_resume.txt")


class ResumeInterviewPredictionServiceTests(unittest.IsolatedAsyncioTestCase):
    async def test_runs_two_stage_prediction_with_mock_provider(self) -> None:
        service = ResumeInterviewPredictionService(
            analysis_provider=MockPredictionProvider(),
            prediction_provider=MockPredictionProvider(),
        )

        session = await service.run_prediction(
            {
                "source": "resume_library",
                "resumeId": "resume_001",
                "resumeTitle": "李明-后端简历",
                "rawText": "李明，后端开发方向，做过项目与实习，熟悉 Python、FastAPI、Redis。",
                "structuredResume": {
                    "basicInfo": {"name": "李明", "jobTarget": "后端开发"},
                    "projects": [{"name": "招聘助手", "role": "后端开发", "descriptions": ["负责 FastAPI 服务开发"]}],
                    "internships": [{"company": "星川科技", "role": "后端开发实习生", "descriptions": ["参与接口开发"]}],
                    "skills": [{"name": "Python"}, {"name": "FastAPI"}, {"name": "Redis"}],
                },
            },
            {
                "targetRole": "后端开发",
                "difficulty": "medium",
                "questionCount": 10,
            },
        )

        self.assertEqual(session["resumeId"], "resume_001")
        self.assertEqual(session["targetRole"], "后端开发")
        self.assertTrue(session["analysis"]["profileSummary"])
        self.assertGreaterEqual(len(session["questions"]), 2)
        self.assertEqual(session["questions"][0]["sourceSections"], ["projects"])
        self.assertTrue(session["questions"][0]["referenceAnswer"])

    async def test_review_fills_missing_source_sections(self) -> None:
        class SparseProvider(MockPredictionProvider):
            async def generate_questions(self, resume_input, analysis, config):
                _ = (resume_input, analysis, config)
                return [
                    {
                        "id": "risk_1",
                        "resumeId": "resume_001",
                        "source": "resume_library",
                        "targetRole": "后端开发",
                        "category": "risk",
                        "difficulty": "medium",
                        "question": "你的项目成果描述比较短，面试官可能会怎么追问？",
                        "whyThisQuestion": "简历中结果描述不够完整，容易被要求补充细节。",
                        "sourceSections": [],
                        "sourceEvidence": [],
                        "referenceAnswer": "先承认简历里写得偏简短，再补充背景、职责、难点和结果。",
                        "bonusPoints": [],
                        "followUps": [],
                        "tags": [],
                    }
                ]

        service = ResumeInterviewPredictionService(
            analysis_provider=MockPredictionProvider(),
            prediction_provider=SparseProvider(),
        )

        session = await service.run_prediction(
            {
                "source": "resume_library",
                "resumeId": "resume_001",
                "resumeTitle": "李明-后端简历",
                "rawText": "简历结果描述较短。",
            },
            {"targetRole": "后端开发", "difficulty": "medium", "questionCount": 10},
        )

        self.assertEqual(session["questions"][0]["sourceSections"], ["personalInfo"])
        self.assertEqual(session["questions"][0]["sourceEvidence"], ["简历中存在相关经历或关键词"])

    async def test_falls_back_to_markdown_question_bank_when_ai_returns_zero_questions(self) -> None:
        class EmptyQuestionProvider(MockPredictionProvider):
            async def generate_questions(self, resume_input, analysis, config):
                _ = (resume_input, analysis, config)
                return []

        root = PROJECT_ROOT / ".tmp_test_interview_prediction_fallback"
        if root.exists():
            shutil.rmtree(root, ignore_errors=True)
        try:
            role_dir = root / "frontend_development" / "01_technical"
            role_dir.mkdir(parents=True, exist_ok=True)
            (role_dir / "easy.md").write_text(
                """## Q001

* role: frontend_development
* category: technical
* difficulty: easy
* tags: JavaScript, 浏览器, 基础

### question

请你讲一下浏览器事件循环，以及宏任务和微任务的执行顺序。

### answer_points

* 先说明主线程、调用栈和任务队列的关系
* 每轮宏任务执行结束后会清空当前微任务队列
* Promise 回调通常属于微任务，setTimeout 回调通常属于宏任务
* 回答时最好结合真实场景说明页面渲染与任务调度的关系

### follow_up

* requestAnimationFrame 在这个流程里如何理解？
* 为什么有些异步逻辑看起来比 setTimeout 更早执行？
""",
                encoding="utf-8",
            )

            service = ResumeInterviewPredictionService(
                analysis_provider=MockPredictionProvider(),
                prediction_provider=EmptyQuestionProvider(),
                fallback_question_bank=InterviewPredictionFallbackQuestionBank(root),
            )

            session = await service.run_prediction(
                {
                    "source": "resume_library",
                    "resumeId": "resume_frontend_001",
                    "resumeTitle": "前端简历",
                    "rawText": "熟悉 JavaScript、Vue、浏览器原理和页面性能优化。",
                    "structuredResume": {
                        "skills": [{"name": "JavaScript"}, {"name": "Vue"}],
                        "projects": [{"name": "运营后台", "role": "前端开发"}],
                    },
                },
                {
                    "targetRole": "前端开发",
                    "difficulty": "medium",
                    "questionCount": 10,
                },
            )

            self.assertEqual(len(session["questions"]), 1)
            self.assertEqual(session["questions"][0]["category"], "skill")
            self.assertTrue(session["questions"][0]["referenceAnswer"])
            self.assertTrue(session["questions"][0]["whyThisQuestion"])
        finally:
            shutil.rmtree(root, ignore_errors=True)

    async def test_raises_clear_error_when_no_ai_questions_and_no_fallback_items(self) -> None:
        class EmptyQuestionProvider(MockPredictionProvider):
            async def generate_questions(self, resume_input, analysis, config):
                _ = (resume_input, analysis, config)
                return []

        root = PROJECT_ROOT / ".tmp_test_interview_prediction_empty"
        if root.exists():
            shutil.rmtree(root, ignore_errors=True)
        root.mkdir(parents=True, exist_ok=True)
        try:
            service = ResumeInterviewPredictionService(
                analysis_provider=MockPredictionProvider(),
                prediction_provider=EmptyQuestionProvider(),
                fallback_question_bank=InterviewPredictionFallbackQuestionBank(root),
            )

            with self.assertRaisesRegex(RuntimeError, "未生成可用押题结果"):
                await service.run_prediction(
                    {
                        "source": "resume_library",
                        "resumeId": "resume_frontend_001",
                        "resumeTitle": "前端简历",
                        "rawText": "熟悉 JavaScript、Vue、浏览器原理。",
                    },
                    {
                        "targetRole": "前端开发",
                        "difficulty": "medium",
                        "questionCount": 10,
                    },
                )
        finally:
            shutil.rmtree(root, ignore_errors=True)

    async def test_tops_up_prediction_result_to_fifty_questions(self) -> None:
        class SparseQuestionProvider(MockPredictionProvider):
            async def generate_questions(self, resume_input, analysis, config):
                _ = (resume_input, analysis, config)
                base_questions = await super().generate_questions(resume_input, analysis, config)
                return base_questions[:2]

        root = PROJECT_ROOT / ".tmp_test_interview_prediction_topup"
        if root.exists():
            shutil.rmtree(root, ignore_errors=True)
        try:
            role_dir = root / "cybersecurity" / "01_technical"
            role_dir.mkdir(parents=True, exist_ok=True)
            blocks = []
            for index in range(1, 61):
                blocks.append(
                    f"""## Q{index:03d}

* role: cybersecurity
* category: technical
* difficulty: medium
* tags: 渗透测试, Linux, 漏洞分析

### question

请说明第 {index} 个安全场景中你会如何确认问题、判断影响面并完成修复闭环？
### answer_points

* 先描述如何定位入口、日志和关键告警信号
* 说明排查路径、验证方式和风险控制
* 补充修复后的复盘、加固和监控方案
### follow_up

* 如果影响面扩大，你会如何止损？
* 如何向面试官证明这不是纸上谈兵？
"""
                )
            (role_dir / "medium.md").write_text("\n".join(blocks), encoding="utf-8")

            service = ResumeInterviewPredictionService(
                analysis_provider=MockPredictionProvider(),
                prediction_provider=SparseQuestionProvider(),
                fallback_question_bank=InterviewPredictionFallbackQuestionBank(root),
            )

            session = await service.run_prediction(
                {
                    "source": "resume_library",
                    "resumeId": "resume_cyber_001",
                    "resumeTitle": "网络安全简历",
                    "rawText": "熟悉 Burp Suite、Nmap、Linux、漏洞扫描和渗透测试流程。",
                    "structuredResume": {
                        "skills": [{"name": "Burp Suite"}, {"name": "Nmap"}, {"name": "Linux"}],
                        "projects": [{"name": "内网攻防演练", "role": "渗透测试"}],
                    },
                },
                {
                    "targetRole": "安全工程师",
                    "difficulty": "medium",
                    "questionCount": 50,
                },
            )

            self.assertEqual(len(session["questions"]), 50)
            self.assertGreaterEqual(
                len([item for item in session["questions"] if str(item["id"]).startswith("fallback_")]),
                40,
            )
        finally:
            shutil.rmtree(root, ignore_errors=True)

    async def test_infers_core_tech_stack_when_analysis_provider_returns_empty_stack(self) -> None:
        class EmptyAnalysisProvider(MockPredictionProvider):
            async def analyze_resume(self, resume_input, config):
                _ = (resume_input, config)
                return {
                    "profileSummary": "",
                    "strengths": [],
                    "risks": [],
                    "coreTechStack": [],
                    "interviewPredictionPlan": {
                        "projectCount": 0,
                        "skillCount": 0,
                        "internshipCount": 0,
                        "riskCount": 0,
                        "behavioralCount": 0,
                    },
                }

        service = ResumeInterviewPredictionService(
            analysis_provider=EmptyAnalysisProvider(),
            prediction_provider=MockPredictionProvider(),
        )

        analysis = await service.analyze_resume(
            {
                "source": "resume_library",
                "resumeId": "resume_cyber_002",
                "resumeTitle": "安全简历",
                "rawText": "负责渗透测试、漏洞扫描、Burp Suite 与 Nmap 使用。",
                "structuredResume": {
                    "skills": [{"name": "Burp Suite"}, {"name": "Nmap"}, {"name": "Linux"}],
                },
            },
            {
                "targetRole": "安全工程师",
                "difficulty": "medium",
                "questionCount": 50,
            },
        )

        self.assertTrue(analysis["coreTechStack"])
        self.assertTrue({"Burp Suite", "Nmap", "Linux"}.intersection(set(analysis["coreTechStack"])))


if __name__ == "__main__":
    unittest.main()
