---
id: CPP-T-004
role: cpp
type: technical
topic: cpp_basic
difficulty: easy
source: ai_generated
tags:
  - cpp
  - technical
  - cpp_basic
  - explicit
  - 隐式转换
  - 构造函数
---

# 问题

explicit 关键字解决了什么问题？

# 考察点

- explicit
- 隐式转换
- 构造函数

# 参考答案

先给结论：explicit 用来阻止编译器进行你未明确要求的隐式转换，最典型的场景是单参数构造函数和转换运算符。它能减少接口被误用的风险，让调用点更清晰。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- 为什么 bool 转换运算符也常配合 explicit？
- 哪些构造函数最应该优先考虑加 explicit？

# 相关知识

- 用户自定义转换
- 构造函数
- 接口安全
