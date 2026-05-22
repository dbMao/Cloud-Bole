---
id: JAVA-T-046
role: java
type: technical
topic: spring
difficulty: easy
source: ai_generated
tags:
  - java
  - technical
  - spring
  - Bean 生命周期
  - 初始化
  - 销毁
---

# 问题

Spring Bean 的生命周期大致流程是什么？

# 考察点

- Bean 生命周期
- 初始化
- 销毁

# 参考答案

先给结论：一个 Bean 从实例化、属性注入、Aware 回调、初始化方法，到容器关闭时执行销毁逻辑，中间可能还会经过后置处理器增强。真正想拿高分，要能说出 BeanPostProcessor 在哪里插手。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- @PostConstruct 和 InitializingBean 的区别是什么？
- 原型作用域 Bean 会执行销毁回调吗？

# 相关知识

- BeanPostProcessor
- 初始化回调
- 销毁回调
