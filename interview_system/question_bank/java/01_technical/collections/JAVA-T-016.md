---
id: JAVA-T-016
role: java
type: technical
topic: collections
difficulty: medium
source: ai_generated
tags:
  - java
  - technical
  - collections
  - ArrayList
  - 扩容
  - 复制成本
---

# 问题

ArrayList 的扩容机制是怎样的？

# 考察点

- ArrayList
- 扩容
- 复制成本

# 参考答案

先给结论：ArrayList 底层是连续数组，容量不够时会创建更大的新数组并把旧数据复制过去。它的均摊追加性能不错，但在大对象或大数组场景里，扩容和搬迁成本要提前预估。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 为什么要用均摊复杂度看 append？
- 初始化容量时应该怎么估算？

# 相关知识

- 数组复制
- 均摊复杂度
- 内存分配
