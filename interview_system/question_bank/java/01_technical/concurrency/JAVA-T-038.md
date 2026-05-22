---
id: JAVA-T-038
role: java
type: technical
topic: concurrency
difficulty: medium
source: ai_generated
tags:
  - java
  - technical
  - concurrency
  - 线程池
  - corePoolSize
  - 队列
---

# 问题

线程池的核心参数应该怎么配置？

# 考察点

- 线程池
- corePoolSize
- 队列

# 参考答案

先给结论：配置线程池时要结合任务类型、机器资源和 SLA。CPU 密集型更关注核数附近的并发，IO 密集型更关注等待时间与队列长度，同时还要明确拒绝策略和监控指标。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 为什么不建议直接用 Executors 创建线程池？
- 拒绝策略应该怎样和业务结合？

# 相关知识

- 阻塞队列
- 拒绝策略
- 任务类型
