---
id: CPP-T-077
role: cpp
type: technical
topic: algorithm
difficulty: easy
source: ai_generated
tags:
  - cpp
  - technical
  - algorithm
  - BFS
  - DFS
  - 图遍历
---

# 问题

BFS 和 DFS 分别更适合什么类型的问题？

# 考察点

- BFS
- DFS
- 图遍历

# 参考答案

先给结论：BFS 更适合分层、最短步数和逐层扩展问题，DFS 更适合枚举、回溯和深度探索。真正答得好，要能把‘搜索顺序’和‘空间使用’的差异也讲出来。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- 为什么无权图最短路常用 BFS？
- 回溯问题为什么更偏向 DFS？

# 相关知识

- 队列
- 递归
- 图遍历
