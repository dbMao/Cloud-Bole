---
id: JAVA-T-051
role: java
type: technical
topic: spring
difficulty: medium
source: ai_generated
tags:
  - java
  - technical
  - spring
  - Bean Scope
  - singleton
  - prototype
---

# 问题

Spring Bean 作用域有哪些？分别适合什么场景？

# 考察点

- Bean Scope
- singleton
- prototype

# 参考答案

先给结论：单例适合无状态服务和资源复用，prototype 适合每次都需要新对象的场景，Web 环境下还有 request、session 等作用域。回答时还要补充作用域和线程安全不是同一件事。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 单例 Bean 一定线程安全吗？
- prototype Bean 为什么不受容器完整生命周期管理？

# 相关知识

- 无状态服务
- Web 作用域
- 线程安全
