---
id: PHP-T-043
role: php
type: technical
topic: mysql
difficulty: medium
source: ai_generated
tags:
  - php
  - technical
  - mysql
  - mvcc
  - snapshot
---

# 问题

MySQL 里的 MVCC 是做什么的？

# 考察点

- 多版本并发控制
- 快照读
- 读写并发

# 参考答案

先讲结论：MVCC 让数据库在很多场景下能做到读写不互相严重阻塞，通过维护数据的多版本，让事务读取到适合自己的快照。

在工程里，它和 undo log、事务版本号、可见性规则一起工作，所以快照读和当前读的行为并不一样。

容易踩坑的是 如果只会说“MVCC 提高并发”，却讲不清它依赖什么实现基础，回答会比较浅。。面试回答时，最好把原理、适用场景和成本一起说出来。

# 可追问

- 快照读和当前读有什么区别？
- MVCC 为什么不能完全替代锁？

# 相关知识

- MVCC
- undo log
- 快照读
