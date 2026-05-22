---
id: JAVA-T-020
role: java
type: technical
topic: collections
difficulty: hard
source: ai_generated
tags:
  - java
  - technical
  - collections
  - ConcurrentHashMap
  - CAS
  - 细粒度锁
---

# 问题

JDK8 的 ConcurrentHashMap 是如何保证并发安全的？

# 考察点

- ConcurrentHashMap
- CAS
- 细粒度锁

# 参考答案

先给结论：JDK8 的 ConcurrentHashMap 用 CAS、volatile 和桶级别同步协同实现并发安全，不再像早期那样依赖 Segment 分段锁。它的目标不是无锁，而是在热点冲突下把锁粒度压得更细。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 为什么说 ConcurrentHashMap 适合高并发读多写少场景？
- size 统计为什么可能不是强实时精确值？

# 相关知识

- volatile
- CAS
- 桶级锁
