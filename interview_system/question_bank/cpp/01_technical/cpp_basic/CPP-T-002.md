---
id: CPP-T-002
role: cpp
type: technical
topic: cpp_basic
difficulty: easy
source: ai_generated
tags:
  - cpp
  - technical
  - cpp_basic
  - const
  - 只读语义
  - 成员函数
---

# 问题

const 在 C++ 里修饰变量、指针、引用和成员函数时分别是什么意思？

# 考察点

- const
- 只读语义
- 成员函数

# 参考答案

先给结论：const 的核心价值是表达不变性约束。修饰变量表示值不能改，修饰指针时要区分“指针本身不能变”还是“指向内容不能变”，修饰引用通常意味着通过该引用不能修改目标对象，修饰成员函数则表示该函数承诺不修改对象的逻辑状态。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- const 成员函数里为什么 this 的类型会变化？
- mutable 关键字通常用在什么场景？

# 相关知识

- 顶层 const
- 底层 const
- mutable
