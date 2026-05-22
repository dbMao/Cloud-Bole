---
id: JAVA-T-009
role: java
type: technical
topic: java_basic
difficulty: medium
source: ai_generated
tags:
  - java
  - technical
  - java_basic
  - 反射
  - 运行期元数据
  - 框架能力
---

# 问题

反射机制的原理、优点和代价是什么？

# 考察点

- 反射
- 运行期元数据
- 框架能力

# 参考答案

先给结论：反射允许程序在运行期读取类元信息、创建对象并调用方法，是很多框架实现 IoC、RPC 和 ORM 的基础。代价是性能更高、可读性更弱、滥用后也更难做重构和安全控制。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 反射一定慢吗？
- MethodHandle 和反射相比有什么不同？

# 相关知识

- Class 对象
- MethodHandle
- 动态代理
