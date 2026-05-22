---
id: JAVA-T-014
role: java
type: technical
topic: collections
difficulty: easy
source: ai_generated
tags:
  - java
  - technical
  - collections
  - ArrayList
  - LinkedList
  - 随机访问
---

# 问题

ArrayList 和 LinkedList 的适用场景分别是什么？

# 考察点

- ArrayList
- LinkedList
- 随机访问

# 参考答案

先给结论：ArrayList 基于动态数组，随机访问快、内存更紧凑；LinkedList 适合频繁在已知节点附近插入删除，但遍历和对象开销更大。实战里大多数场景优先选 ArrayList。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 为什么 LinkedList 在业务代码里并不常见？
- ArrayList 删除元素为什么也可能很慢？

# 相关知识

- 动态数组
- 链表
- CPU 缓存友好性
