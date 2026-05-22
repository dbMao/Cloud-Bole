---
id: CPP-T-055
role: cpp
type: technical
topic: concurrency
difficulty: hard
source: ai_generated
tags:
  - cpp
  - technical
  - concurrency
  - memory_order
  - 内存模型
  - 可见性
---

# 问题

C++ 内存模型里的 memory_order 应该怎么理解？

# 考察点

- memory_order
- 内存模型
- 可见性

# 参考答案

先给结论：memory_order 本质是在描述原子操作对编译器和 CPU 重排的约束强度。很多业务代码只用顺序一致就够了，但在高性能无锁结构里，release/acquire、relaxed 等语义必须真正理解后才能安全使用。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- 为什么错误的 memory_order 代码可能‘大多数时候都正常’？
- release/acquire 最典型的使用场景是什么？

# 相关知识

- 顺序一致性
- release/acquire
- 重排
