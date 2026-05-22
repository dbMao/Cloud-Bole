---
id: JAVA-T-041
role: java
type: technical
topic: concurrency
difficulty: hard
source: ai_generated
tags:
  - java
  - technical
  - concurrency
  - AQS
  - 同步器
  - 队列
---

# 问题

AQS 是什么？ReentrantLock 和 CountDownLatch 为什么都基于它？

# 考察点

- AQS
- 同步器
- 队列

# 参考答案

先给结论：AQS 可以理解为一套基于状态值和等待队列的同步框架。很多并发组件都在它之上实现获取资源失败后入队等待、被唤醒再竞争的流程，所以掌握 AQS 能把很多并发工具串起来理解。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 独占模式和共享模式的区别是什么？
- AQS 为什么通常要配合 CAS 使用？

# 相关知识

- CLH 队列
- state
- 共享与独占
