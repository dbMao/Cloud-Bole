---
id: PHP-T-037
role: php
type: technical
topic: mysql
difficulty: easy
source: ai_generated
tags:
  - php
  - technical
  - mysql
  - engine
  - innodb
---

# 问题

InnoDB 和 MyISAM 的主要区别是什么？

# 考察点

- 存储引擎差异
- 事务支持
- 锁粒度

# 参考答案

先讲结论：InnoDB 支持事务、行级锁和崩溃恢复，是现代业务系统的主流选择；MyISAM 更偏早期场景，不支持事务，锁粒度也更粗。

在工程里，对电商、订单、账户这类需要一致性和并发控制的业务，基本都会优先用 InnoDB。

容易踩坑的是 如果面试里只说“InnoDB 更好”不解释为什么，就缺少工程说服力。。面试回答时，最好把概念、适用场景和典型问题一起讲清楚。

# 可追问

- 为什么现在大多数业务库默认选 InnoDB？
- MyISAM 在什么历史场景下曾经被使用？

# 相关知识

- InnoDB
- MyISAM
- 事务
