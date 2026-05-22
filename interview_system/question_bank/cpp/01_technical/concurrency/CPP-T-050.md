---
id: CPP-T-050
role: cpp
type: technical
topic: concurrency
difficulty: easy
source: ai_generated
tags:
  - cpp
  - technical
  - concurrency
  - mutex
  - lock_guard
  - unique_lock
---

# 问题

mutex、lock_guard 和 unique_lock 应该怎么选？

# 考察点

- mutex
- lock_guard
- unique_lock

# 参考答案

先给结论：mutex 是底层互斥量本体，lock_guard 是最轻量的 RAII 封装，unique_lock 则更灵活，支持延迟加锁、手动解锁、配合条件变量等待等场景。大多数简单临界区优先 lock_guard，复杂同步再考虑 unique_lock。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- 为什么条件变量通常配合 unique_lock？
- 手动 lock/unlock 为什么更容易出错？

# 相关知识

- RAII 锁
- 条件变量
- 异常安全
