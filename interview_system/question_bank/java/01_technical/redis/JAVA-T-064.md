---
id: JAVA-T-064
role: java
type: technical
topic: redis
difficulty: medium
source: ai_generated
tags:
  - java
  - technical
  - redis
  - Redis 数据结构
  - String
  - ZSet
---

# 问题

Redis 常见数据结构分别适合什么场景？

# 考察点

- Redis 数据结构
- String
- ZSet

# 参考答案

先给结论：String 适合缓存对象和计数，Hash 适合存对象字段，List 适合简单队列，Set 适合去重关系，ZSet 适合排行榜。高质量答案会顺手说出底层编码和内存取舍。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 为什么排行榜场景常选 ZSet？
- Hash 一定比把整个对象转 JSON 更省吗？

# 相关知识

- 编码优化
- 排行榜
- 对象缓存
