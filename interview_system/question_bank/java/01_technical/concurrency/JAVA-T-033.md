---
id: JAVA-T-033
role: java
type: technical
topic: concurrency
difficulty: easy
source: ai_generated
tags:
  - java
  - technical
  - concurrency
  - synchronized
  - 互斥
  - 可见性
---

# 问题

synchronized 能解决什么问题？常见用法有哪些？

# 考察点

- synchronized
- 互斥
- 可见性

# 参考答案

先给结论：synchronized 既能保证临界区互斥，也能建立进入和退出监视器时的内存可见性。回答时最好区分锁对象、实例方法和静态方法三种用法，并补一句它不可中断、无法公平的特点。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- synchronized 能保证原子性、可见性还是有序性？
- 锁住 this 和锁住类对象有什么区别？

# 相关知识

- 对象监视器
- 可见性
- 锁粒度
