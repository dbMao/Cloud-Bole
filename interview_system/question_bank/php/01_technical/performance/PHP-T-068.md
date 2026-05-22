---
id: PHP-T-068
role: php
type: technical
topic: performance
difficulty: medium
source: ai_generated
tags:
  - php
  - technical
  - performance
  - php_fpm
  - tuning
---

# 问题

PHP-FPM 的 worker 数量和进程模型为什么会影响接口性能？

# 考察点

- 进程池模型
- 并发承载
- 资源配置

# 参考答案

先讲结论：PHP-FPM 通过 worker 进程处理请求，worker 太少会导致排队，太多又会挤占 CPU 和内存，所以参数配置会直接影响吞吐和延迟。

在工程里，调优时不能只看 QPS，还要结合单请求内存、CPU 使用率、队列等待、慢日志和上下游依赖情况。

容易踩坑的是 很多线上抖动并不是代码突然变差，而是 FPM 参数和真实流量模型不匹配。。面试里如果能把风险、治理方式和业务影响连起来讲，会更有说服力。

# 可追问

- `pm.max_children` 为什么不能盲目调大？
- 慢日志在 FPM 调优里有什么帮助？

# 相关知识

- PHP-FPM
- 进程池
- 慢日志
