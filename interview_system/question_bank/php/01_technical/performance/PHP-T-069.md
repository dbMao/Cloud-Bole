---
id: PHP-T-069
role: php
type: technical
topic: performance
difficulty: medium
source: ai_generated
tags:
  - php
  - technical
  - performance
  - n_plus_one
  - orm_perf
---

# 问题

什么是 N+1 查询问题？在 PHP 框架项目里通常怎么识别和优化？

# 考察点

- ORM 性能问题
- 关联查询
- 批量加载

# 参考答案

先讲结论：N+1 指的是先查一次主数据，再针对每条结果分别查一次关联数据，导致 SQL 数量随结果集线性增长。

在工程里，这在 ORM 场景很常见，比如列表页渲染订单时再逐个取用户、商品或状态信息。优化通常会用预加载、批量查询、缓存或重写查询结构。

容易踩坑的是 如果接口功能看起来很简单却数据库压力很大，N+1 往往是首批怀疑对象之一。。面试里如果能把风险、治理方式和业务影响连起来讲，会更有说服力。

# 可追问

- 预加载为什么能解决很多 N+1？
- 什么时候预加载又可能查得太多？

# 相关知识

- N+1
- 预加载
- ORM 优化
