---
id: PHP-T-044
role: php
type: technical
topic: mysql
difficulty: hard
source: ai_generated
tags:
  - php
  - technical
  - mysql
  - explain
  - slow_sql
---

# 问题

排查一条慢 SQL 时，`EXPLAIN` 通常重点看哪些信息？

# 考察点

- 执行计划解读
- 索引命中情况
- 优化思路

# 参考答案

先讲结论：`EXPLAIN` 的价值在于帮助你看到 SQL 预期怎么执行，例如访问类型、命中索引、扫描行数、是否临时表和文件排序等。

在工程里，排查时不能只看某一个字段，而要结合 SQL 语义、数据量、索引设计和 where/order by/group by 一起分析。

容易踩坑的是 很多人会背字段名，却不会把执行计划和实际优化动作对应起来，这是面试常见失分点。。面试回答时，最好把原理、适用场景和成本一起说出来。

# 可追问

- `type=ALL` 一定就是坏事吗？
- 为什么扫描行数和返回行数都值得看？

# 相关知识

- EXPLAIN
- 执行计划
- filesort
- temporary
