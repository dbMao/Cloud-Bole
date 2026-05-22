---
id: PHP-T-036
role: php
type: technical
topic: laravel_thinkphp
difficulty: hard
source: ai_generated
tags:
  - php
  - technical
  - laravel_thinkphp
  - framework_perf
  - optimization
---

# 问题

高流量下，Laravel 或 ThinkPHP 项目通常会从哪些方向做性能优化？

# 考察点

- 应用层优化
- 框架层优化
- 全链路思维

# 参考答案

先讲结论：优化方向通常包括路由和配置缓存、OPcache、数据库索引、缓存层、队列化、减少 N+1、精简中间件、优化序列化以及 PHP-FPM 或 Worker 参数调优。

在工程里，真正有效的优化不是先猜框架慢，而是先找热点：是 SQL、模板渲染、网络调用、Redis 访问还是应用层重复计算。

容易踩坑的是 很多项目最后发现，所谓“框架性能问题”本质上还是业务代码和架构设计问题。。面试回答时，最好把概念、适用场景和典型问题一起讲清楚。

# 可追问

- 为什么性能优化前要先做 profiling 或埋点？
- 中间件过多会带来什么成本？

# 相关知识

- 性能分析
- 配置缓存
- N+1
- PHP-FPM
