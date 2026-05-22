---
id: JAVA-T-039
role: java
type: technical
topic: concurrency
difficulty: medium
source: ai_generated
tags:
  - java
  - technical
  - concurrency
  - CAS
  - 乐观锁
  - ABA
---

# 问题

CAS 是什么？ABA 问题怎么理解？

# 考察点

- CAS
- 乐观锁
- ABA

# 参考答案

先给结论：CAS 通过比较内存中的旧值是否未变来决定是否更新，避免了很多轻量级同步的阻塞成本。但如果值从 A 变成 B 又回到 A，CAS 可能误以为没有变化，这就是 ABA 问题。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- AtomicStampedReference 是怎么解决 ABA 的？
- CAS 一定比锁快吗？

# 相关知识

- 自旋
- 版本号
- 原子类
