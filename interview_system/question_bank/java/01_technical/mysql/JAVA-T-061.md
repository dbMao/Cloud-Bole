---
id: JAVA-T-061
role: java
type: technical
topic: mysql
difficulty: hard
source: ai_generated
tags:
  - java
  - technical
  - mysql
  - 行锁
  - 间隙锁
  - Next-Key Lock
---

# 问题

InnoDB 的行锁、间隙锁和 Next-Key Lock 是怎么回事？

# 考察点

- 行锁
- 间隙锁
- Next-Key Lock

# 参考答案

先给结论：InnoDB 为了在可重复读下抑制幻读，不只锁住已有记录，还可能锁住记录之间的区间。回答这题不能只背名字，要说明它们和索引条件、范围查询、锁冲突之间的关系。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 为什么非索引条件更新更容易放大锁范围？
- Next-Key Lock 在唯一索引等值查询下会发生什么变化？

# 相关知识

- 锁范围
- 可重复读
- 范围更新
