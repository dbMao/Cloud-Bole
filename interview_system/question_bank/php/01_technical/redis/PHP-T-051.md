---
id: PHP-T-051
role: php
type: technical
topic: redis
difficulty: medium
source: ai_generated
tags:
  - php
  - technical
  - redis
  - distributed_lock
  - lua
---

# 问题

用 Redis 做分布式锁时，为什么不能只会 `setnx` 就结束？

# 考察点

- 分布式锁正确性
- 过期时间
- 误删问题

# 参考答案

先讲结论：分布式锁要同时考虑加锁原子性、过期时间、业务超时、释放时只删自己的锁以及异常恢复，单靠一个 `setnx` 不足以保证安全。

在工程里，工程上通常会用 `SET key value NX EX` 这类原子命令，并在释放时校验 value，避免把别人后来加上的锁删掉。

容易踩坑的是 如果业务本身对一致性要求极高，还要重新评估 Redis 锁是不是合适，而不是默认它万能。。面试回答时，最好把原理、适用场景和成本一起说出来。

# 可追问

- 为什么释放锁时要校验唯一 value？
- 哪些场景不适合只靠 Redis 锁保证一致性？

# 相关知识

- 分布式锁
- SET NX EX
- Lua 校验删除
