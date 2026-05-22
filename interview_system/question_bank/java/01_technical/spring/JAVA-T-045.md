---
id: JAVA-T-045
role: java
type: technical
topic: spring
difficulty: easy
source: ai_generated
tags:
  - java
  - technical
  - spring
  - IoC
  - AOP
  - 解耦
---

# 问题

Spring 中 IoC 和 AOP 分别解决什么问题？

# 考察点

- IoC
- AOP
- 解耦

# 参考答案

先给结论：IoC 解决对象创建和依赖管理问题，AOP 解决横切逻辑的统一织入问题。回答时要把它们和解耦、可测试性、统一治理联系起来，而不是只背缩写。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- IoC 容器里 Bean 是什么时候创建的？
- AOP 最适合处理哪些横切逻辑？

# 相关知识

- BeanFactory
- ApplicationContext
- 代理
