# 岗位面试题库系统

## 项目用途
本目录用于统一管理多岗位面试题库的原始资料、清洗后的知识库数据，以及最终可维护的 Markdown 题库文件。

## 三类题型
- `technical`：技术知识题，考察基础概念、原理、机制与细节理解。
- `scenario`：场景题，考察方案设计、问题处理、排障与取舍能力。
- `behavioral`：行为题，考察沟通协作、抗压、学习、冲突处理等软技能表现。

## 目录职责
- `question_bank/`：最终题库 Markdown 文件所在位置，按岗位与题型分类维护。
- `knowledge_base/`：去噪、清洗、结构化后的 JSON 知识库数据。
- `raw_materials/`：原始 JD、原始 JSON、访谈笔记、参考资料等输入材料。

## 命名规范
- 岗位目录统一使用小写英文与下划线，例如 `frontend_development`。
- 题型目录统一使用固定编号前缀：`01_technical`、`03_scenario`、`04_behavioral`。
- Markdown 与 JSON 文件建议使用语义化英文命名，单词之间使用下划线。
- 元数据中的 `role`、`type` 字段必须与目录命名保持一致。

## JSON 放置规范
- 原始 JSON 放在 `raw_materials/raw_json/<role>/`
- 去噪后的 JSON 放在 `knowledge_base/cleaned_json/<role>/<type>/`
- 最终 md 题库放在 `question_bank/<role>/`
