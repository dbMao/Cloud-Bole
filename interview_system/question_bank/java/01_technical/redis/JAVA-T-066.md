---
id: JAVA-T-066
role: java
type: technical
topic: redis
difficulty: medium
source: ai_generated
tags:
  - java
  - technical
  - redis
  - 过期策略
  - 淘汰策略
  - 内存管理
---

# 问题

Redis 的过期删除和淘汰策略会怎样影响缓存效果？

# 考察点

- 过期策略
- 淘汰策略
- 内存管理

# 参考答案

先给结论：Redis 的过期删除不是严格实时，而是惰性删除和定期扫描结合；当内存不足时，还会触发不同的淘汰策略。真正想讲清楚，要把“是否过期”和“是否被淘汰”这两层语义分开。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- volatile-lru 和 allkeys-lru 的差异是什么？
- 为什么缓存命中率不能只靠延长 TTL 提升？

# 相关知识

- 惰性删除
- 定期删除
- LRU/LFU
