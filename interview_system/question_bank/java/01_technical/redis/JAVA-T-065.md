---
id: JAVA-T-065
role: java
type: technical
topic: redis
difficulty: medium
source: ai_generated
tags:
  - java
  - technical
  - redis
  - RDB
  - AOF
  - 持久化
---

# 问题

Redis 持久化里 RDB 和 AOF 有什么区别？

# 考察点

- RDB
- AOF
- 持久化

# 参考答案

先给结论：RDB 适合做快照式恢复，文件紧凑、恢复快；AOF 记录写命令，数据更完整但文件更大、恢复可能更慢。真实系统往往不是二选一，而是结合恢复目标和数据安全要求来配。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- AOF 重写是为了解决什么问题？
- 混合持久化为什么出现？

# 相关知识

- BGSAVE
- AOF 重写
- 混合持久化
