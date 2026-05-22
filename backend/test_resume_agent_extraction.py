import json
import unittest

from backend.services.resume_agent import ResumeAgent, review_extraction_payload


class ReviewExtractionPayloadTests(unittest.TestCase):
    def test_preserves_project_name_verbatim(self) -> None:
        reviewed = review_extraction_payload(
            {
                "projects": [
                    {
                        "name": "项目名称：星河招聘助手",
                        "role": "后端开发",
                        "date": "2024.03 - 2024.06",
                        "descriptions": ["负责 FastAPI 检索链路开发"],
                    }
                ]
            }
        )

        self.assertEqual(reviewed["projects"][0]["name"], "星河招聘助手")

    def test_preserves_major_name_verbatim(self) -> None:
        reviewed = review_extraction_payload(
            {
                "education": [
                    {
                        "school": "华东理工大学",
                        "major": "专业名称：信息与计算科学",
                        "degree": "本科",
                        "start": "2021.09",
                        "end": "2025.06",
                    }
                ]
            }
        )

        self.assertEqual(reviewed["education"][0]["major"], "信息与计算科学")

    def test_filters_placeholder_school_label_from_education(self) -> None:
        reviewed = review_extraction_payload(
            {
                "education": [
                    {
                        "school": "学校名称",
                        "major": "信息安全",
                        "degree": "本科",
                        "date": "2024.09 - 2028.06",
                    }
                ]
            }
        )

        self.assertEqual(
            reviewed["education"][0],
            {
                "school": "",
                "major": "信息安全",
                "degree": "本科",
                "date": "2024.09 - 2028.06",
            },
        )

    def test_filters_summary_pollution_from_experience_descriptions(self) -> None:
        reviewed = review_extraction_payload(
            {
                "projects": [
                    {
                        "name": "星河招聘助手",
                        "role": "后端开发",
                        "date": "2024.03 - 2024.06",
                        "descriptions": [
                            "负责 FastAPI 与 RAG 检索链路开发，并将响应耗时降低 35%",
                            "持续成长",
                            "学习能力强",
                            "团队协作意识强",
                        ],
                    }
                ]
            }
        )

        self.assertEqual(
            reviewed["projects"][0]["descriptions"],
            ["负责 FastAPI 与 RAG 检索链路开发，并将响应耗时降低 35%"],
        )
        self.assertTrue(any("已被隔离" in warning for warning in reviewed["warnings"]))

    def test_keeps_date_range_from_start_and_end(self) -> None:
        reviewed = review_extraction_payload(
            {
                "internships": [
                    {
                        "company": "上海星川科技有限公司",
                        "role": "后端开发实习生",
                        "start": "2024.06",
                        "end": "2024.09",
                        "descriptions": ["参与接口开发"],
                    }
                ]
            }
        )

        self.assertEqual(reviewed["internships"][0]["date"], "2024.06 - 2024.09")

    def test_separates_honors_and_skills(self) -> None:
        reviewed = review_extraction_payload(
            {
                "honors": ["全国大学生数学建模竞赛二等奖", "Python"],
                "skills": ["FastAPI", {"items": ["Redis"]}, "软考中级"],
            }
        )

        self.assertCountEqual(reviewed["honors"], ["全国大学生数学建模竞赛二等奖", "软考中级"])
        self.assertCountEqual([item["name"] for item in reviewed["skills"]], ["FastAPI", "Redis", "Python"])

    def test_filters_skill_commands_and_honor_statements_from_skills(self) -> None:
        reviewed = review_extraction_payload(
            {
                "honors": [],
                "skills": ["\u5220\u9664\u6280\u80fd\u7b2c\u4e00\u4e2a", "\u6211\u83b7\u5f97\u8fc7CISP-PTE\u548cCISP-IRE", "FastAPI"],
            }
        )

        self.assertEqual([item["displayText"] for item in reviewed["skills"]], ["FastAPI"])

    def test_routes_campus_entries_out_of_project_section(self) -> None:
        reviewed = review_extraction_payload(
            {
                "projects": [
                    {
                        "name": "学生会技术部",
                        "role": "部长",
                        "date": "2022.09 - 2023.06",
                        "descriptions": ["组织校园官网维护与招新活动"],
                    }
                ]
            }
        )

        self.assertEqual(reviewed["projects"], [])
        self.assertEqual(reviewed["campusExperiences"][0]["organization"], "学生会技术部")


class _FakeMessage:
    def __init__(self, content: str) -> None:
        self.content = content


class _FakeChoice:
    def __init__(self, content: str) -> None:
        self.message = _FakeMessage(content)


class _FakeResponse:
    def __init__(self, content: str) -> None:
        self.choices = [_FakeChoice(content)]


class ResumeAgentPipelineTests(unittest.IsolatedAsyncioTestCase):
    async def test_handle_turn_updates_candidate_and_uses_json_mode(self) -> None:
        captured: dict[str, object] = {}
        extractor_payload = {
            "personalInfo": {"name": "李明", "jobTarget": "后端开发工程师", "city": "上海"},
            "education": [
                {
                    "school": "华东理工大学",
                    "major": "信息与计算科学",
                    "degree": "本科",
                    "start": "2021.09",
                    "end": "2025.06",
                }
            ],
            "projects": [
                {
                    "name": "项目名称：星河招聘助手",
                    "role": "后端开发",
                    "start": "2024.03",
                    "end": "2024.06",
                    "descriptions": [
                        "负责 FastAPI 与 RAG 检索链路开发",
                        "持续成长",
                    ],
                }
            ],
            "honors": ["全国大学生数学建模竞赛二等奖", "Python"],
            "skills": ["FastAPI", "Redis"],
            "pendingQuestions": ["项目“星河招聘助手”的量化结果还不完整，请补充关键指标。"],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat(**kwargs):
            captured.update(kwargs)
            return _FakeResponse(json.dumps(extractor_payload, ensure_ascii=False))

        agent = ResumeAgent(llm_chat=fake_llm_chat)
        result = await agent.handle_turn(
            user_text=(
                "我叫李明，想投后端开发工程师。"
                "教育经历是华东理工大学信息与计算科学本科，2021.09 到 2025.06。"
                "项目叫星河招聘助手，2024.03 到 2024.06，我负责 FastAPI 与 RAG 检索链路开发。"
            ),
            confirmed_resume={},
            candidate_resume=None,
            preview_resume_source="confirmed",
            target_jd="后端开发工程师，要求熟悉 Python、FastAPI、Redis。",
            history=[{"role": "assistant", "content": "请补充项目名称和时间区间。"}],
        )

        self.assertEqual(captured["temperature"], 0.05)
        self.assertEqual(captured["response_format"], {"type": "json_object"})
        self.assertIn("简历信息提取器", captured["messages"][0]["content"])
        self.assertTrue(result["candidate_updated"])
        self.assertEqual(result["preview_resume_source"], "candidate")
        self.assertIn("projects", result["changed_sections"])
        self.assertEqual(result["candidate_resume"]["projects"][0]["name"], "星河招聘助手")
        self.assertEqual(
            result["candidate_resume"]["education"][0]["date"],
            "2021.09 - 2025.06",
        )
        self.assertIn("全国大学生数学建模竞赛二等奖", result["candidate_resume"]["honors"])
        self.assertIn("Python", [item["name"] for item in result["candidate_resume"]["skills"]])
        self.assertTrue(any("已被隔离" in warning for warning in result["warnings"]))

    async def test_handle_turn_supplements_obvious_name_when_model_returns_nulls(self) -> None:
        empty_payload = {
            "personalInfo": {
                "name": None,
                "jobTarget": None,
                "phone": None,
                "email": None,
                "city": None,
                "summary": None,
            },
            "education": [],
            "internships": [],
            "workExperiences": [],
            "projects": [],
            "campusExperiences": [],
            "honors": [],
            "skills": [],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat(**kwargs):
            return _FakeResponse(json.dumps(empty_payload, ensure_ascii=False))

        agent = ResumeAgent(llm_chat=fake_llm_chat)
        result = await agent.handle_turn(
            user_text="我叫丁旭阳",
            confirmed_resume={},
            candidate_resume=None,
            preview_resume_source="confirmed",
            target_jd="",
            history=[],
        )

        self.assertTrue(result["candidate_updated"])
        self.assertEqual(result["preview_resume_source"], "candidate")
        self.assertEqual(result["candidate_resume"]["personalInfo"]["name"], "丁旭阳")
        self.assertIn("personalInfo", result["changed_sections"])

    async def test_handle_turn_supplements_education_when_model_returns_nulls(self) -> None:
        empty_payload = {
            "personalInfo": {
                "name": None,
                "jobTarget": None,
                "phone": None,
                "email": None,
                "city": None,
                "summary": None,
            },
            "education": [],
            "internships": [],
            "workExperiences": [],
            "projects": [],
            "campusExperiences": [],
            "honors": [],
            "skills": [],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat(**kwargs):
            return _FakeResponse(json.dumps(empty_payload, ensure_ascii=False))

        agent = ResumeAgent(llm_chat=fake_llm_chat)
        result = await agent.handle_turn(
            user_text="\u6211\u7684\u672c\u79d1\u662f\u5357\u4eac\u4fe1\u606f\u5de5\u7a0b\u5927\u5b66",
            confirmed_resume={},
            candidate_resume=None,
            preview_resume_source="confirmed",
            target_jd="",
            history=[],
        )

        self.assertTrue(result["candidate_updated"])
        self.assertEqual(result["preview_resume_source"], "candidate")
        self.assertIn("education", result["changed_sections"])
        self.assertEqual(
            result["candidate_resume"]["education"][0]["school"],
            "\u5357\u4eac\u4fe1\u606f\u5de5\u7a0b\u5927\u5b66",
        )
        self.assertEqual(result["candidate_resume"]["education"][0]["degree"], "\u672c\u79d1")
        self.assertEqual(result["pending_questions"], [])

    async def test_handle_turn_merges_school_and_major_sentence_into_existing_education(self) -> None:
        empty_payload = {
            "personalInfo": {
                "name": None,
                "jobTarget": None,
                "phone": None,
                "email": None,
                "city": None,
                "summary": None,
            },
            "education": [],
            "internships": [],
            "workExperiences": [],
            "projects": [],
            "campusExperiences": [],
            "honors": [],
            "skills": [],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat(**kwargs):
            return _FakeResponse(json.dumps(empty_payload, ensure_ascii=False))

        agent = ResumeAgent(llm_chat=fake_llm_chat)
        result = await agent.handle_turn(
            user_text="\u6211\u5c31\u8bfb\u4e8e\u5357\u4eac\u4fe1\u606f\u5de5\u7a0b\u5927\u5b66\u4fe1\u606f\u5b89\u5168\u4e13\u4e1a",
            confirmed_resume={
                "education": [
                    {
                        "school": "\u5357\u4eac\u4fe1\u606f\u5de5\u7a0b\u5927\u5b66",
                        "major": "",
                        "degree": "\u672c\u79d1",
                        "date": "",
                    }
                ]
            },
            candidate_resume=None,
            preview_resume_source="confirmed",
            target_jd="",
            history=[],
        )

        self.assertEqual(len(result["candidate_resume"]["education"]), 1)
        self.assertEqual(
            result["candidate_resume"]["education"][0],
            {
                "school": "\u5357\u4eac\u4fe1\u606f\u5de5\u7a0b\u5927\u5b66",
                "major": "\u4fe1\u606f\u5b89\u5168",
                "degree": "\u672c\u79d1",
                "date": "",
            },
        )

    async def test_handle_turn_merges_major_only_sentence_into_existing_education(self) -> None:
        empty_payload = {
            "personalInfo": {
                "name": None,
                "jobTarget": None,
                "phone": None,
                "email": None,
                "city": None,
                "summary": None,
            },
            "education": [],
            "internships": [],
            "workExperiences": [],
            "projects": [],
            "campusExperiences": [],
            "honors": [],
            "skills": [],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat(**kwargs):
            return _FakeResponse(json.dumps(empty_payload, ensure_ascii=False))

        agent = ResumeAgent(llm_chat=fake_llm_chat)
        result = await agent.handle_turn(
            user_text="我的专业是信息安全",
            confirmed_resume={
                "education": [
                    {
                        "school": "\u5357\u4eac\u4fe1\u606f\u5de5\u7a0b\u5927\u5b66",
                        "major": "",
                        "degree": "\u672c\u79d1",
                        "date": "2024.9 - 2028.6",
                    }
                ]
            },
            candidate_resume=None,
            preview_resume_source="confirmed",
            target_jd="",
            history=[],
        )

        self.assertEqual(len(result["candidate_resume"]["education"]), 1)
        self.assertEqual(
            result["candidate_resume"]["education"][0],
            {
                "school": "\u5357\u4eac\u4fe1\u606f\u5de5\u7a0b\u5927\u5b66",
                "major": "\u4fe1\u606f\u5b89\u5168",
                "degree": "\u672c\u79d1",
                "date": "2024.9 - 2028.6",
            },
        )

    async def test_handle_turn_collapses_placeholder_school_entry_into_existing_education(self) -> None:
        placeholder_payload = {
            "personalInfo": {
                "name": None,
                "jobTarget": None,
                "phone": None,
                "email": None,
                "city": None,
                "summary": None,
            },
            "education": [
                {
                    "school": "学校名称",
                    "major": "信息安全",
                    "degree": None,
                    "date": None,
                }
            ],
            "internships": [],
            "workExperiences": [],
            "projects": [],
            "campusExperiences": [],
            "honors": [],
            "skills": [],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat(**kwargs):
            return _FakeResponse(json.dumps(placeholder_payload, ensure_ascii=False))

        agent = ResumeAgent(llm_chat=fake_llm_chat)
        result = await agent.handle_turn(
            user_text="我的专业是信息安全",
            confirmed_resume={
                "education": [
                    {
                        "school": "\u5357\u4eac\u4fe1\u606f\u5de5\u7a0b\u5927\u5b66",
                        "major": "",
                        "degree": "\u672c\u79d1",
                        "date": "2024.9 - 2028.6",
                    }
                ]
            },
            candidate_resume=None,
            preview_resume_source="confirmed",
            target_jd="",
            history=[],
        )

        self.assertEqual(len(result["candidate_resume"]["education"]), 1)
        self.assertEqual(
            result["candidate_resume"]["education"][0],
            {
                "school": "\u5357\u4eac\u4fe1\u606f\u5de5\u7a0b\u5927\u5b66",
                "major": "\u4fe1\u606f\u5b89\u5168",
                "degree": "\u672c\u79d1",
                "date": "2024.9 - 2028.6",
            },
        )

    async def test_handle_turn_supplements_project_fields_when_model_returns_nulls(self) -> None:
        empty_payload = {
            "personalInfo": {
                "name": None,
                "jobTarget": None,
                "phone": None,
                "email": None,
                "city": None,
                "summary": None,
            },
            "education": [],
            "internships": [],
            "workExperiences": [],
            "projects": [],
            "campusExperiences": [],
            "honors": [],
            "skills": [],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat(**kwargs):
            return _FakeResponse(json.dumps(empty_payload, ensure_ascii=False))

        agent = ResumeAgent(llm_chat=fake_llm_chat)
        result = await agent.handle_turn(
            user_text="我有项目经历叫做上海某公司护网行动，时间在2025.6，我担任的角色是蓝队研判",
            confirmed_resume={},
            candidate_resume=None,
            preview_resume_source="confirmed",
            target_jd="",
            history=[],
        )

        self.assertTrue(result["candidate_updated"])
        self.assertEqual(result["preview_resume_source"], "candidate")
        self.assertIn("projects", result["changed_sections"])
        self.assertEqual(result["candidate_resume"]["projects"][0]["name"], "上海某公司护网行动")
        self.assertEqual(result["candidate_resume"]["projects"][0]["role"], "蓝队研判")
        self.assertEqual(result["candidate_resume"]["projects"][0]["date"], "2025.6")

    async def test_handle_turn_normalizes_project_fields_from_natural_sentence(self) -> None:
        empty_payload = {
            "personalInfo": {
                "name": None,
                "jobTarget": None,
                "phone": None,
                "email": None,
                "city": None,
                "summary": None,
            },
            "education": [],
            "internships": [],
            "workExperiences": [],
            "projects": [],
            "campusExperiences": [],
            "honors": [],
            "skills": [],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat(**kwargs):
            return _FakeResponse(json.dumps(empty_payload, ensure_ascii=False))

        agent = ResumeAgent(llm_chat=fake_llm_chat)
        result = await agent.handle_turn(
            user_text="我有项目经历，我于2025.6在上海某单位进行护网行动，我担任的是蓝队研判",
            confirmed_resume={},
            candidate_resume=None,
            preview_resume_source="confirmed",
            target_jd="",
            history=[],
        )

        self.assertTrue(result["candidate_updated"])
        self.assertEqual(result["preview_resume_source"], "candidate")
        self.assertEqual(result["candidate_resume"]["projects"][0]["name"], "上海某单位护网行动")
        self.assertEqual(result["candidate_resume"]["projects"][0]["role"], "蓝队研判")
        self.assertEqual(result["candidate_resume"]["projects"][0]["date"], "2025.6")

    async def test_handle_turn_repairs_noisy_project_item_from_partial_model_output(self) -> None:
        partial_payload = {
            "personalInfo": {
                "name": None,
                "jobTarget": None,
                "phone": None,
                "email": None,
                "city": None,
                "summary": None,
            },
            "education": [],
            "internships": [],
            "workExperiences": [],
            "projects": [
                {
                    "name": "经历",
                    "role": "的是蓝队研判",
                    "date": "",
                    "descriptions": [],
                }
            ],
            "campusExperiences": [],
            "honors": [],
            "skills": [],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat(**kwargs):
            return _FakeResponse(json.dumps(partial_payload, ensure_ascii=False))

        agent = ResumeAgent(llm_chat=fake_llm_chat)
        result = await agent.handle_turn(
            user_text="我有项目经历，我于2025.6在上海某单位进行护网行动，我担任的是蓝队研判",
            confirmed_resume={},
            candidate_resume=None,
            preview_resume_source="confirmed",
            target_jd="",
            history=[],
        )

        self.assertEqual(result["candidate_resume"]["projects"][0]["name"], "上海某单位护网行动")
        self.assertEqual(result["candidate_resume"]["projects"][0]["role"], "蓝队研判")
        self.assertEqual(result["candidate_resume"]["projects"][0]["date"], "2025.6")

    async def test_handle_turn_merges_project_role_followup_into_existing_project(self) -> None:
        partial_payload = {
            "personalInfo": {
                "name": None,
                "jobTarget": None,
                "phone": None,
                "email": None,
                "city": None,
                "summary": None,
            },
            "education": [],
            "internships": [],
            "workExperiences": [],
            "projects": [
                {
                    "name": "中的角色是蓝队监测",
                    "role": "蓝队监测",
                    "date": None,
                    "descriptions": [],
                }
            ],
            "campusExperiences": [],
            "honors": [],
            "skills": [],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat(**kwargs):
            return _FakeResponse(json.dumps(partial_payload, ensure_ascii=False))

        agent = ResumeAgent(llm_chat=fake_llm_chat)
        result = await agent.handle_turn(
            user_text="我在项目中的角色是蓝队监测",
            confirmed_resume={
                "projects": [
                    {
                        "name": "上海某公司护网行动",
                        "role": "",
                        "date": "2025.6",
                        "descriptions": [],
                    }
                ]
            },
            candidate_resume=None,
            preview_resume_source="confirmed",
            target_jd="",
            history=[
                {
                    "role": "assistant",
                    "content": "项目经历「上海某公司护网行动」的角色信息还不完整，请补充你在该项目中的具体角色。",
                }
            ],
        )

        self.assertEqual(len(result["candidate_resume"]["projects"]), 1)
        self.assertEqual(
            result["candidate_resume"]["projects"][0],
            {
                "name": "上海某公司护网行动",
                "role": "蓝队监测",
                "date": "2025.6",
                "descriptions": [],
            },
        )

    async def test_handle_turn_normalizes_job_target_prefix_words(self) -> None:
        empty_payload = {
            "personalInfo": {
                "name": None,
                "jobTarget": None,
                "phone": None,
                "email": None,
                "city": None,
                "summary": None,
            },
            "education": [],
            "internships": [],
            "workExperiences": [],
            "projects": [],
            "campusExperiences": [],
            "honors": [],
            "skills": [],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat(**kwargs):
            return _FakeResponse(json.dumps(empty_payload, ensure_ascii=False))

        agent = ResumeAgent(llm_chat=fake_llm_chat)
        result = await agent.handle_turn(
            user_text="我的目标岗位就是渗透测试工程师",
            confirmed_resume={},
            candidate_resume=None,
            preview_resume_source="confirmed",
            target_jd="",
            history=[],
        )

        self.assertTrue(result["candidate_updated"])
        self.assertEqual(result["preview_resume_source"], "candidate")
        self.assertEqual(result["candidate_resume"]["personalInfo"]["jobTarget"], "渗透测试工程师")
        self.assertIn("personalInfo", result["changed_sections"])

    async def test_handle_turn_supplements_skills_from_natural_sentence(self) -> None:
        empty_payload = {
            "personalInfo": {
                "name": None,
                "jobTarget": None,
                "phone": None,
                "email": None,
                "city": None,
                "summary": None,
            },
            "education": [],
            "internships": [],
            "workExperiences": [],
            "projects": [],
            "campusExperiences": [],
            "honors": [],
            "skills": [],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat(**kwargs):
            return _FakeResponse(json.dumps(empty_payload, ensure_ascii=False))

        agent = ResumeAgent(llm_chat=fake_llm_chat)
        result = await agent.handle_turn(
            user_text="skills: burpsuite, nmap, ffuf",
            confirmed_resume={},
            candidate_resume=None,
            preview_resume_source="confirmed",
            target_jd="",
            history=[],
        )

        self.assertTrue(result["candidate_updated"])
        self.assertEqual(result["preview_resume_source"], "candidate")
        self.assertIn("skills", result["changed_sections"])
        self.assertEqual(
            [item["displayText"] for item in result["candidate_resume"]["skills"]],
            ["burpsuite, nmap, ffuf"],
        )
        self.assertTrue(all(item["rawText"] == item["displayText"] for item in result["candidate_resume"]["skills"]))

    async def test_handle_turn_treats_semicolon_clauses_as_single_skills(self) -> None:
        empty_payload = {
            "personalInfo": {
                "name": None,
                "jobTarget": None,
                "phone": None,
                "email": None,
                "city": None,
                "summary": None,
            },
            "education": [],
            "internships": [],
            "workExperiences": [],
            "projects": [],
            "campusExperiences": [],
            "honors": [],
            "skills": [],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat(**kwargs):
            return _FakeResponse(json.dumps(empty_payload, ensure_ascii=False))

        agent = ResumeAgent(llm_chat=fake_llm_chat)
        result = await agent.handle_turn(
            user_text=(
                "我熟悉OWASPTOP10漏洞的基本原理和使用；"
                "我熟悉burpsuite、nmap、ffuf等网络安全工具；"
                "我熟悉linux和windows操作系统；"
                "我熟悉渗透测试的流程，包括信息搜集、内网渗透、权限提升"
            ),
            confirmed_resume={},
            candidate_resume=None,
            preview_resume_source="confirmed",
            target_jd="",
            history=[],
        )

        self.assertTrue(result["candidate_updated"])
        self.assertEqual(result["preview_resume_source"], "candidate")
        self.assertIn("skills", result["changed_sections"])
        self.assertEqual(len(result["candidate_resume"]["skills"]), 4)
        self.assertTrue(
            all(item["displayText"] == item["rawText"] for item in result["candidate_resume"]["skills"])
        )

    async def test_handle_turn_preserves_full_descriptive_skill_sentence(self) -> None:
        empty_payload = {
            "personalInfo": {
                "name": None,
                "jobTarget": None,
                "phone": None,
                "email": None,
                "city": None,
                "summary": None,
            },
            "education": [],
            "internships": [],
            "workExperiences": [],
            "projects": [],
            "campusExperiences": [],
            "honors": [],
            "skills": [],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat(**kwargs):
            return _FakeResponse(json.dumps(empty_payload, ensure_ascii=False))

        agent = ResumeAgent(llm_chat=fake_llm_chat)
        skill_sentence = "我熟悉burpsuite、nmap、sqlmap等网络安全工具的使用"
        result = await agent.handle_turn(
            user_text=skill_sentence,
            confirmed_resume={},
            candidate_resume=None,
            preview_resume_source="confirmed",
            target_jd="",
            history=[],
        )

        self.assertTrue(result["candidate_updated"])
        self.assertIn("skills", result["changed_sections"])
        self.assertEqual(len(result["candidate_resume"]["skills"]), 1)
        self.assertEqual(result["candidate_resume"]["skills"][0]["displayText"], skill_sentence)
        self.assertEqual(result["candidate_resume"]["skills"][0]["rawText"], skill_sentence)
        self.assertEqual(result["candidate_resume"]["skills"][0]["rawEvidence"], [skill_sentence])

    async def test_handle_turn_collapses_sentence_and_split_skill_names(self) -> None:
        extractor_payload = {
            "personalInfo": {
                "name": None,
                "jobTarget": None,
                "phone": None,
                "email": None,
                "city": None,
                "summary": None,
            },
            "education": [],
            "internships": [],
            "workExperiences": [],
            "projects": [],
            "campusExperiences": [],
            "honors": [],
            "skills": ["burpsuite", "nmap", "sqlmap"],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat(**kwargs):
            return _FakeResponse(json.dumps(extractor_payload, ensure_ascii=False))

        agent = ResumeAgent(llm_chat=fake_llm_chat)
        skill_sentence = "我熟悉burpsuite、nmap、sqlmap等网络安全工具的使用"
        result = await agent.handle_turn(
            user_text=skill_sentence,
            confirmed_resume={},
            candidate_resume=None,
            preview_resume_source="confirmed",
            target_jd="",
            history=[],
        )

        self.assertTrue(result["candidate_updated"])
        self.assertIn("skills", result["changed_sections"])
        self.assertEqual(len(result["candidate_resume"]["skills"]), 1)
        self.assertEqual(result["candidate_resume"]["skills"][0]["displayText"], skill_sentence)
        self.assertEqual(result["candidate_resume"]["skills"][0]["rawText"], skill_sentence)

    async def test_handle_turn_example_preserves_penetration_testing_sentence(self) -> None:
        empty_payload = {
            "personalInfo": {
                "name": None,
                "jobTarget": None,
                "phone": None,
                "email": None,
                "city": None,
                "summary": None,
            },
            "education": [],
            "internships": [],
            "workExperiences": [],
            "projects": [],
            "campusExperiences": [],
            "honors": [],
            "skills": [],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat(**kwargs):
            return _FakeResponse(json.dumps(empty_payload, ensure_ascii=False))

        agent = ResumeAgent(llm_chat=fake_llm_chat)
        skill_sentence = "\u6211\u719f\u6089\u6e17\u900f\u6d4b\u8bd5\u6d41\u7a0b"
        result = await agent.handle_turn(
            user_text=skill_sentence,
            confirmed_resume={},
            candidate_resume=None,
            preview_resume_source="confirmed",
            target_jd="",
            history=[],
        )

        self.assertEqual([item["displayText"] for item in result["candidate_resume"]["skills"]], [skill_sentence])

    async def test_handle_turn_example_preserves_vulnerability_principle_sentence(self) -> None:
        empty_payload = {
            "personalInfo": {
                "name": None,
                "jobTarget": None,
                "phone": None,
                "email": None,
                "city": None,
                "summary": None,
            },
            "education": [],
            "internships": [],
            "workExperiences": [],
            "projects": [],
            "campusExperiences": [],
            "honors": [],
            "skills": [],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat(**kwargs):
            return _FakeResponse(json.dumps(empty_payload, ensure_ascii=False))

        agent = ResumeAgent(llm_chat=fake_llm_chat)
        skill_sentence = "\u6211\u660e\u767d\u6f0f\u6d1e\u539f\u7406"
        result = await agent.handle_turn(
            user_text=skill_sentence,
            confirmed_resume={},
            candidate_resume=None,
            preview_resume_source="confirmed",
            target_jd="",
            history=[],
        )

        self.assertEqual([item["displayText"] for item in result["candidate_resume"]["skills"]], [skill_sentence])

    async def test_handle_turn_example_splits_semicolon_skill_sentences(self) -> None:
        empty_payload = {
            "personalInfo": {
                "name": None,
                "jobTarget": None,
                "phone": None,
                "email": None,
                "city": None,
                "summary": None,
            },
            "education": [],
            "internships": [],
            "workExperiences": [],
            "projects": [],
            "campusExperiences": [],
            "honors": [],
            "skills": [],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat(**kwargs):
            return _FakeResponse(json.dumps(empty_payload, ensure_ascii=False))

        agent = ResumeAgent(llm_chat=fake_llm_chat)
        skill_segments = [
            "\u6211\u719f\u6089\u6e17\u900f\u6d4b\u8bd5\u6d41\u7a0b",
            "\u6211\u660e\u767d\u6f0f\u6d1e\u539f\u7406",
            "\u6211\u4f1a\u4f7f\u7528 Burp Suite \u8fdb\u884c\u57fa\u7840\u6293\u5305\u548c\u8bf7\u6c42\u5206\u6790",
        ]
        result = await agent.handle_turn(
            user_text="；".join(skill_segments),
            confirmed_resume={},
            candidate_resume=None,
            preview_resume_source="confirmed",
            target_jd="",
            history=[],
        )

        self.assertEqual([item["displayText"] for item in result["candidate_resume"]["skills"]], skill_segments)
        self.assertEqual([item["rawText"] for item in result["candidate_resume"]["skills"]], skill_segments)

    async def test_handle_turn_example_preserves_linux_sentence(self) -> None:
        empty_payload = {
            "personalInfo": {
                "name": None,
                "jobTarget": None,
                "phone": None,
                "email": None,
                "city": None,
                "summary": None,
            },
            "education": [],
            "internships": [],
            "workExperiences": [],
            "projects": [],
            "campusExperiences": [],
            "honors": [],
            "skills": [],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat(**kwargs):
            return _FakeResponse(json.dumps(empty_payload, ensure_ascii=False))

        agent = ResumeAgent(llm_chat=fake_llm_chat)
        skill_sentence = "\u6211\u638c\u63e1 Linux \u5e38\u7528\u547d\u4ee4\u548c\u57fa\u7840\u73af\u5883\u64cd\u4f5c"
        result = await agent.handle_turn(
            user_text=skill_sentence,
            confirmed_resume={},
            candidate_resume=None,
            preview_resume_source="confirmed",
            target_jd="",
            history=[],
        )

        self.assertEqual([item["displayText"] for item in result["candidate_resume"]["skills"]], [skill_sentence])

    async def test_handle_turn_example_preserves_cpp_backend_sentence_without_extra_rows(self) -> None:
        extractor_payload = {
            "personalInfo": {
                "name": None,
                "jobTarget": None,
                "phone": None,
                "email": None,
                "city": None,
                "summary": None,
            },
            "education": [],
            "internships": [],
            "workExperiences": [],
            "projects": [],
            "campusExperiences": [],
            "honors": [],
            "skills": ["cpp", "cpp语言进行后端开发"],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat(**kwargs):
            return _FakeResponse(json.dumps(extractor_payload, ensure_ascii=False))

        agent = ResumeAgent(llm_chat=fake_llm_chat)
        skill_sentence = "\u6211\u53ef\u4ee5\u4f7f\u7528cpp\u8bed\u8a00\u8fdb\u884c\u540e\u7aef\u5f00\u53d1"
        result = await agent.handle_turn(
            user_text=skill_sentence,
            confirmed_resume={},
            candidate_resume=None,
            preview_resume_source="confirmed",
            target_jd="",
            history=[],
        )

        self.assertEqual(
            [item["displayText"] for item in result["candidate_resume"]["skills"]],
            [skill_sentence],
        )

    async def test_handle_turn_routes_earned_certificates_to_honors(self) -> None:
        empty_payload = {
            "personalInfo": {
                "name": None,
                "jobTarget": None,
                "phone": None,
                "email": None,
                "city": None,
                "summary": None,
            },
            "education": [],
            "internships": [],
            "workExperiences": [],
            "projects": [],
            "campusExperiences": [],
            "honors": [],
            "skills": [],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat(**kwargs):
            return _FakeResponse(json.dumps(empty_payload, ensure_ascii=False))

        agent = ResumeAgent(llm_chat=fake_llm_chat)
        honor_sentence = "\u6211\u83b7\u5f97\u8fc7CISP-PTE\u548cCISP-IRE"
        result = await agent.handle_turn(
            user_text=honor_sentence,
            confirmed_resume={},
            candidate_resume=None,
            preview_resume_source="confirmed",
            target_jd="",
            history=[],
        )

        self.assertEqual(result["candidate_resume"]["honors"], ["CISP-PTE", "CISP-IRE"])
        self.assertEqual(result["candidate_resume"]["skills"], [])

    async def test_handle_turn_does_not_write_education_text_into_skills(self) -> None:
        empty_payload = {
            "personalInfo": {
                "name": None,
                "jobTarget": None,
                "phone": None,
                "email": None,
                "city": None,
                "summary": None,
            },
            "education": [],
            "internships": [],
            "workExperiences": [],
            "projects": [],
            "campusExperiences": [],
            "honors": [],
            "skills": [],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat(**kwargs):
            return _FakeResponse(json.dumps(empty_payload, ensure_ascii=False))

        agent = ResumeAgent(llm_chat=fake_llm_chat)
        education_sentence = "\u6211\u4e8e2025.9\u5c31\u8bfb\u4e8e\u5357\u4eac\u4fe1\u606f\u5de5\u7a0b\u5927\u5b66\u4fe1\u606f\u5b89\u5168\u4e13\u4e1a"
        result = await agent.handle_turn(
            user_text=education_sentence,
            confirmed_resume={},
            candidate_resume=None,
            preview_resume_source="confirmed",
            target_jd="",
            history=[],
        )

        self.assertEqual(result["candidate_resume"]["skills"], [])

    async def test_handle_turn_merges_date_only_sentence_into_existing_education(self) -> None:
        extractor_payload = {
            "personalInfo": {
                "name": None,
                "jobTarget": None,
                "phone": None,
                "email": None,
                "city": None,
                "summary": None,
            },
            "education": [
                {
                    "school": "2025",
                    "major": "\u4e13\u4e1a\u540d\u79f0",
                    "degree": None,
                    "date": None,
                    "start": "2024.9",
                    "end": "2025.6",
                }
            ],
            "internships": [],
            "workExperiences": [],
            "projects": [],
            "campusExperiences": [],
            "honors": [],
            "skills": [],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat(**kwargs):
            return _FakeResponse(json.dumps(extractor_payload, ensure_ascii=False))

        agent = ResumeAgent(llm_chat=fake_llm_chat)
        result = await agent.handle_turn(
            user_text="\u5f00\u59cb\u4e8e2024.9\uff0c\u6bd5\u4e1a\u4e8e2025.6",
            confirmed_resume={
                "education": [
                    {
                        "school": "\u5357\u4eac\u4fe1\u606f\u5de5\u7a0b\u5927\u5b66",
                        "major": "\u4fe1\u606f\u5b89\u5168",
                        "degree": "\u672c\u79d1",
                        "date": "",
                    }
                ]
            },
            candidate_resume=None,
            preview_resume_source="confirmed",
            target_jd="",
            history=[],
        )

        self.assertEqual(len(result["candidate_resume"]["education"]), 1)
        self.assertEqual(
            result["candidate_resume"]["education"][0],
            {
                "school": "\u5357\u4eac\u4fe1\u606f\u5de5\u7a0b\u5927\u5b66",
                "major": "\u4fe1\u606f\u5b89\u5168",
                "degree": "\u672c\u79d1",
                "date": "2024.9 - 2025.6",
            },
        )

    async def test_handle_turn_locks_partial_education_update_to_history_school(self) -> None:
        extractor_payload = {
            "personalInfo": {
                "name": None,
                "jobTarget": None,
                "phone": None,
                "email": None,
                "city": None,
                "summary": None,
            },
            "education": [
                {
                    "school": None,
                    "major": None,
                    "degree": None,
                    "date": None,
                    "start": "2024.9",
                    "end": "2025.6",
                }
            ],
            "internships": [],
            "workExperiences": [],
            "projects": [],
            "campusExperiences": [],
            "honors": [],
            "skills": [],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat(**kwargs):
            return _FakeResponse(json.dumps(extractor_payload, ensure_ascii=False))

        agent = ResumeAgent(llm_chat=fake_llm_chat)
        result = await agent.handle_turn(
            user_text="\u5f00\u59cb\u4e8e2024.9\uff0c\u6bd5\u4e1a\u4e8e2025.6",
            confirmed_resume={
                "education": [
                    {
                        "school": "\u5357\u4eac\u4fe1\u606f\u5de5\u7a0b\u5927\u5b66",
                        "major": "\u4fe1\u606f\u5b89\u5168",
                        "degree": "\u672c\u79d1",
                        "date": "",
                    },
                    {
                        "school": "\u4e1c\u5357\u5927\u5b66",
                        "major": "\u8ba1\u7b97\u673a\u79d1\u5b66",
                        "degree": "\u7855\u58eb",
                        "date": "",
                    },
                ]
            },
            candidate_resume=None,
            preview_resume_source="confirmed",
            target_jd="",
            history=[
                {
                    "role": "assistant",
                    "content": "\u6559\u80b2\u7ecf\u5386\u300c\u5357\u4eac\u4fe1\u606f\u5de5\u7a0b\u5927\u5b66\u300d\u7684\u65f6\u95f4\u533a\u95f4\u8fd8\u4e0d\u5b8c\u6574\uff0c\u8bf7\u8865\u5145\u5f00\u59cb\u548c\u7ed3\u675f\u65f6\u95f4\u3002",
                }
            ],
        )

        self.assertEqual(
            result["candidate_resume"]["education"][0],
            {
                "school": "\u5357\u4eac\u4fe1\u606f\u5de5\u7a0b\u5927\u5b66",
                "major": "\u4fe1\u606f\u5b89\u5168",
                "degree": "\u672c\u79d1",
                "date": "2024.9 - 2025.6",
            },
        )
        self.assertEqual(
            result["candidate_resume"]["education"][1],
            {
                "school": "\u4e1c\u5357\u5927\u5b66",
                "major": "\u8ba1\u7b97\u673a\u79d1\u5b66",
                "degree": "\u7855\u58eb",
                "date": "",
            },
        )

    async def test_handle_turn_updates_existing_university_instead_of_adding_one(self) -> None:
        extractor_payload = {
            "personalInfo": {
                "name": None,
                "jobTarget": None,
                "phone": None,
                "email": None,
                "city": None,
                "summary": None,
            },
            "education": [
                {
                    "school": "\u4fee\u6539\u5927\u5b66",
                    "major": "\u4e13\u4e1a\u540d\u79f0",
                    "degree": None,
                    "date": None,
                }
            ],
            "internships": [],
            "workExperiences": [],
            "projects": [],
            "campusExperiences": [],
            "honors": [],
            "skills": [],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat(**kwargs):
            return _FakeResponse(json.dumps(extractor_payload, ensure_ascii=False))

        agent = ResumeAgent(llm_chat=fake_llm_chat)
        result = await agent.handle_turn(
            user_text="\u4fee\u6539\u5927\u5b66\u4e3a\u5357\u4eac\u5927\u5b66",
            confirmed_resume={
                "education": [
                    {
                        "school": "\u5357\u4eac\u4fe1\u606f\u5de5\u7a0b\u5927\u5b66",
                        "major": "\u4fe1\u606f\u5b89\u5168",
                        "degree": "\u672c\u79d1",
                        "date": "2024.4 - 2028.9",
                    }
                ]
            },
            candidate_resume=None,
            preview_resume_source="confirmed",
            target_jd="",
            history=[
                {
                    "role": "assistant",
                    "content": "\u5df2\u8bc6\u522b\u5230\u6559\u80b2\u7ecf\u5386 1 \u6761\uff0c\u8bf7\u7ee7\u7eed\u4fee\u6539\u5f53\u524d\u5927\u5b66\u4fe1\u606f\u3002",
                }
            ],
        )

        self.assertEqual(len(result["candidate_resume"]["education"]), 1)
        self.assertEqual(
            result["candidate_resume"]["education"][0],
            {
                "school": "\u5357\u4eac\u5927\u5b66",
                "major": "\u4fe1\u606f\u5b89\u5168",
                "degree": "\u672c\u79d1",
                "date": "2024.4 - 2028.9",
            },
        )

    async def test_handle_turn_repairs_noisy_master_education_sentence(self) -> None:
        extractor_payload = {
            "personalInfo": {
                "name": None,
                "jobTarget": None,
                "phone": None,
                "email": None,
                "city": None,
                "summary": None,
            },
            "education": [
                {
                    "school": "\u5357\u4eac\u7406\u5de5\u5927\u5b66",
                    "major": "\u6211\u7855\u58eb\u5c31\u8bfb\u4e8e\u4fe1\u606f\u5b89\u5168",
                    "degree": "\u7855\u58eb",
                    "date": "2028.9 - 2031.6",
                }
            ],
            "internships": [],
            "workExperiences": [],
            "projects": [],
            "campusExperiences": [],
            "honors": [],
            "skills": [],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat(**kwargs):
            return _FakeResponse(json.dumps(extractor_payload, ensure_ascii=False))

        agent = ResumeAgent(llm_chat=fake_llm_chat)
        result = await agent.handle_turn(
            user_text="\u6211\u7855\u58eb\u5c31\u8bfb\u4e8e\u5357\u4eac\u7406\u5de5\u5927\u5b66\u4fe1\u606f\u5b89\u5168\u4e13\u4e1a\uff0c\u65f6\u95f4\u4e3a2028.9-2031.6",
            confirmed_resume={
                "education": [
                    {
                        "school": "\u5357\u4eac\u4fe1\u606f\u5de5\u7a0b\u5927\u5b66",
                        "major": "\u4fe1\u606f\u5b89\u5168",
                        "degree": "\u672c\u79d1",
                        "date": "2024.9 - 2028.6",
                    }
                ]
            },
            candidate_resume=None,
            preview_resume_source="confirmed",
            target_jd="",
            history=[],
        )

        self.assertEqual(len(result["candidate_resume"]["education"]), 2)
        self.assertEqual(
            result["candidate_resume"]["education"][0],
            {
                "school": "\u5357\u4eac\u7406\u5de5\u5927\u5b66",
                "major": "\u4fe1\u606f\u5b89\u5168",
                "degree": "\u7855\u58eb",
                "date": "2028.9 - 2031.6",
            },
        )
        self.assertEqual(
            result["candidate_resume"]["education"][1],
            {
                "school": "\u5357\u4eac\u4fe1\u606f\u5de5\u7a0b\u5927\u5b66",
                "major": "\u4fe1\u606f\u5b89\u5168",
                "degree": "\u672c\u79d1",
                "date": "2024.9 - 2028.6",
            },
        )

    async def test_handle_turn_supplements_project_fields_when_model_returns_nulls(self) -> None:
        empty_payload = {
            "personalInfo": {
                "name": None,
                "jobTarget": None,
                "phone": None,
                "email": None,
                "city": None,
                "summary": None,
            },
            "education": [],
            "internships": [],
            "workExperiences": [],
            "projects": [],
            "campusExperiences": [],
            "honors": [],
            "skills": [],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat(**kwargs):
            return _FakeResponse(json.dumps(empty_payload, ensure_ascii=False))

        agent = ResumeAgent(llm_chat=fake_llm_chat)
        result = await agent.handle_turn(
            user_text="\u6211\u6709\u9879\u76ee\u7ecf\u5386\u53eb\u505a\u4e0a\u6d77\u67d0\u516c\u53f8\u62a4\u7f51\u884c\u52a8\uff0c\u65f6\u95f4\u57282025.6\uff0c\u6211\u62c5\u4efb\u7684\u89d2\u8272\u662f\u84dd\u961f\u7814\u5224",
            confirmed_resume={},
            candidate_resume=None,
            preview_resume_source="confirmed",
            target_jd="",
            history=[],
        )

        self.assertTrue(result["candidate_updated"])
        self.assertEqual(result["preview_resume_source"], "candidate")
        self.assertIn("projects", result["changed_sections"])
        self.assertEqual(
            result["candidate_resume"]["projects"][0],
            {
                "name": "\u4e0a\u6d77\u67d0\u516c\u53f8\u62a4\u7f51\u884c\u52a8",
                "role": "\u84dd\u961f\u7814\u5224",
                "date": "2025.6",
                "descriptions": [],
            },
        )

    async def test_handle_turn_normalizes_project_fields_from_natural_sentence(self) -> None:
        empty_payload = {
            "personalInfo": {
                "name": None,
                "jobTarget": None,
                "phone": None,
                "email": None,
                "city": None,
                "summary": None,
            },
            "education": [],
            "internships": [],
            "workExperiences": [],
            "projects": [],
            "campusExperiences": [],
            "honors": [],
            "skills": [],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat(**kwargs):
            return _FakeResponse(json.dumps(empty_payload, ensure_ascii=False))

        agent = ResumeAgent(llm_chat=fake_llm_chat)
        result = await agent.handle_turn(
            user_text="\u6211\u6709\u9879\u76ee\u7ecf\u5386\uff0c\u6211\u4e8e2025.6\u5728\u4e0a\u6d77\u67d0\u5355\u4f4d\u8fdb\u884c\u62a4\u7f51\u884c\u52a8\uff0c\u6211\u62c5\u4efb\u7684\u662f\u84dd\u961f\u7814\u5224",
            confirmed_resume={},
            candidate_resume=None,
            preview_resume_source="confirmed",
            target_jd="",
            history=[],
        )

        self.assertTrue(result["candidate_updated"])
        self.assertEqual(result["preview_resume_source"], "candidate")
        self.assertEqual(
            result["candidate_resume"]["projects"][0],
            {
                "name": "\u4e0a\u6d77\u67d0\u5355\u4f4d\u62a4\u7f51\u884c\u52a8",
                "role": "\u84dd\u961f\u7814\u5224",
                "date": "2025.6",
                "descriptions": [],
            },
        )

    async def test_handle_turn_repairs_noisy_project_item_from_partial_model_output(self) -> None:
        partial_payload = {
            "personalInfo": {
                "name": None,
                "jobTarget": None,
                "phone": None,
                "email": None,
                "city": None,
                "summary": None,
            },
            "education": [],
            "internships": [],
            "workExperiences": [],
            "projects": [
                {
                    "name": "\u7ecf\u5386",
                    "role": "\u7684\u662f\u84dd\u961f\u7814\u5224",
                    "date": "",
                    "descriptions": [],
                }
            ],
            "campusExperiences": [],
            "honors": [],
            "skills": [],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat(**kwargs):
            return _FakeResponse(json.dumps(partial_payload, ensure_ascii=False))

        agent = ResumeAgent(llm_chat=fake_llm_chat)
        result = await agent.handle_turn(
            user_text="\u6211\u6709\u9879\u76ee\u7ecf\u5386\uff0c\u6211\u4e8e2025.6\u5728\u4e0a\u6d77\u67d0\u5355\u4f4d\u8fdb\u884c\u62a4\u7f51\u884c\u52a8\uff0c\u6211\u62c5\u4efb\u7684\u662f\u84dd\u961f\u7814\u5224",
            confirmed_resume={},
            candidate_resume=None,
            preview_resume_source="confirmed",
            target_jd="",
            history=[],
        )

        self.assertEqual(
            result["candidate_resume"]["projects"][0],
            {
                "name": "\u4e0a\u6d77\u67d0\u5355\u4f4d\u62a4\u7f51\u884c\u52a8",
                "role": "\u84dd\u961f\u7814\u5224",
                "date": "2025.6",
                "descriptions": [],
            },
        )

    async def test_stream_turn_emits_field_patch_and_done(self) -> None:
        extractor_payload = {
            "personalInfo": {
                "name": "Ding Xuyang",
                "jobTarget": "Backend Engineer",
                "phone": None,
                "email": None,
                "city": "Shanghai",
                "summary": None,
            },
            "education": [],
            "internships": [],
            "workExperiences": [],
            "projects": [],
            "campusExperiences": [],
            "honors": [],
            "skills": [],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat_stream(**kwargs):
            text = json.dumps(extractor_payload, ensure_ascii=False)
            for index in range(0, len(text), 24):
                yield text[index:index + 24]

        agent = ResumeAgent(llm_chat_stream=fake_llm_chat_stream)
        events = [event async for event in agent.stream_turn(user_text="我叫丁旭阳，目标岗位是后端开发工程师", confirmed_resume={})]

        field_events = [event for event in events if event["type"] == "field_patch"]
        self.assertTrue(any(event["payload"]["field"] == "name" for event in field_events))
        self.assertTrue(any(event["type"] == "text_delta" for event in events))

        done_event = next(event for event in events if event["type"] == "done")
        done_response = done_event["payload"]["response"]
        self.assertTrue(done_response["candidate_updated"])
        self.assertEqual(done_response["candidate_resume"]["personalInfo"]["name"], "Ding Xuyang")
        self.assertEqual(done_response["preview_resume_source"], "candidate")

    async def test_stream_turn_emits_section_patch_for_projects(self) -> None:
        extractor_payload = {
            "personalInfo": {
                "name": None,
                "jobTarget": None,
                "phone": None,
                "email": None,
                "city": None,
                "summary": None,
            },
            "education": [],
            "internships": [],
            "workExperiences": [],
            "projects": [
                {
                    "name": "Online Blog System",
                    "role": "Backend Developer",
                    "start": "2024.03",
                    "end": "2024.06",
                    "descriptions": ["Implemented article, comment, and authentication modules."],
                }
            ],
            "campusExperiences": [],
            "honors": [],
            "skills": [],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat_stream(**kwargs):
            text = json.dumps(extractor_payload, ensure_ascii=False)
            for index in range(0, len(text), 28):
                yield text[index:index + 28]

        agent = ResumeAgent(llm_chat_stream=fake_llm_chat_stream)
        events = [event async for event in agent.stream_turn(user_text="我做过一个在线博客系统项目", confirmed_resume={})]

        section_events = [event for event in events if event["type"] == "section_patch"]
        self.assertTrue(any(event["payload"]["module"] == "projects" for event in section_events))

        done_event = next(event for event in events if event["type"] == "done")
        done_response = done_event["payload"]["response"]
        self.assertEqual(done_response["candidate_resume"]["projects"][0]["name"], "Online Blog System")
        self.assertIn("projects", done_response["changed_sections"])

    async def test_handle_turn_keeps_project_followup_on_current_item(self) -> None:
        empty_payload = {
            "personalInfo": {
                "name": None,
                "jobTarget": None,
                "phone": None,
                "email": None,
                "city": None,
                "summary": None,
            },
            "education": [],
            "internships": [],
            "workExperiences": [],
            "projects": [],
            "campusExperiences": [],
            "honors": [],
            "skills": [],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        partial_followup_payload = {
            **empty_payload,
            "projects": [
                {
                    "name": "\u4e2d\u7684\u89d2\u8272\u662f\u84dd\u961f\u76d1\u6d4b",
                    "role": "\u84dd\u961f\u76d1\u6d4b",
                    "date": None,
                    "descriptions": [],
                }
            ],
        }

        async def fake_llm_chat(**kwargs):
            user_text = kwargs.get("messages", [{}])[-1].get("content", "")
            payload = partial_followup_payload if "\u89d2\u8272" in user_text else empty_payload
            return _FakeResponse(json.dumps(payload, ensure_ascii=False))

        agent = ResumeAgent(llm_chat=fake_llm_chat)
        first_turn = await agent.handle_turn(
            user_text="\u5173\u4e8e\u9879\u76ee\u7ecf\u5386\uff0c\u6211\u4e8e2025.6\u53c2\u52a0\u4e86\u4e0a\u6d77\u67d0\u516c\u53f8\u62a4\u7f51\u884c\u52a8",
            confirmed_resume={},
            candidate_resume=None,
            preview_resume_source="confirmed",
            target_jd="",
            history=[],
        )
        second_turn = await agent.handle_turn(
            user_text="\u6211\u5728\u9879\u76ee\u4e2d\u7684\u89d2\u8272\u662f\u84dd\u961f\u76d1\u6d4b",
            confirmed_resume=first_turn["candidate_resume"],
            candidate_resume=first_turn["candidate_resume"],
            preview_resume_source="candidate",
            target_jd="",
            history=[
                {
                    "role": "user",
                    "content": "\u5173\u4e8e\u9879\u76ee\u7ecf\u5386\uff0c\u6211\u4e8e2025.6\u53c2\u52a0\u4e86\u4e0a\u6d77\u67d0\u516c\u53f8\u62a4\u7f51\u884c\u52a8",
                }
            ],
        )

        self.assertEqual(
            second_turn["candidate_resume"]["projects"],
            [
                {
                    "name": "\u4e0a\u6d77\u67d0\u516c\u53f8\u62a4\u7f51\u884c\u52a8",
                    "role": "\u84dd\u961f\u76d1\u6d4b",
                    "date": "2025.6",
                    "descriptions": [],
                }
            ],
        )

    async def test_handle_turn_adds_clean_master_education_without_noise_duplicate(self) -> None:
        empty_payload = {
            "personalInfo": {
                "name": None,
                "jobTarget": None,
                "phone": None,
                "email": None,
                "city": None,
                "summary": None,
            },
            "education": [],
            "internships": [],
            "workExperiences": [],
            "projects": [],
            "campusExperiences": [],
            "honors": [],
            "skills": [],
            "pendingQuestions": [],
            "warnings": [],
            "lowConfidenceFields": [],
        }

        async def fake_llm_chat(**kwargs):
            return _FakeResponse(json.dumps(empty_payload, ensure_ascii=False))

        agent = ResumeAgent(llm_chat=fake_llm_chat)
        result = await agent.handle_turn(
            user_text="\u6211\u7855\u58eb\u5c31\u8bfb\u4e8e\u5357\u4eac\u7406\u5de5\u5927\u5b66\u4fe1\u606f\u5b89\u5168\u4e13\u4e1a\uff0c\u65f6\u95f4\u4e3a2028.9-2031.6",
            confirmed_resume={
                "education": [
                    {
                        "school": "\u5357\u4eac\u4fe1\u606f\u5de5\u7a0b\u5927\u5b66",
                        "major": "\u4fe1\u606f\u5b89\u5168",
                        "degree": "\u672c\u79d1",
                        "date": "2024.9 - 2028.6",
                    }
                ]
            },
            candidate_resume=None,
            preview_resume_source="confirmed",
            target_jd="",
            history=[],
        )

        self.assertEqual(
            result["candidate_resume"]["education"],
            [
                {
                    "school": "\u5357\u4eac\u7406\u5de5\u5927\u5b66",
                    "major": "\u4fe1\u606f\u5b89\u5168",
                    "degree": "\u7855\u58eb",
                    "date": "2028.9 - 2031.6",
                },
                {
                    "school": "\u5357\u4eac\u4fe1\u606f\u5de5\u7a0b\u5927\u5b66",
                    "major": "\u4fe1\u606f\u5b89\u5168",
                    "degree": "\u672c\u79d1",
                    "date": "2024.9 - 2028.6",
                },
            ],
        )


if __name__ == "__main__":
    unittest.main()
