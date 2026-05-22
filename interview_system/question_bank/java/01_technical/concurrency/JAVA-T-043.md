---
id: JAVA-T-043
role: java
type: technical
topic: concurrency
difficulty: hard
source: ai_generated
tags:
  - java
  - technical
  - concurrency
  - CompletableFuture
  - 异步编排
  - 线程池
---

# 问题

CompletableFuture 适合什么场景？常见坑有哪些？

# 考察点

- CompletableFuture
- 异步编排
- 线程池

# 参考答案

先给结论：CompletableFuture 适合表达依赖关系明确的异步编排，例如并行拉取多个下游结果后汇总。常见问题包括默认线程池不可控、异常链路丢失、阻塞 join 破坏异步收益，以及上下文透传困难。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- thenApply 和 thenCompose 的区别是什么？
- 为什么异步链路里必须显式处理异常？

# 相关知识

- ForkJoinPool
- 异常传播
- 异步编排
