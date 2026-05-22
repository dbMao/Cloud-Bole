---
id: JAVA-T-047
role: java
type: technical
topic: spring
difficulty: easy
source: ai_generated
tags:
  - java
  - technical
  - spring
  - Spring Boot
  - 自动配置
  - starter
---

# 问题

Spring Boot 自动配置带来的价值是什么？

# 考察点

- Spring Boot
- 自动配置
- starter

# 参考答案

先给结论：自动配置让开发者在约定大于配置的前提下快速起服务，把大量通用样板配置隐藏在 starter 和条件装配后面。面试里最好顺手说明它并不是“零配置”，而是把默认值和扩展点设计好了。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 为什么引入 starter 就可能生效配置？
- 自动配置不符合预期时该怎么排查？

# 相关知识

- starter
- 条件注解
- 约定大于配置
