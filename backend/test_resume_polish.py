import json
import unittest

from backend.services.resume_polish import ResumePolishService, detect_polish_request


class _FakeMessage:
    def __init__(self, content: str) -> None:
        self.content = content


class _FakeChoice:
    def __init__(self, content: str) -> None:
        self.message = _FakeMessage(content)


class _FakeResponse:
    def __init__(self, content: str) -> None:
        self.choices = [_FakeChoice(content)]


class DetectPolishRequestTests(unittest.TestCase):
    def test_detects_blank_draft_generation_for_empty_internship(self) -> None:
        detected = detect_polish_request(
            "根据已有信息生成当前实习经历草稿",
            {
                "personalInfo": {"jobTarget": "后端开发工程师"},
                "internships": [{"company": "南京云启科技有限公司", "role": "后端开发实习生", "date": "2024年7月至9月", "descriptions": []}],
                "skills": [{"name": "Spring Boot"}],
                "projects": [],
            },
        )
        self.assertIsNotNone(detected)
        self.assertEqual(detected["targetModule"], "internships")
        self.assertEqual(detected["mode"], "blank_draft_generation")

    def test_detects_blank_draft_generation_for_empty_project(self) -> None:
        detected = detect_polish_request(
            "根据已有信息生成当前项目经历草稿",
            {
                "personalInfo": {"jobTarget": "渗透测试工程师"},
                "internships": [],
                "skills": [{"name": "Nmap"}],
                "projects": [{"name": "上海某单位护网行动", "role": "蓝队研判", "date": "2025.6", "descriptions": []}],
            },
        )
        self.assertIsNotNone(detected)
        self.assertEqual(detected["targetModule"], "projects")
        self.assertEqual(detected["mode"], "blank_draft_generation")

    def test_detects_skill_enrichment_by_default(self) -> None:
        detected = detect_polish_request("帮我把技能展开一点，别只写标签", {"skills": [{"name": "Nmap"}]})
        self.assertIsNotNone(detected)
        self.assertEqual(detected["targetModule"], "skills")
        self.assertEqual(detected["mode"], "content_enrichment")

    def test_detects_wording_polish_when_user_only_wants_smoother_text(self) -> None:
        detected = detect_polish_request("帮我把这段项目语句润色得更通顺一点", {"projects": [{"name": "星河招聘助手"}]})
        self.assertIsNotNone(detected)
        self.assertEqual(detected["targetModule"], "projects")
        self.assertEqual(detected["mode"], "wording_polish")


class ResumePolishRequestDetectionTests(unittest.TestCase):
    def test_detects_full_resume_polish_request(self) -> None:
        detected = detect_polish_request(
            "请一键润色整份简历，统一一下语气并增强太短的描述",
            {
                "personalInfo": {"summary": "有后端开发经验"},
                "projects": [{"name": "星河招聘助手", "descriptions": ["负责 FastAPI 服务开发"]}],
            },
        )
        self.assertIsNotNone(detected)
        self.assertEqual(detected["scope"], "full_resume")
        self.assertEqual(detected["mode"], "full_resume_polish")


class ResumePolishServiceTests(unittest.IsolatedAsyncioTestCase):
    async def test_enriches_nmap_skill_into_safe_resume_description(self) -> None:
        captured: dict[str, object] = {}

        async def fake_llm_chat(**kwargs):
            captured.update(kwargs)
            return _FakeResponse(
                json.dumps(
                    {
                        "mode": "full_resume_polish",
                        "tone": "security_engineer",
                        "enrichmentLevel": "strong",
                        "edits": [
                            {
                                "fieldPath": "skills[0].polishedDescription",
                                "after": "熟悉 Nmap 工具的基础使用，可用于基础网络资产发现、端口与服务信息识别，以及授权环境下的安全测试信息收集工作。",
                                "reason": "基于已知技能名补足安全岗简历所需的能力表达，不新增攻击性事实。",
                            }
                        ],
                        "warnings": [],
                    },
                    ensure_ascii=False,
                )
            )

        service = ResumePolishService(llm_chat=fake_llm_chat)
        result = await service.handle_request(
            user_text="帮我把技能展开一点，写得更像安全岗位简历",
            confirmed_resume={
                "personalInfo": {"summary": ""},
                "education": [],
                "internships": [],
                "workExperiences": [],
                "projects": [],
                "campusExperiences": [],
                "honors": [],
                "skills": [{"name": "Nmap", "category": "security", "rawEvidence": ["我熟悉 Nmap 工具"]}],
            },
            polish_request={
                "scope": "module",
                "targetModule": "skills",
                "mode": "content_enrichment",
                "enrichmentLevel": "strong",
                "tone": "security_engineer",
                "userInstruction": "帮我把技能展开一点，写得更像安全岗位简历",
            },
            preview_resume_source="confirmed",
            history=[],
        )

        self.assertEqual(captured["temperature"], 0.03)
        self.assertEqual(captured["response_format"], {"type": "json_object"})
        self.assertTrue(result["candidate_updated"])
        self.assertEqual(result["preview_resume_source"], "candidate")
        self.assertEqual(result["polish_candidate"]["mode"], "content_enrichment")
        self.assertEqual(result["polish_candidate"]["diffs"][0]["fieldPath"], "skills[0].polishedDescription")
        self.assertIn("Nmap", result["candidate_resume"]["skills"][0]["polishedDescription"])
        self.assertIn("授权环境", result["candidate_resume"]["skills"][0]["polishedDescription"])

    async def test_reviewer_blocks_attack_like_skill_description(self) -> None:
        async def fake_llm_chat(**kwargs):
            return _FakeResponse(
                json.dumps(
                    {
                        "mode": "content_enrichment",
                        "tone": "security_engineer",
                        "enrichmentLevel": "strong",
                        "edits": [
                            {
                                "fieldPath": "skills[0].polishedDescription",
                                "after": "熟悉 Nmap 工具，可用于漏洞利用、攻击链构造与绕过。",
                                "reason": "补充技能用途。",
                            }
                        ],
                        "warnings": [],
                    },
                    ensure_ascii=False,
                )
            )

        service = ResumePolishService(llm_chat=fake_llm_chat)
        result = await service.handle_request(
            user_text="帮我把技能展开一点",
            confirmed_resume={
                "personalInfo": {"summary": ""},
                "education": [],
                "internships": [],
                "workExperiences": [],
                "projects": [],
                "campusExperiences": [],
                "honors": [],
                "skills": [{"name": "Nmap", "category": "security"}],
            },
            polish_request={
                "scope": "module",
                "targetModule": "skills",
                "mode": "content_enrichment",
                "enrichmentLevel": "strong",
                "tone": "security_engineer",
                "userInstruction": "帮我把技能展开一点",
            },
            preview_resume_source="confirmed",
            history=[],
        )

        self.assertFalse(result["candidate_updated"])
        self.assertEqual(result["polish_candidate"]["diffs"], [])
        self.assertTrue(any("攻击性操作" in warning for warning in result["warnings"]))

    async def test_humanizes_block_message_for_invented_tech_terms(self) -> None:
        async def fake_llm_chat(**kwargs):
            return _FakeResponse(
                json.dumps(
                    {
                        "mode": "content_enrichment",
                        "tone": "results_focused",
                        "enrichmentLevel": "standard",
                        "edits": [
                            {
                                "fieldPath": "internships[0].descriptions",
                                "after": ["负责接口开发，基于 JWT 和 RBAC 完成 RESTful API 设计。"],
                                "reason": "补足技术细节。",
                            }
                        ],
                        "warnings": [],
                    },
                    ensure_ascii=False,
                )
            )

        service = ResumePolishService(llm_chat=fake_llm_chat)
        result = await service.handle_request(
            user_text="帮我润色实习经历",
            confirmed_resume={
                "personalInfo": {"summary": ""},
                "education": [],
                "internships": [
                    {
                        "company": "上海星川科技有限公司",
                        "role": "后端开发实习生",
                        "date": "2024.06 - 2024.09",
                        "descriptions": ["负责接口开发"],
                    }
                ],
                "workExperiences": [],
                "projects": [],
                "campusExperiences": [],
                "honors": [],
                "skills": [],
            },
            polish_request={
                "scope": "module",
                "targetModule": "internships",
                "mode": "content_enrichment",
                "enrichmentLevel": "standard",
                "tone": "results_focused",
                "userInstruction": "帮我润色实习经历",
            },
            preview_resume_source="confirmed",
            history=[],
        )

        self.assertFalse(result["candidate_updated"])
        self.assertIn("我先没改", result["assistant_message"])
        self.assertIn("现有信息里没有明确出现的技术词", result["assistant_message"])
        self.assertIn("JWT", result["assistant_message"])

    async def test_enriches_project_short_sentence_into_full_bullet(self) -> None:
        async def fake_llm_chat(**kwargs):
            return _FakeResponse(
                json.dumps(
                    {
                        "mode": "content_enrichment",
                        "tone": "results_focused",
                        "enrichmentLevel": "standard",
                        "edits": [
                            {
                                "fieldPath": "projects[0].descriptions",
                                "after": [
                                    "负责用户系统与权限模块的开发，基于 Spring Boot 和 MySQL 实现用户注册、登录及权限控制等功能，并参与接口调试与问题排查。"
                                ],
                                "reason": "在不新增事实的前提下，把过短项目描述扩展成完整简历 bullet。",
                            }
                        ],
                        "warnings": [],
                    },
                    ensure_ascii=False,
                )
            )

        service = ResumePolishService(llm_chat=fake_llm_chat)
        result = await service.handle_request(
            user_text="这条项目太短了，帮我写完整一点",
            confirmed_resume={
                "personalInfo": {"summary": ""},
                "education": [],
                "internships": [],
                "workExperiences": [],
                "projects": [
                    {
                        "name": "权限后台",
                        "role": "后端开发",
                        "date": "2024.03 - 2024.06",
                        "descriptions": ["做了用户模块，使用 Spring Boot 和 MySQL"],
                    }
                ],
                "campusExperiences": [],
                "honors": [],
                "skills": [{"name": "Spring Boot"}, {"name": "MySQL"}],
            },
            polish_request={
                "scope": "item",
                "targetModule": "projects",
                "targetItemId": "projects:0",
                "mode": "content_enrichment",
                "enrichmentLevel": "standard",
                "tone": "results_focused",
                "userInstruction": "这条项目太短了，帮我写完整一点",
            },
            preview_resume_source="confirmed",
            history=[],
        )

        self.assertTrue(result["candidate_updated"])
        self.assertEqual(result["polish_candidate"]["diffs"][0]["fieldPath"], "projects[0].descriptions")
        self.assertIn("Spring Boot", result["candidate_resume"]["projects"][0]["descriptions"][0])
        self.assertIn("权限模块", result["candidate_resume"]["projects"][0]["descriptions"][0])

    async def test_full_resume_polish_apply_selected_diff(self) -> None:
        async def fake_llm_chat(**kwargs):
            return _FakeResponse(
                json.dumps(
                    {
                        "mode": "content_enrichment",
                        "tone": "campus_recruiting",
                        "enrichmentLevel": "standard",
                        "edits": [
                            {
                                "fieldPath": "personalInfo.summary",
                                "after": "聚焦后端开发方向，具备项目落地、接口开发与问题排查经验，能够快速将需求转化为可交付的服务能力。",
                                "reason": "把过短总结扩成更完整的一句话概括。",
                            },
                            {
                                "fieldPath": "projects[0].descriptions",
                                "after": ["负责 FastAPI 服务开发，围绕检索链路完善接口实现与联调排查，提升项目描述的信息密度与完整度。"],
                                "reason": "统一项目 bullet 句式并补足职责对象。",
                            },
                        ],
                        "warnings": [],
                    },
                    ensure_ascii=False,
                )
            )

        service = ResumePolishService(llm_chat=fake_llm_chat)
        result = await service.handle_request(
            user_text="整份简历统一成后端校招风格，并把太短的地方补完整",
            confirmed_resume={
                "personalInfo": {"summary": "有后端开发经验"},
                "education": [],
                "internships": [],
                "workExperiences": [],
                "projects": [
                    {
                        "name": "星河招聘助手",
                        "role": "后端开发",
                        "date": "2024.03 - 2024.06",
                        "descriptions": ["负责 FastAPI 服务开发"],
                    }
                ],
                "campusExperiences": [],
                "honors": [],
                "skills": [{"name": "FastAPI"}],
            },
            polish_request={
                "scope": "full_resume",
                "mode": "content_enrichment",
                "enrichmentLevel": "standard",
                "tone": "campus_recruiting",
                "userInstruction": "整份简历统一成后端校招风格，并把太短的地方补完整",
            },
            preview_resume_source="confirmed",
            history=[],
        )

        self.assertEqual(result["polish_candidate"]["mode"], "full_resume_polish")
        self.assertTrue(result["polish_candidate"].get("createdAt"))

        apply_result = service.apply_candidate(
            confirmed_resume={
                "personalInfo": {"summary": "有后端开发经验"},
                "education": [],
                "internships": [],
                "workExperiences": [],
                "projects": [
                    {
                        "name": "星河招聘助手",
                        "role": "后端开发",
                        "date": "2024.03 - 2024.06",
                        "descriptions": ["负责 FastAPI 服务开发"],
                    }
                ],
                "campusExperiences": [],
                "honors": [],
                "skills": [{"name": "FastAPI"}],
            },
            polish_candidate=result["polish_candidate"],
            accepted_field_paths=["personalInfo.summary"],
        )

        self.assertEqual(
            apply_result["confirmed_resume"]["personalInfo"]["summary"],
            "聚焦后端开发方向，具备项目落地、接口开发与问题排查经验，能够快速将需求转化为可交付的服务能力。",
        )
        self.assertEqual(
            apply_result["confirmed_resume"]["projects"][0]["descriptions"],
            ["负责 FastAPI 服务开发"],
        )

    async def test_generates_blank_backend_internship_draft_from_existing_context(self) -> None:
        async def fake_llm_chat(**kwargs):
            return _FakeResponse(
                json.dumps(
                    {
                        "mode": "blank_draft_generation",
                        "tone": "backend_engineer",
                        "enrichmentLevel": "standard",
                        "edits": [
                            {
                                "fieldPath": "internships[0].descriptions",
                                "after": [
                                    "参与后端业务模块的开发与联调，协助完成接口实现、功能测试与问题排查。",
                                    "基于 Spring Boot 与 MySQL 完成基础功能开发，支持用户相关模块的迭代与优化。",
                                    "配合团队进行接口调试、日志排查和缺陷修复，保障功能稳定运行。",
                                    "参与开发文档整理与测试验证，协助推进项目版本交付。",
                                ],
                                "reason": "基于已有岗位、技能与目标方向，生成一版保守可信的实习经历草稿。",
                            }
                        ],
                        "warnings": [],
                    },
                    ensure_ascii=False,
                )
            )

        service = ResumePolishService(llm_chat=fake_llm_chat)
        result = await service.handle_request(
            user_text="根据已有信息生成当前实习经历草稿",
            confirmed_resume={
                "personalInfo": {"summary": "", "jobTarget": "后端开发工程师"},
                "education": [],
                "internships": [
                    {
                        "company": "南京云启科技有限公司",
                        "role": "后端开发实习生",
                        "date": "2024年7月至9月",
                        "descriptions": [],
                    }
                ],
                "workExperiences": [],
                "projects": [],
                "campusExperiences": [],
                "honors": [],
                "skills": [{"name": "Spring Boot"}, {"name": "MySQL"}, {"name": "Linux"}],
            },
            polish_request={
                "scope": "item",
                "targetModule": "internships",
                "targetItemId": "internships:0",
                "mode": "blank_draft_generation",
                "enrichmentLevel": "standard",
                "tone": "backend_engineer",
                "userInstruction": "根据已有信息生成当前实习经历草稿",
            },
            preview_resume_source="confirmed",
            history=[],
        )

        self.assertTrue(result["candidate_updated"])
        self.assertEqual(result["polish_candidate"]["mode"], "blank_draft_generation")
        self.assertEqual(result["polish_candidate"]["diffs"][0]["fieldPath"], "internships[0].descriptions")
        self.assertGreaterEqual(len(result["candidate_resume"]["internships"][0]["descriptions"]), 3)
        self.assertIn("Spring Boot", "\n".join(result["candidate_resume"]["internships"][0]["descriptions"]))

    async def test_generates_blank_security_internship_draft_from_existing_context(self) -> None:
        async def fake_llm_chat(**kwargs):
            return _FakeResponse(
                json.dumps(
                    {
                        "mode": "blank_draft_generation",
                        "tone": "security_engineer",
                        "enrichmentLevel": "standard",
                        "edits": [
                            {
                                "fieldPath": "internships[0].descriptions",
                                "after": [
                                    "参与 Web 系统安全测试与基础漏洞排查，协助完成测试记录与问题整理。",
                                    "使用常见安全测试工具对目标系统进行信息收集、请求分析与基础验证。",
                                    "关注权限控制、输入校验等安全风险点，协助输出测试结论与修复建议。",
                                    "配合团队完成测试结果整理与安全报告撰写，支持后续问题跟踪。",
                                ],
                                "reason": "基于已有岗位、技能与安全方向上下文，生成一版保守可信的实习草稿。",
                            }
                        ],
                        "warnings": [],
                    },
                    ensure_ascii=False,
                )
            )

        service = ResumePolishService(llm_chat=fake_llm_chat)
        result = await service.handle_request(
            user_text="帮我代写这段实习经历",
            confirmed_resume={
                "personalInfo": {"summary": "关注 Web 安全测试方向", "jobTarget": "渗透测试工程师"},
                "education": [],
                "internships": [
                    {
                        "company": "重庆橙子科技有限公司",
                        "role": "渗透测试实习生",
                        "date": "2024年7月至9月",
                        "descriptions": [],
                    }
                ],
                "workExperiences": [],
                "projects": [],
                "campusExperiences": [],
                "honors": [],
                "skills": [{"name": "Nmap"}, {"name": "Burp Suite"}, {"name": "SQLMap"}],
            },
            polish_request={
                "scope": "item",
                "targetModule": "internships",
                "targetItemId": "internships:0",
                "mode": "blank_draft_generation",
                "enrichmentLevel": "standard",
                "tone": "security_engineer",
                "userInstruction": "帮我代写这段实习经历",
            },
            preview_resume_source="confirmed",
            history=[],
        )

        self.assertTrue(result["candidate_updated"])
        self.assertEqual(result["polish_candidate"]["mode"], "blank_draft_generation")
        self.assertIn("信息收集", "\n".join(result["candidate_resume"]["internships"][0]["descriptions"]))
        self.assertIn("安全报告", "\n".join(result["candidate_resume"]["internships"][0]["descriptions"]))

    async def test_generates_blank_security_project_draft_from_existing_context(self) -> None:
        async def fake_llm_chat(**kwargs):
            return _FakeResponse(
                json.dumps(
                    {
                        "mode": "blank_draft_generation",
                        "tone": "security_engineer",
                        "enrichmentLevel": "standard",
                        "edits": [
                            {
                                "fieldPath": "projects[0].descriptions",
                                "after": [
                                    "参与护网行动中的蓝队研判工作，协助完成告警分析、事件研判与处置记录整理。",
                                    "结合常见安全工具开展信息收集、日志分析与可疑行为核查，支持研判结论输出。",
                                    "关注权限控制、异常访问与主机行为等风险点，配合团队完成问题汇总与修复建议整理。",
                                    "参与测试过程记录与报告内容整理，协助推动后续问题跟踪与闭环。",
                                ],
                                "reason": "基于已有项目名、角色、时间与安全岗位上下文，生成一版保守可信的项目草稿。",
                            }
                        ],
                        "warnings": [],
                    },
                    ensure_ascii=False,
                )
            )

        service = ResumePolishService(llm_chat=fake_llm_chat)
        result = await service.handle_request(
            user_text="根据已有信息生成当前项目经历草稿",
            confirmed_resume={
                "personalInfo": {"summary": "关注 Web 安全测试方向", "jobTarget": "渗透测试工程师"},
                "education": [],
                "internships": [],
                "workExperiences": [],
                "projects": [
                    {
                        "name": "上海某单位护网行动",
                        "role": "蓝队研判",
                        "date": "2025.6",
                        "descriptions": [],
                    }
                ],
                "campusExperiences": [],
                "honors": [],
                "skills": [{"name": "Nmap"}, {"name": "Burp Suite"}],
            },
            polish_request={
                "scope": "item",
                "targetModule": "projects",
                "targetItemId": "projects:0",
                "mode": "blank_draft_generation",
                "enrichmentLevel": "standard",
                "tone": "security_engineer",
                "userInstruction": "根据已有信息生成当前项目经历草稿",
            },
            preview_resume_source="confirmed",
            history=[],
        )

        self.assertTrue(result["candidate_updated"])
        self.assertEqual(result["polish_candidate"]["mode"], "blank_draft_generation")
        self.assertEqual(result["polish_candidate"]["diffs"][0]["fieldPath"], "projects[0].descriptions")
        self.assertGreaterEqual(len(result["candidate_resume"]["projects"][0]["descriptions"]), 3)
        self.assertIn("研判", "\n".join(result["candidate_resume"]["projects"][0]["descriptions"]))

    async def test_blank_draft_allows_generic_web_term_for_security_role(self) -> None:
        async def fake_llm_chat(**kwargs):
            return _FakeResponse(
                json.dumps(
                    {
                        "mode": "blank_draft_generation",
                        "tone": "security_engineer",
                        "enrichmentLevel": "standard",
                        "edits": [
                            {
                                "fieldPath": "internships[0].descriptions",
                                "after": [
                                    "参与 Web 系统安全测试与基础漏洞排查，协助完成测试记录与问题整理。",
                                    "使用 Burp Suite 与 Nmap 对目标系统进行信息收集、请求分析与基础验证。",
                                    "关注权限控制与输入校验等安全风险点，协助输出测试结论与修复建议。",
                                ],
                                "reason": "基于安全测试岗位语境生成一版保守可信的实习草稿。",
                            }
                        ],
                        "warnings": [],
                    },
                    ensure_ascii=False,
                )
            )

        service = ResumePolishService(llm_chat=fake_llm_chat)
        result = await service.handle_request(
            user_text="根据已有信息生成当前实习经历草稿",
            confirmed_resume={
                "personalInfo": {"summary": "", "jobTarget": "渗透测试工程师"},
                "education": [],
                "internships": [
                    {
                        "company": "重庆橙子科技有限公司",
                        "role": "渗透测试实习生",
                        "date": "2024年7月至9月",
                        "descriptions": [],
                    }
                ],
                "workExperiences": [],
                "projects": [],
                "campusExperiences": [],
                "honors": [],
                "skills": [{"name": "Nmap"}, {"name": "Burp Suite"}],
            },
            polish_request={
                "scope": "item",
                "targetModule": "internships",
                "targetItemId": "internships:0",
                "mode": "blank_draft_generation",
                "enrichmentLevel": "standard",
                "tone": "security_engineer",
                "userInstruction": "根据已有信息生成当前实习经历草稿",
            },
            preview_resume_source="confirmed",
            history=[],
        )

        self.assertTrue(result["candidate_updated"])
        self.assertIn("Web", "\n".join(result["candidate_resume"]["internships"][0]["descriptions"]))

    async def test_blank_draft_allows_generic_ip_term_for_security_project(self) -> None:
        async def fake_llm_chat(**kwargs):
            return _FakeResponse(
                json.dumps(
                    {
                        "mode": "blank_draft_generation",
                        "tone": "security_engineer",
                        "enrichmentLevel": "standard",
                        "edits": [
                            {
                                "fieldPath": "projects[0].descriptions",
                                "after": [
                                    "参与护网行动中的蓝队研判工作，协助完成告警分析、事件研判与处置记录整理。",
                                    "结合日志与流量信息对可疑 IP 进行排查分析，支持研判结论输出与问题跟踪。",
                                    "关注异常访问、权限控制与主机行为等风险点，配合团队完成问题汇总与修复建议整理。",
                                ],
                                "reason": "基于安全岗位项目语境生成一版保守可信的项目草稿。",
                            }
                        ],
                        "warnings": [],
                    },
                    ensure_ascii=False,
                )
            )

        service = ResumePolishService(llm_chat=fake_llm_chat)
        result = await service.handle_request(
            user_text="根据已有信息生成当前项目经历草稿",
            confirmed_resume={
                "personalInfo": {"summary": "", "jobTarget": "渗透测试工程师"},
                "education": [],
                "internships": [],
                "workExperiences": [],
                "projects": [
                    {
                        "name": "上海某单位护网行动",
                        "role": "蓝队研判",
                        "date": "2025.6",
                        "descriptions": [],
                    }
                ],
                "campusExperiences": [],
                "honors": [],
                "skills": [{"name": "Nmap"}, {"name": "Burp Suite"}],
            },
            polish_request={
                "scope": "item",
                "targetModule": "projects",
                "targetItemId": "projects:0",
                "mode": "blank_draft_generation",
                "enrichmentLevel": "standard",
                "tone": "security_engineer",
                "userInstruction": "根据已有信息生成当前项目经历草稿",
            },
            preview_resume_source="confirmed",
            history=[],
        )

        self.assertTrue(result["candidate_updated"])
        self.assertIn("IP", "\n".join(result["candidate_resume"]["projects"][0]["descriptions"]))

    async def test_blank_draft_does_not_block_inferred_numbers(self) -> None:
        async def fake_llm_chat(**kwargs):
            return _FakeResponse(
                json.dumps(
                    {
                        "mode": "blank_draft_generation",
                        "tone": "security_engineer",
                        "enrichmentLevel": "standard",
                        "edits": [
                            {
                                "fieldPath": "internships[0].descriptions",
                                "after": [
                                    "参与公司内部系统的授权渗透测试，协助完成基础信息收集、请求分析与风险验证。",
                                    "围绕常见 Web 安全问题整理测试记录与复现过程，累计输出 10 份问题整理与修复建议。",
                                    "配合团队完成测试结果汇总与安全报告撰写，支持后续问题跟进与复盘。",
                                ],
                                "reason": "基于已有岗位、技能与安全方向上下文，生成一版可直接投递的实习经历草稿。",
                            }
                        ],
                        "warnings": [],
                    },
                    ensure_ascii=False,
                )
            )

        service = ResumePolishService(llm_chat=fake_llm_chat)
        result = await service.handle_request(
            user_text="根据已有信息生成当前实习经历草稿",
            confirmed_resume={
                "personalInfo": {"summary": "关注 Web 安全测试方向", "jobTarget": "渗透测试工程师"},
                "education": [],
                "internships": [
                    {
                        "company": "重庆橙子科技有限公司",
                        "role": "渗透测试实习生",
                        "date": "2024年6月至9月",
                        "descriptions": [],
                    }
                ],
                "workExperiences": [],
                "projects": [],
                "campusExperiences": [],
                "honors": [],
                "skills": [{"name": "Burp Suite"}, {"name": "Nmap"}],
            },
            polish_request={
                "scope": "item",
                "targetModule": "internships",
                "targetItemId": "internships:0",
                "mode": "blank_draft_generation",
                "enrichmentLevel": "standard",
                "tone": "security_engineer",
                "userInstruction": "根据已有信息生成当前实习经历草稿",
            },
            preview_resume_source="confirmed",
            history=[],
        )

        self.assertTrue(result["candidate_updated"])
        self.assertIn("10 份", "\n".join(result["candidate_resume"]["internships"][0]["descriptions"]))
        self.assertTrue(any("数字或结果" in warning for warning in result["warnings"]))
        self.assertNotIn("我先没改", result["assistant_message"])

    async def test_blank_draft_allows_inferred_tech_terms_with_warning(self) -> None:
        async def fake_llm_chat(**kwargs):
            return _FakeResponse(
                json.dumps(
                    {
                        "mode": "blank_draft_generation",
                        "tone": "security_engineer",
                        "enrichmentLevel": "standard",
                        "edits": [
                            {
                                "fieldPath": "internships[0].descriptions",
                                "after": [
                                    "参与公司授权范围内的 Web 安全测试与基础漏洞排查，协助整理测试记录与问题线索。",
                                    "结合 Burp Suite、SQLMap 与 OWASP Top 10 相关检查思路，完成基础信息收集、请求分析与风险验证。",
                                    "配合团队整理测试结论与修复建议，支持后续问题跟进与报告撰写。",
                                ],
                                "reason": "基于岗位方向与上下文生成一版可投递的实习经历草稿。",
                            }
                        ],
                        "warnings": [],
                    },
                    ensure_ascii=False,
                )
            )

        service = ResumePolishService(llm_chat=fake_llm_chat)
        result = await service.handle_request(
            user_text="帮我代写这段实习经历",
            confirmed_resume={
                "personalInfo": {"summary": "关注 Web 安全测试方向", "jobTarget": "渗透测试工程师"},
                "education": [],
                "internships": [
                    {
                        "company": "南京华云科技有限公司",
                        "role": "渗透测试实习生",
                        "date": "2024年8月至10月",
                        "descriptions": [],
                    }
                ],
                "workExperiences": [],
                "projects": [],
                "campusExperiences": [],
                "honors": [],
                "skills": [],
            },
            polish_request={
                "scope": "item",
                "targetModule": "internships",
                "targetItemId": "internships:0",
                "mode": "blank_draft_generation",
                "enrichmentLevel": "standard",
                "tone": "security_engineer",
                "userInstruction": "帮我代写这段实习经历",
            },
            preview_resume_source="confirmed",
            history=[],
        )

        self.assertTrue(result["candidate_updated"])
        self.assertIn("Burp Suite", "\n".join(result["candidate_resume"]["internships"][0]["descriptions"]))
        self.assertTrue(any("技术词" in warning for warning in result["warnings"]))
        self.assertNotIn("我先没改", result["assistant_message"])

    async def test_refuses_blank_draft_when_context_is_too_thin(self) -> None:
        async def fake_llm_chat(**kwargs):
            return _FakeResponse(
                json.dumps(
                    {
                        "mode": "blank_draft_generation",
                        "tone": "professional",
                        "enrichmentLevel": "standard",
                        "edits": [],
                        "warnings": [],
                    },
                    ensure_ascii=False,
                )
            )

        service = ResumePolishService(llm_chat=fake_llm_chat)
        result = await service.handle_request(
            user_text="根据已有信息生成当前实习经历草稿",
            confirmed_resume={
                "personalInfo": {"summary": "", "jobTarget": ""},
                "education": [],
                "internships": [
                    {
                        "company": "某科技公司",
                        "role": "实习生",
                        "date": "2024年7月至9月",
                        "descriptions": [],
                    }
                ],
                "workExperiences": [],
                "projects": [],
                "campusExperiences": [],
                "honors": [],
                "skills": [],
            },
            polish_request={
                "scope": "item",
                "targetModule": "internships",
                "targetItemId": "internships:0",
                "mode": "blank_draft_generation",
                "enrichmentLevel": "standard",
                "tone": "professional",
                "userInstruction": "根据已有信息生成当前实习经历草稿",
            },
            preview_resume_source="confirmed",
            history=[],
        )

        self.assertFalse(result["candidate_updated"])
        self.assertEqual(result["polish_candidate"]["diffs"], [])
        self.assertTrue(any("信息还不够" in warning or "补充" in warning for warning in result["warnings"]))

    async def test_full_resume_polish_falls_back_to_module_generation_when_primary_returns_empty(self) -> None:
        responses = [
            {
                "mode": "full_resume_polish",
                "tone": "security_engineer",
                "enrichmentLevel": "standard",
                "edits": [],
                "warnings": [],
            },
            {
                "mode": "content_enrichment",
                "tone": "security_engineer",
                "enrichmentLevel": "standard",
                "edits": [
                    {
                        "fieldPath": "personalInfo.summary",
                        "after": "聚焦安全测试与蓝队研判方向，具备护网项目参与、常用安全工具使用和基础安全分析能力，能够配合团队完成信息研判与问题整理工作。",
                        "reason": "统一整份简历的表达口吻，并补足过短的个人总结。",
                    }
                ],
                "warnings": [],
            },
            {
                "mode": "content_enrichment",
                "tone": "security_engineer",
                "enrichmentLevel": "standard",
                "edits": [
                    {
                        "fieldPath": "projects[0].descriptions",
                        "after": [
                            "参与护网行动中的蓝队研判工作，围绕网络流量、安全日志和告警信息开展基础分析与筛查，协助识别异常行为并整理处置线索。"
                        ],
                        "reason": "在不新增事实的前提下，补足项目职责和工作场景，使整份简历语气更统一。",
                    }
                ],
                "warnings": [],
            },
        ]
        call_count = {"value": 0}

        async def fake_llm_chat(**kwargs):
            response = responses[min(call_count["value"], len(responses) - 1)]
            call_count["value"] += 1
            return _FakeResponse(json.dumps(response, ensure_ascii=False))

        service = ResumePolishService(llm_chat=fake_llm_chat)
        result = await service.handle_request(
            user_text="一键润色整份简历",
            confirmed_resume={
                "personalInfo": {"summary": "有安全项目经验", "jobTarget": "渗透测试工程师"},
                "education": [],
                "internships": [],
                "workExperiences": [],
                "projects": [
                    {
                        "name": "上海某单位护网行动",
                        "role": "蓝队研判",
                        "date": "2025.6",
                        "descriptions": ["参与护网项目"],
                    }
                ],
                "campusExperiences": [],
                "honors": [],
                "skills": [],
            },
            polish_request={
                "scope": "full_resume",
                "mode": "full_resume_polish",
                "enrichmentLevel": "standard",
                "tone": "security_engineer",
                "userInstruction": "请一键润色整份简历，统一语气并增强过短内容。",
            },
            preview_resume_source="confirmed",
            history=[],
        )

        self.assertEqual(call_count["value"], 3)
        self.assertTrue(result["candidate_updated"])
        self.assertEqual(len(result["polish_candidate"]["diffs"]), 2)
        self.assertIn("personalInfo.summary", [item["fieldPath"] for item in result["polish_candidate"]["diffs"]])
        self.assertIn("projects[0].descriptions", [item["fieldPath"] for item in result["polish_candidate"]["diffs"]])
        self.assertNotIn("暂时没有可确认的整份润色内容", result["assistant_message"])

if __name__ == "__main__":
    unittest.main()
