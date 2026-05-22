---
id: JAVA-T-035
role: java
type: technical
topic: concurrency
difficulty: medium
source: ai_generated
tags:
  - java
  - technical
  - concurrency
  - volatile
  - 可见性
  - 禁止重排
---

# 问题

volatile 能保证什么，又不能保证什么？

# 考察点

- volatile
- 可见性
- 禁止重排

# 参考答案

先给结论：volatile 能保证写入对其他线程可见，并在一定程度上禁止指令重排，但它不能把复合操作变成原子操作。面试里经常会追问“i++ 为什么依然不安全”，这点一定要说透。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- volatile 为什么常和双重检查单例一起出现？
- 哪些场景必须升级为锁或原子类？

# 相关知识

- JMM
- happens-before
- 双重检查锁
