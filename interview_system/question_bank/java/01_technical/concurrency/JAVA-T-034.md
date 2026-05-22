---
id: JAVA-T-034
role: java
type: technical
topic: concurrency
difficulty: easy
source: ai_generated
tags:
  - java
  - technical
  - concurrency
  - 线程
  - 进程
  - 协程
---

# 问题

线程、进程、协程三者有什么区别？

# 考察点

- 线程
- 进程
- 协程

# 参考答案

先给结论：进程是资源分配单位，线程是 CPU 调度单位，协程更像用户态协作式任务。Java 后端面试里回答这题，重点是说明上下文切换成本、共享内存模型和适用场景。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- Java 里为什么说没有真正语言级协程直到 Loom？
- 线程多就一定并发高吗？

# 相关知识

- 上下文切换
- 调度
- Project Loom
