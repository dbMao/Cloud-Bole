---
id: PHP-T-063
role: php
type: technical
topic: security
difficulty: medium
source: ai_generated
tags:
  - php
  - technical
  - security
  - password
  - hashing
---

# 问题

密码为什么不能直接做 md5 存库？PHP 里更推荐怎么处理？

# 考察点

- 密码存储安全
- 慢哈希算法
- 框架函数

# 参考答案

先讲结论：密码哈希和普通摘要不是一回事。像 md5、sha1 这类通用摘要算法太快，面对撞库和暴力破解时防护能力不足。

在工程里，PHP 里更推荐 `password_hash` 和 `password_verify` 这类接口，它们会结合 bcrypt 或 Argon2 这类更适合密码存储的慢哈希算法。

容易踩坑的是 很多项目不是不知道哈希，而是忽略了盐值、成本参数和升级策略。。面试里如果能把风险、治理方式和业务影响连起来讲，会更有说服力。

# 可追问

- 为什么密码哈希算法“慢”反而是优势？
- 旧系统从 md5 升级到新算法一般怎么迁移？

# 相关知识

- password_hash
- bcrypt
- Argon2
