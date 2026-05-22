---
id: JAVA-T-069
role: java
type: technical
topic: network
difficulty: medium
source: ai_generated
tags:
  - java
  - technical
  - network
  - 四次挥手
  - TIME_WAIT
  - 可靠关闭
---

# 问题

TCP 四次挥手和 TIME_WAIT 的意义是什么？

# 考察点

- 四次挥手
- TIME_WAIT
- 可靠关闭

# 参考答案

先给结论：四次挥手本质是双方的发送和接收能力分别关闭，而 TIME_WAIT 是为了保证最后的 ACK 可重传、同时让旧连接报文自然过期。面试里要说出它是可靠性成本，不是简单浪费。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- TIME_WAIT 过多时该怎么分析？
- 为什么主动关闭方通常进入 TIME_WAIT？

# 相关知识

- 连接关闭
- 端口复用
- 可靠传输
