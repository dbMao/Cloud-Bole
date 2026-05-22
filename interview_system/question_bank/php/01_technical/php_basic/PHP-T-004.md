---
id: PHP-T-004
role: php
type: technical
topic: php_basic
difficulty: easy
source: ai_generated
tags:
  - php
  - technical
  - php_basic
  - cookie
  - session
---

# 问题

Cookie 和 Session 的区别是什么？

# 考察点

- 客户端与服务端状态
- 身份保持机制
- 安全边界

# 参考答案

先讲结论：Cookie 主要保存在客户端，Session 主要保存在服务端，客户端通常只持有一个会话标识。

在工程里，在登录态保持里，常见做法是浏览器带上 Cookie 中的 Session ID，服务端再根据这个 ID 找到对应会话数据。

容易踩坑的是 如果只理解成“一个前端存、一个后端存”还不够，还要讲到过期时间、跨节点共享、劫持风险和安全属性。。面试回答时，最好把概念、典型场景和常见误区一起说明。

# 可追问

- 为什么分布式系统里 Session 往往要做共享？
- Cookie 应该设置哪些安全属性？

# 相关知识

- Session ID
- SameSite
- 分布式会话
