---
id: JAVA-T-018
role: java
type: technical
topic: collections
difficulty: medium
source: ai_generated
tags:
  - java
  - technical
  - collections
  - TreeMap
  - 有序
  - 红黑树
---

# 问题

TreeMap 为什么能保持有序？它和 HashMap 的取舍是什么？

# 考察点

- TreeMap
- 有序
- 红黑树

# 参考答案

先给结论：TreeMap 底层基于红黑树，所以能按自然顺序或比较器维持有序遍历。代价是增删查的常数项更高，也要求 key 具备稳定的比较规则。是否选择它，取决于你是否真的需要有序性。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- Comparator 和 Comparable 应该怎么选？
- TreeMap 能接受 null key 吗？

# 相关知识

- 红黑树
- 排序规则
- NavigableMap
