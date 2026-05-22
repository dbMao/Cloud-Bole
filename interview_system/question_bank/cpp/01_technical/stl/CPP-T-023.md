---
id: CPP-T-023
role: cpp
type: technical
topic: stl
difficulty: easy
source: ai_generated
tags:
  - cpp
  - technical
  - stl
  - set
  - multiset
  - unordered_set
---

# 问题

set、multiset 和 unordered_set 各自适合什么场景？

# 考察点

- set
- multiset
- unordered_set

# 参考答案

先给结论：set 适合去重且保持有序，multiset 允许重复元素并维持排序，unordered_set 更偏向快速判重。选择时要看你是更需要顺序语义，还是更看重平均查询效率。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- multiset 删除元素时为什么要留意接口差异？
- 有序 set 为什么适合做区间查询？

# 相关知识

- 有序容器
- 哈希容器
- 判重
