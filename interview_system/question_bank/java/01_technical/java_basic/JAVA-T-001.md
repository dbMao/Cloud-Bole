---
id: JAVA-T-001
role: java
type: technical
topic: java_basic
difficulty: easy
source: ai_generated
tags:
  - java
  - technical
  - java_basic
  - 基本类型
  - 包装类型
  - 自动装箱
---

# 问题

Java 中基本数据类型和包装类型有什么区别？

# 考察点

- 基本类型
- 包装类型
- 自动装箱

# 参考答案

先给结论：基本类型直接保存数值，访问成本低；包装类型本质是对象，适合泛型、集合和可空语义。实战里要警惕频繁装箱的性能开销，以及拆箱 null 导致的 NPE。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 自动拆箱为什么可能触发 NPE？
- IntegerCache 有什么作用？

# 相关知识

- 自动装箱
- IntegerCache
- 泛型
