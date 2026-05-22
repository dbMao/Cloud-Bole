---
id: CPP-T-027
role: cpp
type: technical
topic: stl
difficulty: medium
source: ai_generated
tags:
  - cpp
  - technical
  - stl
  - lower_bound
  - upper_bound
  - 二分查找
---

# 问题

lower_bound 和 upper_bound 适合解决什么问题？

# 考察点

- lower_bound
- upper_bound
- 二分查找

# 参考答案

先给结论：它们本质是在有序区间里做边界查找：lower_bound 找第一个不小于目标的位置，upper_bound 找第一个大于目标的位置。很多计数、去重、区间统计问题都能借它们快速落地。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- 为什么必须先保证区间有序？
- equal_range 和这两个接口是什么关系？

# 相关知识

- 二分边界
- 有序区间
- equal_range
