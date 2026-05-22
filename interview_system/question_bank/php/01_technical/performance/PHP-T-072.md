---
id: PHP-T-072
role: php
type: technical
topic: performance
difficulty: hard
source: ai_generated
tags:
  - php
  - technical
  - performance
  - memory_leak
  - long_worker
---

# 问题

为什么长生命周期的 PHP worker 更容易暴露内存泄漏和状态污染问题？

# 考察点

- 长驻进程风险
- 对象残留
- 资源释放

# 参考答案

先讲结论：传统 FPM 请求结束后很多状态会被回收，而长生命周期 worker 会持续处理任务，任何未释放对象、静态状态和连接残留都会慢慢累积。

在工程里，这就是为什么消费者、Swoole、队列 worker 更需要关注对象生命周期、循环引用、缓存堆积和第三方 SDK 状态。

容易踩坑的是 很多问题不会在压测前几分钟就出现，而是跑几个小时后才暴露，这也是排查难点。。面试里如果能把风险、治理方式和业务影响连起来讲，会更有说服力。

# 可追问

- 为什么长驻 worker 更需要定期重启和监控内存曲线？
- 哪些代码写法最容易造成状态污染？

# 相关知识

- 长驻进程
- 内存泄漏
- 状态污染
