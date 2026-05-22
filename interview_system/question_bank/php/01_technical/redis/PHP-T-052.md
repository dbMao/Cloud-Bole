---
id: PHP-T-052
role: php
type: technical
topic: redis
difficulty: medium
source: ai_generated
tags:
  - php
  - technical
  - redis
  - big_key
  - hot_key
---

# 问题

什么是 Redis 的 big key 和 hot key？为什么它们会带来问题？

# 考察点

- 热点与大对象问题
- 单线程特性
- 治理手段

# 参考答案

先讲结论：big key 指单个 key 数据量过大，hot key 指访问过于集中。前者会拖慢序列化、网络传输和删除操作，后者会把单个节点打成瓶颈。

在工程里，这在商品详情、配置中心、排行榜和秒杀场景里都很常见，所以需要提前做拆分、分片、过期治理和监控。

容易踩坑的是 很多线上抖动不是 Redis 整体不行，而是少数 key 把系统拖住了。。面试回答时，最好把原理、适用场景和成本一起说出来。

# 可追问

- 删除 big key 为什么有时会卡顿？
- hot key 常见的缓解手段有哪些？

# 相关知识

- big key
- hot key
- 热点治理
