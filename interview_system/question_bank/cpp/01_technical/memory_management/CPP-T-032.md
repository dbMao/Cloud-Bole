---
id: CPP-T-032
role: cpp
type: technical
topic: memory_management
difficulty: easy
source: ai_generated
tags:
  - cpp
  - technical
  - memory_management
  - new
  - delete
  - malloc
---

# 问题

new/delete 和 malloc/free 有什么核心区别？

# 考察点

- new
- delete
- malloc

# 参考答案

先给结论：malloc/free 是 C 风格内存分配接口，只管字节块；new/delete 除了分配释放内存，还会负责对象构造和析构。C++ 里如果对象有非平凡构造或析构，混用两套体系非常危险。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- placement new 和普通 new 的关系是什么？
- new 失败时和 malloc 失败时的行为有什么区别？

# 相关知识

- 构造函数
- 析构函数
- 异常行为
