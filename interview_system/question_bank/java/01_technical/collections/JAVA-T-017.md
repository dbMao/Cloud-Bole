---
id: JAVA-T-017
role: java
type: technical
topic: collections
difficulty: medium
source: ai_generated
tags:
  - java
  - technical
  - collections
  - HashMap
  - 数组加链表
  - 树化
---

# 问题

HashMap 的底层结构以及 put/get 过程是怎样的？

# 考察点

- HashMap
- 数组加链表
- 树化

# 参考答案

先给结论：HashMap 在 JDK8 里通常是数组加链表加红黑树。put 时先定位桶，再在桶内比较 hash 和 key；get 也是先定位桶，再在链表或树里查找。高碰撞场景下会触发树化来降低查找开销。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 为什么扩容后元素位置会变化？
- 红黑树化一定能提升性能吗？

# 相关知识

- hash 扰动
- 红黑树
- 负载因子
