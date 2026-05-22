---
id: JAVA-T-042
role: java
type: technical
topic: concurrency
difficulty: hard
source: ai_generated
tags:
  - java
  - technical
  - concurrency
  - ThreadLocal
  - 内存泄漏
  - 线程池
---

# 问题

ThreadLocal 为什么可能造成内存泄漏？

# 考察点

- ThreadLocal
- 内存泄漏
- 线程池

# 参考答案

先给结论：ThreadLocalMap 的 key 是弱引用，但 value 不是；当 key 被回收后，如果线程长期存活且没有及时清理，value 可能一直挂在线程上。在线程池环境中，这类泄漏尤其隐蔽。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 为什么在 finally 里 remove 很重要？
- 弱引用为什么不能完全杜绝泄漏？

# 相关知识

- 弱引用
- ThreadLocalMap
- 线程复用
