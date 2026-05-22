---
id: CPP-T-005
role: cpp
type: technical
topic: cpp_basic
difficulty: medium
source: ai_generated
tags:
  - cpp
  - technical
  - cpp_basic
  - auto
  - decltype
  - 类型推导
---

# 问题

auto 和 decltype 的类型推导规则分别是什么？

# 考察点

- auto
- decltype
- 类型推导

# 参考答案

先给结论：auto 更像根据初始化表达式推断变量类型，decltype 更像按表达式规则精确获取类型信息。两者经常一起出现，但它们在保留引用、cv 限定符和表达式类别上的行为差异很大，答题时最好结合例子说明。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- decltype((x)) 和 decltype(x) 为什么可能不同？
- 为什么模板代码里 decltype 常和 auto 搭配返回值推导？

# 相关知识

- 类型萃取
- 引用折叠
- 返回值推导
