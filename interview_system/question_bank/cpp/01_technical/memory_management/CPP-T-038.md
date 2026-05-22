---
id: CPP-T-038
role: cpp
type: technical
topic: memory_management
difficulty: hard
source: ai_generated
tags:
  - cpp
  - technical
  - memory_management
  - shared_ptr
  - 循环引用
  - 内存泄漏
---

# 问题

shared_ptr 循环引用为什么会导致对象无法释放？

# 考察点

- shared_ptr
- 循环引用
- 内存泄漏

# 参考答案

先给结论：shared_ptr 基于引用计数释放对象，只要计数不归零，对象就不会析构。两个对象互相持有 shared_ptr 时，即使外部都不再引用，它们的计数也可能互相撑住，因此需要用 weak_ptr 打破环。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- 为什么父子节点关系常常要引入 weak_ptr？
- 循环引用和普通内存泄漏在排查上有什么差别？

# 相关知识

- 引用计数
- weak_ptr
- 对象图
