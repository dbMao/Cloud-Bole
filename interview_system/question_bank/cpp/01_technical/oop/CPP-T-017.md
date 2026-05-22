---
id: CPP-T-017
role: cpp
type: technical
topic: oop
difficulty: medium
source: ai_generated
tags:
  - cpp
  - technical
  - oop
  - override
  - final
  - 可维护性
---

# 问题

override 和 final 关键字各自解决什么问题？

# 考察点

- override
- final
- 可维护性

# 参考答案

先给结论：override 让编译器帮你校验‘这真的是在重写父类虚函数’，避免因为签名不一致导致静默出错；final 则用来禁止继续重写或继续继承。它们的价值主要体现在代码演进期的可维护性。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- 为什么建议重写虚函数时都显式写上 override？
- final 除了限制继承，还有哪些设计含义？

# 相关知识

- 接口约束
- 编译期检查
- 继承边界
