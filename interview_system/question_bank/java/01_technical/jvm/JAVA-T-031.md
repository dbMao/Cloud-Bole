---
id: JAVA-T-031
role: java
type: technical
topic: jvm
difficulty: hard
source: ai_generated
tags:
  - java
  - technical
  - jvm
  - G1
  - Region
  - Remembered Set
---

# 问题

G1 的 Region、Remembered Set 和 Mixed GC 是怎么配合工作的？

# 考察点

- G1
- Region
- Remembered Set

# 参考答案

先给结论：G1 把堆切成很多 Region，再借助 Remembered Set 记录跨 Region 引用，避免每次回收都全堆扫描。Mixed GC 则是在年轻代回收时顺带回收一部分收益高的老年代 Region，以平衡吞吐和停顿。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- Remembered Set 为什么会占内存？
- G1 为什么适合大堆场景？

# 相关知识

- 跨代引用
- 写屏障
- Mixed GC
