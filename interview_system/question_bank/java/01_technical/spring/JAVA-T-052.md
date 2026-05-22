---
id: JAVA-T-052
role: java
type: technical
topic: spring
difficulty: hard
source: ai_generated
tags:
  - java
  - technical
  - spring
  - 循环依赖
  - 三级缓存
  - singleton
---

# 问题

Spring 为什么会出现循环依赖？它是如何处理 singleton 循环依赖的？

# 考察点

- 循环依赖
- 三级缓存
- singleton

# 参考答案

先给结论：循环依赖本质是对象初始化过程里的相互引用问题。Spring 对部分单例场景可以借助三级缓存和提前暴露代理对象解决，但构造器循环依赖、原型 Bean 循环依赖通常没法自动处理。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 三级缓存为什么不是两级？
- 为什么构造器注入的循环依赖更难解？

# 相关知识

- 三级缓存
- 代理对象
- 构造器注入
