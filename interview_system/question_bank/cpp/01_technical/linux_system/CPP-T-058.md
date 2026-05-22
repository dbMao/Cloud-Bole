---
id: CPP-T-058
role: cpp
type: technical
topic: linux_system
difficulty: medium
source: ai_generated
tags:
  - cpp
  - technical
  - linux_system
  - select
  - poll
  - epoll
---

# 问题

select、poll 和 epoll 有什么区别？

# 考察点

- select
- poll
- epoll

# 参考答案

先给结论：三者都能做 IO 多路复用，但 select 有 fd 数量上限且每次都要全量遍历，poll 没有位图上限但本质仍是线性扫描，epoll 则把关注集合和活跃事件分离，更适合大量连接场景。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- 为什么说 epoll 的优势主要体现在高并发连接数而不是所有场景？
- LT 和 ET 模式该怎么理解？

# 相关知识

- IO 多路复用
- LT/ET
- 活跃事件
