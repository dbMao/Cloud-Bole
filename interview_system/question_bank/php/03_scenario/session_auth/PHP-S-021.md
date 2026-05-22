---
id: PHP-S-021
role: php
type: scenario
topic: session_auth
difficulty: medium
source: ai_generated
tags:
  - php
  - scenario
  - session_auth
---

# 问题

如果应用做了多机部署，用户经常出现“刚登录又掉线”，你会怎么排查登录态问题？

# 考察点

- 分布式会话
- 跨节点一致性
- Cookie 配置

# 参考答案

我会先确认登录态到底是存 Session、Token 还是 JWT，然后看多机之间是否共享会话存储，以及负载均衡、域名、Cookie 配置是否一致。

很多“随机掉线”问题其实不是鉴权代码错，而是 Session 没共享、Cookie 域或 SameSite 配置不对、回源节点切换后读不到状态。

排查这类问题要把浏览器、网关和应用端都串起来看，而不是只查后端日志。

# 可追问

- 为什么多节点下 Session 常常需要共享存储？
- Cookie 域名配置不一致会带来什么表现？

# 处理框架

1. 先确认登录态载体和存储位置。
2. 检查多节点是否共享会话数据。
3. 核对 Cookie 域、路径、过期时间和 SameSite。
4. 结合负载均衡和请求路径复现问题。
5. 修复后验证不同节点切换下登录态是否稳定。

# 相关知识

- 分布式 Session
- Cookie
- 负载均衡
