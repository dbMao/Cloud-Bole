---
id: JAVA-T-011
role: java
type: technical
topic: java_basic
difficulty: hard
source: ai_generated
tags:
  - java
  - technical
  - java_basic
  - SPI
  - ServiceLoader
  - 扩展点
---

# 问题

Java SPI 机制是什么？它和普通工厂模式有什么区别？

# 考察点

- SPI
- ServiceLoader
- 扩展点

# 参考答案

先给结论：SPI 的核心是接口由调用方定义，实现由提供方声明，运行时通过 ServiceLoader 按约定发现实现。它适合做扩展点解耦，比硬编码工厂更利于插件式演进，但也更依赖约定和类加载环境。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- JDBC 为什么适合拿来解释 SPI？
- SPI 会遇到哪些类加载问题？

# 相关知识

- ServiceLoader
- 类加载器
- 插件化
