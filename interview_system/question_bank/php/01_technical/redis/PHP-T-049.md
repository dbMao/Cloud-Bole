---
id: PHP-T-049
role: php
type: technical
topic: redis
difficulty: medium
source: ai_generated
tags:
  - php
  - technical
  - redis
  - persistence
  - rdb_aof
---

# 问题

Redis 的 RDB 和 AOF 持久化机制分别适合什么场景？

# 考察点

- 持久化方式
- 恢复速度与数据安全
- 运维权衡

# 参考答案

先讲结论：RDB 更像定期快照，恢复速度通常更快；AOF 记录写命令，数据完整性通常更好。很多生产环境会结合两者取平衡。

在工程里，如果业务更看重启动恢复速度、备份迁移，RDB 很有价值；如果更看重故障时的数据损失窗口，AOF 更重要。

容易踩坑的是 回答这题时最好顺带提到重写、刷盘策略和性能影响，而不是只说一个快、一个安全。。面试回答时，最好把原理、适用场景和成本一起说出来。

# 可追问

- AOF 重写是为了解决什么问题？
- 为什么混合持久化在一些场景里更常见？

# 相关知识

- RDB
- AOF
- 持久化
