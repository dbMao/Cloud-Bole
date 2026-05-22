---
id: PHP-T-058
role: php
type: technical
topic: network
difficulty: medium
source: ai_generated
tags:
  - php
  - technical
  - network
  - keepalive
  - connection_pool
---

# 问题

HTTP Keep-Alive 和连接复用为什么能提升接口性能？

# 考察点

- 减少建连成本
- 长连接复用
- 网关性能

# 参考答案

先讲结论：复用连接可以减少频繁 TCP 建连和 TLS 握手带来的成本，在高并发接口和服务间调用里效果很明显。

在工程里，这也是为什么 Nginx、网关、RPC 和数据库连接池都强调连接复用，因为重复建连本身就会吞掉不少延迟和资源。

容易踩坑的是 但连接不是越多越好，池子过大、空闲连接过多和超时配置不合理也会带来副作用。。面试回答时，最好把原理、适用场景和成本一起说出来。

# 可追问

- 为什么连接池配置不当反而会拖慢系统？
- Keep-Alive 和 HTTP/2 多路复用的关系是什么？

# 相关知识

- Keep-Alive
- 连接池
- TLS 握手
