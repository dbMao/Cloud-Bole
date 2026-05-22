---
id: CPP-T-067
role: cpp
type: technical
topic: network
difficulty: hard
source: ai_generated
tags:
  - cpp
  - technical
  - network
  - TIME_WAIT
  - 连接关闭
  - 端口消耗
---

# 问题

TIME_WAIT 过多时你会如何分析和治理？

# 考察点

- TIME_WAIT
- 连接关闭
- 端口消耗

# 参考答案

先给结论：TIME_WAIT 过多不一定是 bug，先要判断是不是短连接模式和主动关闭角色导致。真正治理时通常从连接复用、长连接化、关闭策略和流量模型入手，而不是一上来就改内核参数。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- 为什么不能只靠缩短 TIME_WAIT 参数粗暴解决？
- 客户端和服务端谁更容易积累 TIME_WAIT？

# 相关知识

- 短连接
- 端口资源
- 连接复用
