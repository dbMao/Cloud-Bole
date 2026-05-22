---
id: CPP-T-026
role: cpp
type: technical
topic: stl
difficulty: medium
source: ai_generated
tags:
  - cpp
  - technical
  - stl
  - sort
  - stable_sort
  - 稳定性
---

# 问题

sort 和 stable_sort 的区别是什么？

# 考察点

- sort
- stable_sort
- 稳定性

# 参考答案

先给结论：两者都能排序，但 stable_sort 额外保证相等元素的相对顺序不变，代价通常是更高的空间或实现成本。面试里要能说出‘稳定性是否是业务需求’而不是只背名字。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- 什么场景下稳定排序非常关键？
- 为什么多关键字排序经常依赖稳定性？

# 相关知识

- 稳定排序
- 多关键字排序
- 复杂度
