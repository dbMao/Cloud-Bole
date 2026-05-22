---
id: JAVA-T-080
role: java
type: technical
topic: algorithm
difficulty: medium
source: ai_generated
tags:
  - java
  - technical
  - algorithm
  - Top K
  - 堆
  - 排序
---

# 问题

Top K 问题为什么常用堆而不是全量排序？

# 考察点

- Top K
- 堆
- 排序

# 参考答案

先给结论：当 K 远小于 N 时，维护一个大小为 K 的堆能把整体复杂度控制在 O(n log k)，通常比先全量排序再截断更划算。面试里最好补充最大堆、最小堆和快速选择的适用差异。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 什么时候快速选择会更有优势？
- 流式数据的 Top K 为什么更适合堆？

# 相关知识

- 最小堆
- 快速选择
- 流式处理
