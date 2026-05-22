---
id: JAVA-T-019
role: java
type: technical
topic: collections
difficulty: hard
source: ai_generated
tags:
  - java
  - technical
  - collections
  - HashMap
  - 线程安全
  - 并发修改
---

# 问题

HashMap 为什么线程不安全？

# 考察点

- HashMap
- 线程安全
- 并发修改

# 参考答案

先给结论：HashMap 没有为并发读写提供同步保证，多线程下可能出现数据覆盖、链表或树结构被并发破坏，以及 resize 期间读取到不一致结果。面试里最好把风险和出现条件都说清楚。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- JDK7 和 JDK8 在并发扩容问题上有什么差异？
- 只读场景下 HashMap 一定不安全吗？

# 相关知识

- 并发写入
- resize
- 可见性
