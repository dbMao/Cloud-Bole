---
id: JAVA-T-067
role: java
type: technical
topic: redis
difficulty: hard
source: ai_generated
tags:
  - java
  - technical
  - redis
  - 分布式锁
  - 误删
  - 续期
---

# 问题

Redis 分布式锁有哪些典型风险？你会怎么规避？

# 考察点

- 分布式锁
- 误删
- 续期

# 参考答案

先给结论：Redis 锁要重点防止加锁不原子、业务执行超时导致锁提前过期、误删别人的锁，以及主从切换带来的锁丢失。回答时最好说明唯一 value、Lua 释放和续期机制的配合。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- Redisson 看门狗解决了什么问题？
- 为什么很多场景不建议把 Redis 锁当成最终一致性的唯一手段？

# 相关知识

- Lua
- Redisson
- 主从切换
