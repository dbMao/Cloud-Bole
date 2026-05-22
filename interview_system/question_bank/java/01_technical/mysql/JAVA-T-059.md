---
id: JAVA-T-059
role: java
type: technical
topic: mysql
difficulty: medium
source: ai_generated
tags:
  - java
  - technical
  - mysql
  - 索引失效
  - 函数操作
  - 隐式转换
---

# 问题

MySQL 索引失效的常见场景有哪些？

# 考察点

- 索引失效
- 函数操作
- 隐式转换

# 参考答案

先给结论：常见索引失效场景包括对索引列做函数或计算、发生隐式类型转换、模糊查询左前缀为通配符，以及使用不利于联合索引的条件组合。面试里最好顺手说下 explain 怎么验证。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 为什么 varchar 和 int 比较可能导致索引失效？
- or 条件一定会让索引失效吗？

# 相关知识

- explain
- 隐式转换
- like 查询
