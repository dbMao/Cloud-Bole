---
id: CPP-T-008
role: cpp
type: technical
topic: cpp_basic
difficulty: medium
source: ai_generated
tags:
  - cpp
  - technical
  - cpp_basic
  - inline
  - constexpr
  - 宏
---

# 问题

inline、constexpr 和宏分别解决什么问题？

# 考察点

- inline
- constexpr
- 宏

# 参考答案

先给结论：inline 主要帮助链接层面处理多重定义并给编译器内联优化机会，constexpr 强调编译期可求值，宏只是预处理文本替换。真正工程里应优先用语言特性替代宏，因为类型安全、作用域和调试体验都会更好。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- inline 一定会真正内联吗？
- constexpr 函数在运行期还能调用吗？

# 相关知识

- 预处理
- 编译期求值
- ODR
