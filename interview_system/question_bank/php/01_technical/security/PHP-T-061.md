---
id: PHP-T-061
role: php
type: technical
topic: security
difficulty: easy
source: ai_generated
tags:
  - php
  - technical
  - security
  - sql_injection
  - prepared_statement
---

# 问题

什么是 SQL 注入？在 PHP 项目里通常怎么防？

# 考察点

- 输入拼接风险
- 参数化查询
- 最小权限

# 参考答案

先讲结论：SQL 注入的根源是把用户输入直接拼进 SQL 语句，导致攻击者能改变原本的查询含义。

在工程里，在 PHP 项目里，首选方案是参数化查询或 ORM 绑定参数，其次再配合输入校验、权限最小化和日志审计。

容易踩坑的是 只靠手工转义字符串并不稳，一旦某处漏掉或使用姿势不一致，就仍然有风险。。面试里如果能把风险、治理方式和业务影响连起来讲，会更有说服力。

# 可追问

- 预编译为什么比手工转义更可靠？
- 为什么数据库账号也要做最小权限？

# 相关知识

- SQL 注入
- 预编译
- 最小权限
