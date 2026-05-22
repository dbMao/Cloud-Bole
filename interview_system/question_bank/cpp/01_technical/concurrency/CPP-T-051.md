---
id: CPP-T-051
role: cpp
type: technical
topic: concurrency
difficulty: medium
source: ai_generated
tags:
  - cpp
  - technical
  - concurrency
  - condition_variable
  - 等待条件
  - 虚假唤醒
---

# 问题

condition_variable 应该如何正确使用？

# 考察点

- condition_variable
- 等待条件
- 虚假唤醒

# 参考答案

先给结论：正确用法通常是‘持锁检查条件，不满足则 wait，在被唤醒后再次检查条件’。重点不是会写 wait，而是理解条件变量只负责通知，真正的业务条件仍由共享状态表达。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- 为什么 wait 前后都要检查谓词？
- notify_one 和 notify_all 怎么取舍？

# 相关知识

- 虚假唤醒
- 谓词检查
- 共享状态
