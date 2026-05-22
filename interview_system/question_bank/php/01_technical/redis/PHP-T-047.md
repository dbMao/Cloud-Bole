---
id: PHP-T-047
role: php
type: technical
topic: redis
difficulty: easy
source: ai_generated
tags:
  - php
  - technical
  - redis
  - data_structure
  - redis_basic
---

# 问题

Redis 的 String、Hash、List、Set、ZSet 分别适合什么场景？

# 考察点

- 基础数据结构
- 业务建模
- 结构选择

# 参考答案

先讲结论：这些结构的区别不只是 API 不同，而是它们适合的数据访问模式不同。String 适合简单 KV，Hash 适合对象字段，List 适合顺序队列，Set 适合去重集合，ZSet 适合带权重排序。

在工程里，实际业务里选结构时要看是否需要范围排序、去重、随机访问、计数或对象拆分。

容易踩坑的是 如果只会背定义，不会把结构和业务场景对应起来，回答就不够落地。。面试回答时，最好把原理、适用场景和成本一起说出来。

# 可追问

- 排行榜为什么常用 ZSet？
- 对象缓存为什么常有人用 Hash？

# 相关知识

- Redis 数据结构
- 排行榜
- 对象缓存
