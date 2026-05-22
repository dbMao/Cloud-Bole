---
id: PHP-T-056
role: php
type: technical
topic: network
difficulty: easy
source: ai_generated
tags:
  - php
  - technical
  - network
  - auth
  - jwt
---

# 问题

Session、Token、JWT 分别适合什么认证场景？

# 考察点

- 认证方式对比
- 有状态与无状态
- 服务端协作

# 参考答案

先讲结论：Session 更偏服务端有状态会话，Token 是更宽泛的令牌概念，JWT 则是一种自包含声明的 Token 格式。

在工程里，单体后台系统常用 Session，多服务接口和移动端更常见 Token/JWT，但具体选型还要看注销、续期、风控和权限变更需求。

容易踩坑的是 误区是把 JWT 当成“天然更高级”的方案，实际上它也会带来撤销困难和载荷膨胀等问题。。面试回答时，最好把原理、适用场景和成本一起说出来。

# 可追问

- JWT 为什么在强制下线场景里比较麻烦？
- Session 在多节点下通常怎么共享？

# 相关知识

- Session
- Token
- JWT
