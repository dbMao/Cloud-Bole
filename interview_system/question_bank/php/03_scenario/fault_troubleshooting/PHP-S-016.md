---
id: PHP-S-016
role: php
type: scenario
topic: fault_troubleshooting
difficulty: easy
source: ai_generated
tags:
  - php
  - scenario
  - fault_troubleshooting
---

# 问题

如果线上突然大量出现 502，而你发现 PHP-FPM worker 基本都被占满了，你会怎么处理？

# 考察点

- 故障止血
- FPM 排障
- 链路定位

# 参考答案

我会先止血，确认是不是某个接口、某个参数或下游依赖拖慢了请求，再通过限流、降级、临时扩容或摘掉异常流量保护整体服务。

随后查看 PHP-FPM 慢日志、活跃 worker、Nginx upstream 状态、数据库和 Redis 指标，判断 worker 被占满是慢请求堆积还是配置不合理。

问题缓解后要继续追根因，因为 502 只是表象，不是最终结论。

# 可追问

- 为什么 FPM 打满时 Nginx 往往先报 502？
- 慢日志在这类问题里有什么价值？

# 处理框架

1. 先做限流、降级或扩容止血。
2. 查看 FPM、Nginx 和下游资源指标。
3. 定位最耗时接口和最慢链路。
4. 恢复后继续做根因分析和参数优化。
5. 补告警与容量阈值，避免再次被打满。

# 相关知识

- PHP-FPM
- 502
- 慢日志
