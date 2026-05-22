---
id: JAVA-T-060
role: java
type: technical
topic: mysql
difficulty: medium
source: ai_generated
tags:
  - java
  - technical
  - mysql
  - ACID
  - 隔离级别
  - 一致性
---

# 问题

MySQL 事务的四大特性和隔离级别应该怎么理解？

# 考察点

- ACID
- 隔离级别
- 一致性

# 参考答案

先给结论：ACID 是事务最基础的语义约束，而隔离级别是在并发访问中平衡一致性和性能的策略选择。回答时要把脏读、不可重复读、幻读和 MySQL 默认级别联系起来说明。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- MySQL 默认为什么选择可重复读？
- 一致性到底更多由数据库还是业务保证？

# 相关知识

- 脏读
- 幻读
- MVCC
