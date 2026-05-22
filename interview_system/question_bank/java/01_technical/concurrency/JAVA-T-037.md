---
id: JAVA-T-037
role: java
type: technical
topic: concurrency
difficulty: medium
source: ai_generated
tags:
  - java
  - technical
  - concurrency
  - ThreadLocal
  - 线程隔离
  - 上下文
---

# 问题

ThreadLocal 的作用和典型使用场景是什么？

# 考察点

- ThreadLocal
- 线程隔离
- 上下文

# 参考答案

先给结论：ThreadLocal 通过为每个线程保存独立变量副本，避免共享状态带来的同步成本。它常用于保存用户上下文、traceId、数据库会话等线程内传播数据，但一定要注意生命周期管理。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 为什么在线程池里更要小心 ThreadLocal？
- InheritableThreadLocal 有什么限制？

# 相关知识

- 上下文传递
- 线程池
- 内存泄漏
