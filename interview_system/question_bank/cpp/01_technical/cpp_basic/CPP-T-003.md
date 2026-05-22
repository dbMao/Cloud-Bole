---
id: CPP-T-003
role: cpp
type: technical
topic: cpp_basic
difficulty: easy
source: ai_generated
tags:
  - cpp
  - technical
  - cpp_basic
  - struct
  - class
  - 默认权限
---

# 问题

C++ 里的 struct 和 class 有什么区别？

# 考察点

- struct
- class
- 默认权限

# 参考答案

先给结论：语法层面上两者几乎等价，最直接的区别是 struct 默认 public，class 默认 private。但面试里更好的回答是再补一句：很多团队会用 struct 表示轻量数据聚合，用 class 表示带封装和约束的对象设计，这是一种约定而不是语言硬限制。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- struct 能有构造函数和继承吗？
- 为什么只背默认权限差异通常不够？

# 相关知识

- 访问控制
- 封装
- 代码约定
