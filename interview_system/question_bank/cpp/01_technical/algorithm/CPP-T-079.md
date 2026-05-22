---
id: CPP-T-079
role: cpp
type: technical
topic: algorithm
difficulty: medium
source: ai_generated
tags:
  - cpp
  - technical
  - algorithm
  - Top K
  - 堆
  - 复杂度
---

# 问题

Top K 问题为什么常用堆来做？

# 考察点

- Top K
- 堆
- 复杂度

# 参考答案

先给结论：当 K 远小于 N 时，维护一个大小为 K 的堆能把整体复杂度控制在 O(n log k)，通常比全量排序更划算。它尤其适合流式数据或无法一次性全部排序的场景。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- 为什么求最大 Top K 常常维护最小堆？
- 快速选择和堆各适合什么场景？

# 相关知识

- 最小堆
- 快速选择
- 流式数据
