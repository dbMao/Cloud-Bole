---
id: PHP-T-050
role: php
type: technical
topic: redis
difficulty: medium
source: ai_generated
tags:
  - php
  - technical
  - redis
  - expire
  - eviction
---

# 问题

Redis 的过期删除和内存淘汰策略分别在解决什么问题？

# 考察点

- 过期机制
- 内存控制
- 缓存稳定性

# 参考答案

先讲结论：过期删除解决的是 key 到期后何时清理的问题，内存淘汰解决的是内存达到上限后该留下谁、淘汰谁的问题。

在工程里，这两个机制都会影响缓存命中率和系统稳定性，所以配置时要结合业务访问特征、热数据分布和可接受的数据丢失范围。

容易踩坑的是 很多人只记住几个淘汰策略名字，却说不出为什么业务要选 LRU、LFU 或 noeviction。。面试回答时，最好把原理、适用场景和成本一起说出来。

# 可追问

- 过期 key 为什么不一定会立刻被删除？
- LFU 和 LRU 的适用差别是什么？

# 相关知识

- 过期删除
- 淘汰策略
- 内存上限
