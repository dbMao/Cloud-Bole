---
id: PHP-T-066
role: php
type: technical
topic: security
difficulty: hard
source: ai_generated
tags:
  - php
  - technical
  - security
  - session_fixation
  - cookie_security
---

# 问题

什么是 Session Fixation？Cookie 安全属性通常应该怎么设置？

# 考察点

- 会话固定攻击
- 登录态安全
- Cookie 配置

# 参考答案

先讲结论：Session Fixation 指攻击者先让受害者使用一个已知 Session ID，再诱导其登录，从而劫持登录后的会话。

在工程里，治理上通常要在登录成功后重新生成 Session ID，同时给 Cookie 配置 `HttpOnly`、`Secure`、`SameSite` 等安全属性。

容易踩坑的是 如果项目只关注“能登录成功”，却不关注会话切换、注销、跨域和固定攻击，登录链路依然不安全。。面试里如果能把风险、治理方式和业务影响连起来讲，会更有说服力。

# 可追问

- 为什么登录成功后要重建 Session ID？
- `HttpOnly` 和 `Secure` 分别在防什么？

# 相关知识

- Session Fixation
- HttpOnly
- Secure
- SameSite
