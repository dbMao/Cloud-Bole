---
id: CPP-T-021
role: cpp
type: technical
topic: stl
difficulty: easy
source: ai_generated
tags:
  - cpp
  - technical
  - stl
  - vector
  - deque
  - list
---

# 问题

vector、deque 和 list 分别适合什么场景？

# 考察点

- vector
- deque
- list

# 参考答案

先给结论：vector 连续内存、缓存友好、随机访问快，是默认首选；deque 适合头尾都频繁操作；list 适合在已知位置插入删除，但内存局部性差、额外指针开销大。工程里 list 的使用远比很多人想象得少。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- 为什么很多场景即使频繁插入也未必首选 list？
- deque 和 vector 在内存布局上有什么不同？

# 相关知识

- 连续内存
- 缓存友好
- 随机访问
