---
id: PHP-T-055
role: php
type: technical
topic: network
difficulty: easy
source: ai_generated
tags:
  - php
  - technical
  - network
  - http_https
  - tls
---

# 问题

HTTP 和 HTTPS 的核心区别是什么？

# 考察点

- 明文与加密传输
- 证书体系
- 安全价值

# 参考答案

先讲结论：HTTP 默认是明文传输，HTTPS 在 HTTP 之下增加了 TLS，提供加密、完整性校验和服务端身份校验。

在工程里，对登录、支付、后台接口和任何包含敏感信息的场景，HTTPS 基本都是默认要求。

容易踩坑的是 如果只回答“HTTPS 更安全”，最好再补一句它具体解决了窃听、篡改和伪装问题。。面试回答时，最好把原理、适用场景和成本一起说出来。

# 可追问

- TLS 只解决加密，不解决业务权限，对吗？
- 为什么证书校验失败时浏览器会报警？

# 相关知识

- HTTPS
- TLS
- 证书
