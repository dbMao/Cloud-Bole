---
id: JAVA-T-026
role: java
type: technical
topic: jvm
difficulty: medium
source: ai_generated
tags:
  - java
  - technical
  - jvm
  - Minor GC
  - Major GC
  - Full GC
---

# 问题

Minor GC、Major GC 和 Full GC 有什么区别？

# 考察点

- Minor GC
- Major GC
- Full GC

# 参考答案

先给结论：Minor GC 主要回收新生代，通常更频繁且停顿短；Major GC 常指老年代回收；Full GC 则往往包含整个堆和更多元数据区域的整理，成本最高。回答时要强调这些叫法在不同资料里并不完全统一。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 为什么频繁 Minor GC 不一定是坏事？
- 什么情况下容易触发 Full GC？

# 相关知识

- 分代回收
- 老年代
- 停顿时间
