---
id: CPP-T-039
role: cpp
type: technical
topic: memory_management
difficulty: hard
source: ai_generated
tags:
  - cpp
  - technical
  - memory_management
  - placement new
  - 对象重建
  - 手动生命周期
---

# 问题

placement new 适合什么场景？使用时有什么风险？

# 考察点

- placement new
- 对象重建
- 手动生命周期

# 参考答案

先给结论：placement new 允许你在一块已分配好的内存上原地构造对象，常见于对象池、共享内存或自定义容器。它的风险在于对象生命周期需要你手动管理，析构和重建顺序一旦处理错，问题会非常隐蔽。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- placement new 为什么通常要配合显式析构？
- 它和普通 new 的职责边界有什么不同？

# 相关知识

- 对象池
- 显式析构
- 自定义内存
