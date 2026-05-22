---
id: PHP-T-074
role: php
type: technical
topic: performance
difficulty: hard
source: ai_generated
tags:
  - php
  - technical
  - performance
  - profiling
  - methodology
---

# 问题

如果一个 PHP 接口变慢了，你会按什么思路做性能优化，而不是直接拍脑袋改代码？

# 考察点

- 性能分析方法论
- 指标分层
- 验证闭环

# 参考答案

先讲结论：我会先确认问题边界：是所有接口都慢、某个接口慢，还是某个时间段慢；再看监控和链路数据，区分瓶颈主要在 Nginx、PHP-FPM、应用代码、Redis、MySQL 还是下游服务。

在工程里，只有先定位热点，后面的优化动作才有意义。否则很容易在错误方向上花大量时间。

容易踩坑的是 优化完成后还要通过压测和线上指标验证收益，避免出现“局部看起来更快，整体反而更不稳”的情况。。面试里如果能把风险、治理方式和业务影响连起来讲，会更有说服力。

# 可追问

- 为什么性能优化要先看指标而不是先猜框架？
- 压测和线上验证各自解决什么问题？

# 相关知识

- Profiling
- 链路分析
- 压测验证
