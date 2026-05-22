---
id: PHP-T-030
role: php
type: technical
topic: laravel_thinkphp
difficulty: easy
source: ai_generated
tags:
  - php
  - technical
  - laravel_thinkphp
  - orm
  - query_builder
---

# 问题

Eloquent ORM 和 Query Builder 分别适合什么场景？

# 考察点

- ORM 与 SQL 抽象
- 开发效率
- 性能权衡

# 参考答案

先讲结论：Eloquent 更强调模型关系和面向对象表达，适合常规业务开发；Query Builder 更贴近 SQL 组合，适合复杂查询和对语句控制要求更高的场景。

在工程里，在中后台常规 CRUD 中，ORM 能提升开发效率；但遇到复杂联表、统计查询、大批量更新时，通常要回到 Builder 或原生 SQL。

容易踩坑的是 误区是把 ORM 当成万能方案，结果遇到 N+1、复杂 SQL 和性能问题时没有切换意识。。面试回答时，最好把概念、适用场景和典型问题一起讲清楚。

# 可追问

- 什么时候应该放弃 ORM 回到原生 SQL？
- 为什么 ORM 容易带来 N+1 问题？

# 相关知识

- Eloquent
- Query Builder
- N+1
