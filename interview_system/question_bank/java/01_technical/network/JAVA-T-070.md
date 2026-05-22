---
id: JAVA-T-070
role: java
type: technical
topic: network
difficulty: medium
source: ai_generated
tags:
  - java
  - technical
  - network
  - HTTPS
  - TLS
  - 证书校验
---

# 问题

HTTPS 建连过程中发生了什么？

# 考察点

- HTTPS
- TLS
- 证书校验

# 参考答案

先给结论：HTTPS 本质上是在 TCP 之上完成 TLS 握手：协商算法、校验证书、交换会话密钥，然后再用对称加密传业务数据。好的回答要把“身份认证”和“数据加密”两件事区分开。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 为什么握手阶段更常用非对称加密，而传输阶段更常用对称加密？
- 证书链校验失败通常意味着什么？

# 相关知识

- TLS
- 证书链
- 对称加密
