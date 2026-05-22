---
id: JAVA-T-040
role: java
type: technical
topic: concurrency
difficulty: medium
source: ai_generated
tags:
  - java
  - technical
  - concurrency
  - ReentrantLock
  - 可中断
  - 公平锁
---

# 问题

synchronized 和 ReentrantLock 有什么区别？

# 考察点

- ReentrantLock
- 可中断
- 公平锁

# 参考答案

先给结论：两者都能做互斥，但 ReentrantLock 提供了可中断、可超时、公平锁、条件队列等更细的控制；synchronized 语法更简洁、由 JVM 深度优化。取舍要看你要的是能力还是简洁性。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- Condition 和 Object.wait/notify 的区别是什么？
- 公平锁为什么吞吐通常更低？

# 相关知识

- Condition
- 公平锁
- 锁优化
