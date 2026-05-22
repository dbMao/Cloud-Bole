---
id: CPP-T-033
role: cpp
type: technical
topic: memory_management
difficulty: medium
source: ai_generated
tags:
  - cpp
  - technical
  - memory_management
  - 智能指针
  - unique_ptr
  - shared_ptr
---

# 问题

unique_ptr、shared_ptr 和 weak_ptr 分别适合什么场景？

# 考察点

- 智能指针
- unique_ptr
- shared_ptr

# 参考答案

先给结论：unique_ptr 表达独占所有权，shared_ptr 表达共享所有权，weak_ptr 用来观察 shared_ptr 管理的对象而不增加引用计数。答题时要强调：智能指针不是越多越好，关键是正确表达所有权关系。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- 为什么默认应优先考虑 unique_ptr？
- weak_ptr 为什么不参与对象生命周期拥有？

# 相关知识

- 所有权
- 引用计数
- 资源管理
