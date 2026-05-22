---
id: JAVA-T-028
role: java
type: technical
topic: jvm
difficulty: medium
source: ai_generated
tags:
  - java
  - technical
  - jvm
  - JVM 调优
  - jstat
  - jmap
---

# 问题

JVM 调优时常看的指标和工具有哪些？

# 考察点

- JVM 调优
- jstat
- jmap

# 参考答案

先给结论：JVM 调优不是盲目改参数，通常先看堆使用、Young/Old GC 次数与耗时、线程状态、对象分布和应用 RT。常用工具包括 jstat、jmap、jstack、MAT、Arthas，以及应用侧监控。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 为什么调优前要先明确目标是吞吐还是停顿？
- 线上抓 dump 文件要注意什么？

# 相关知识

- jstack
- MAT
- Arthas
