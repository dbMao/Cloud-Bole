---
id: JAVA-T-027
role: java
type: technical
topic: jvm
difficulty: medium
source: ai_generated
tags:
  - java
  - technical
  - jvm
  - CMS
  - G1
  - 停顿控制
---

# 问题

CMS 和 G1 的核心区别是什么？

# 考察点

- CMS
- G1
- 停顿控制

# 参考答案

先给结论：CMS 更偏向老年代并发回收，追求低停顿，但会有碎片问题；G1 把堆拆成多个 Region，目标是更可预测地控制停顿时间。真正比较时要从堆大小、碎片、调优复杂度和停顿目标一起说。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 为什么 CMS 会产生内存碎片？
- G1 的 Mixed GC 是什么？

# 相关知识

- Region
- 并发标记
- 停顿目标
