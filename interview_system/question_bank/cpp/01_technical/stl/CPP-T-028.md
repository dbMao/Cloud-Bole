---
id: CPP-T-028
role: cpp
type: technical
topic: stl
difficulty: medium
source: ai_generated
tags:
  - cpp
  - technical
  - stl
  - priority_queue
  - 比较器
  - 堆
---

# 问题

priority_queue 自定义比较器时要注意什么？

# 考察点

- priority_queue
- 比较器
- 堆

# 参考答案

先给结论：priority_queue 默认是大顶堆，自定义比较器时最容易出错的点是‘比较器语义和你想要的堆顶元素方向相反’。回答时最好配合最大堆、最小堆和 pair 结构举个例子。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- 为什么很多人会把比较器方向写反？
- Top K 问题里通常更偏向最小堆还是最大堆？

# 相关知识

- 堆
- 比较器
- Top K
