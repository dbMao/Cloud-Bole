---
id: CPP-T-022
role: cpp
type: technical
topic: stl
difficulty: easy
source: ai_generated
tags:
  - cpp
  - technical
  - stl
  - map
  - unordered_map
  - 有序性
---

# 问题

map 和 unordered_map 该如何选？

# 考察点

- map
- unordered_map
- 有序性

# 参考答案

先给结论：如果需要有序遍历、范围查询或稳定的复杂度上界，map 更合适；如果更看重平均查找效率且不需要顺序，unordered_map 常常更合适。面试里别忘了补充哈希质量和最坏情况退化。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- 为什么 unordered_map 不一定总比 map 快？
- 什么时候有序性本身就是功能需求？

# 相关知识

- 红黑树
- 哈希表
- 最坏复杂度
