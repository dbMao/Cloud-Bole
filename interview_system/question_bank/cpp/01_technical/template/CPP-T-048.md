---
id: CPP-T-048
role: cpp
type: technical
topic: template
difficulty: hard
source: ai_generated
tags:
  - cpp
  - technical
  - template
  - SFINAE
  - concepts
  - 约束表达
---

# 问题

SFINAE 和 concepts 分别解决什么问题？

# 考察点

- SFINAE
- concepts
- 约束表达

# 参考答案

先给结论：SFINAE 允许模板在替换失败时静默退出候选集，历史上被大量用来做类型约束；concepts 则把这种约束表达得更直接、更可读，也更利于编译器给出友好错误信息。现代 C++ 更推荐优先使用 concepts。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- 为什么 concepts 会改善模板错误可读性？
- SFINAE 在旧项目里还会长期存在吗？

# 相关知识

- 约束表达
- requires
- 模板可读性
