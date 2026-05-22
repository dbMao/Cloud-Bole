---
id: JAVA-T-010
role: java
type: technical
topic: java_basic
difficulty: hard
source: ai_generated
tags:
  - java
  - technical
  - java_basic
  - 注解
  - 元注解
  - Retention
---

# 问题

Java 注解和元注解是如何工作的？

# 考察点

- 注解
- 元注解
- Retention

# 参考答案

先给结论：注解本质上是结构化元数据，是否能在运行期读取，取决于 Retention 等元注解。框架通常会结合反射、代理或注解处理器，把这些元信息转成真正的运行时行为。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- SOURCE、CLASS、RUNTIME 的区别是什么？
- @Inherited 对所有注解都生效吗？

# 相关知识

- APT
- Retention
- Target
