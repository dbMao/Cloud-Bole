---
id: CPP-T-066
role: cpp
type: technical
topic: network
difficulty: medium
source: ai_generated
tags:
  - cpp
  - technical
  - network
  - Reactor
  - 事件驱动
  - 网络服务
---

# 问题

Reactor 模型是什么？为什么 C++ 网络服务常用它？

# 考察点

- Reactor
- 事件驱动
- 网络服务

# 参考答案

先给结论：Reactor 的核心是事件分发：由事件循环负责监听 IO 就绪，再把具体处理分派给对应回调或 handler。它适合大量连接的高并发网络服务，因为线程不需要为每个连接长期阻塞等待。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- 单 Reactor 和多 Reactor 的差异是什么？
- Reactor 和线程池通常如何配合？

# 相关知识

- 事件循环
- handler
- 多 Reactor
