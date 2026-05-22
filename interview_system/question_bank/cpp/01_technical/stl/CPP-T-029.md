---
id: CPP-T-029
role: cpp
type: technical
topic: stl
difficulty: hard
source: ai_generated
tags:
  - cpp
  - technical
  - stl
  - unordered_map
  - 哈希冲突
  - rehash
---

# 问题

unordered_map 在哈希冲突和 rehash 时会发生什么？

# 考察点

- unordered_map
- 哈希冲突
- rehash

# 参考答案

先给结论：unordered_map 平时看起来像 O(1)，但冲突严重时桶内查找会退化。rehash 会重新分桶并迁移元素，这既影响性能，也会影响迭代器稳定性，所以热点路径上要对负载因子和容量预估有概念。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- 为什么 reserve 能帮助降低 rehash 次数？
- 最坏情况下 unordered_map 复杂度会退化成什么？

# 相关知识

- 负载因子
- 桶
- 容量预估
