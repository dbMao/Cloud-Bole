---
id: PHP-T-062
role: php
type: technical
topic: security
difficulty: medium
source: ai_generated
tags:
  - php
  - technical
  - security
  - xss
  - csrf
---

# 问题

XSS 和 CSRF 分别是什么？它们的防护重点有什么不同？

# 考察点

- 前端脚本注入
- 跨站请求伪造
- 输出与请求防护

# 参考答案

先讲结论：XSS 的重点是恶意脚本被注入并执行，CSRF 的重点是借用户已登录状态发起伪造请求。

在工程里，所以 XSS 更偏输出编码、内容过滤和 CSP，CSRF 更偏 Token、SameSite Cookie 和关键操作二次校验。

容易踩坑的是 这两类问题经常被混淆，但它们的攻击路径和治理重点并不一样。。面试里如果能把风险、治理方式和业务影响连起来讲，会更有说服力。

# 可追问

- 为什么 XSS 会进一步放大 CSRF 风险？
- SameSite 对 CSRF 防护有什么帮助？

# 相关知识

- XSS
- CSRF
- 输出编码
- SameSite
