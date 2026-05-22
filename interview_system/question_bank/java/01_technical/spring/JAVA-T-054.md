---
id: JAVA-T-054
role: java
type: technical
topic: spring
difficulty: hard
source: ai_generated
tags:
  - java
  - technical
  - spring
  - JDK 动态代理
  - CGLIB
  - AOP
---

# 问题

Spring AOP 里 JDK 动态代理和 CGLIB 应该怎么选？

# 考察点

- JDK 动态代理
- CGLIB
- AOP

# 参考答案

先给结论：JDK 动态代理基于接口，CGLIB 通过生成子类代理具体类。选择上不仅看是否有接口，还要看 final 方法限制、代理层级、兼容性和调试成本。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 为什么 final 方法通常无法被 CGLIB 正常增强？
- Spring Boot 默认什么时候会切到 CGLIB？

# 相关知识

- 动态代理
- 字节码生成
- final 限制
