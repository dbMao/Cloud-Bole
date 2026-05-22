---
id: CPP-T-025
role: cpp
type: technical
topic: stl
difficulty: medium
source: ai_generated
tags:
  - cpp
  - technical
  - stl
  - emplace_back
  - push_back
  - 原位构造
---

# 问题

emplace_back 和 push_back 有什么区别？

# 考察点

- emplace_back
- push_back
- 原位构造

# 参考答案

先给结论：push_back 更像把一个已有对象放进容器，emplace_back 则是把构造参数直接交给容器，在内部原位构造对象。它不一定永远更快，但在避免中间临时对象时确实更有优势。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- 什么时候 emplace_back 的收益并不明显？
- 为什么错误的参数转发也可能让 emplace 变复杂？

# 相关知识

- 原位构造
- 临时对象
- 完美转发
