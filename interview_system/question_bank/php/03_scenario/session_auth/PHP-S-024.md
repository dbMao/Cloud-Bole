---
id: PHP-S-024
role: php
type: scenario
topic: session_auth
difficulty: hard
source: ai_generated
tags:
  - php
  - scenario
  - session_auth
---

# 问题

如果你要重构登录流程，既要防 Session Fixation，又要防 CSRF，还要兼顾多端接入，你会怎么设计？

# 考察点

- 登录链路安全设计
- 多终端兼容
- 会话切换

# 参考答案

我会先把 Web 和移动端分开看：Web 端更关注 Cookie、Session、CSRF Token 和 SameSite；移动端更常用 Token 体系，但同样要防重放、失窃和刷新链路问题。

对 Session 登录，要在登录成功后重新生成 Session ID，并对关键表单和状态修改操作加 CSRF 防护；对 Token 登录，则要控制有效期、刷新策略和设备绑定。

这类设计题关键不是堆名词，而是把不同终端的信任边界和攻击面说清楚。

# 可追问

- 为什么登录成功后必须重建 Session ID？
- 移动端为什么通常不讨论传统 CSRF，但仍然有其他风险？

# 处理框架

1. 先按 Web 和移动端拆开认证模式。
2. 为 Web 端设计 Session 轮换和 CSRF 防护。
3. 为 Token 端设计刷新、撤销和设备绑定。
4. 统一处理登录、退出和会话过期。
5. 补审计和风控能力。

# 相关知识

- Session Fixation
- CSRF
- 多端认证
