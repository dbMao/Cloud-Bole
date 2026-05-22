---
id: JAVA-T-079
role: java
type: technical
topic: algorithm
difficulty: medium
source: ai_generated
tags:
  - java
  - technical
  - algorithm
  - LRU
  - 哈希表
  - 双向链表
---

# 问题

LRU 缓存为什么常用哈希表加双向链表实现？

# 考察点

- LRU
- 哈希表
- 双向链表

# 参考答案

先给结论：哈希表负责 O(1) 定位节点，双向链表负责 O(1) 把节点移动到头部或淘汰尾部，所以两者组合能同时满足查找和更新效率。回答时可以顺手说明为什么单链表或数组都不够理想。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 为什么 Java 里的 LinkedHashMap 能快速实现 LRU？
- 多线程场景下 LRU 需要额外考虑什么？

# 相关知识

- LinkedHashMap
- 淘汰策略
- O(1)
