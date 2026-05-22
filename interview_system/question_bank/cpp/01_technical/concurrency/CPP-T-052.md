---
id: CPP-T-052
role: cpp
type: technical
topic: concurrency
difficulty: medium
source: ai_generated
tags:
  - cpp
  - technical
  - concurrency
  - atomic
  - mutex
  - 同步原语
---

# 问题

atomic 和 mutex 应该如何取舍？

# 考察点

- atomic
- mutex
- 同步原语

# 参考答案

先给结论：atomic 适合非常小、非常明确的原子状态读写；mutex 更适合保护一组需要整体保持一致的不变量。答题时要强调：不是能用原子就一定更高级，复杂状态用锁往往更清晰、更安全。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- 为什么多字段一致性通常不适合只靠 atomic？
- CAS 自旋在高冲突下会遇到什么问题？

# 相关知识

- 原子操作
- 不变量
- CAS
