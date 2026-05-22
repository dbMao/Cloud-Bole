---
id: JAVA-T-003
role: java
type: technical
topic: java_basic
difficulty: easy
source: ai_generated
tags:
  - java
  - technical
  - java_basic
  - String
  - StringBuilder
  - StringBuffer
---

# 问题

String、StringBuilder 和 StringBuffer 的区别是什么？

# 考察点

- String
- StringBuilder
- StringBuffer

# 参考答案

先给结论：String 不可变，适合共享和常量池优化；StringBuilder 适合单线程频繁拼接；StringBuffer 带同步，更偏历史兼容。真正做性能题时，要说出不可变对象带来的线程安全与额外创建成本。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 为什么 String 不可变？
- 字符串拼接在编译期和运行期分别怎么优化？

# 相关知识

- 字符串常量池
- 不可变对象
- 编译器优化
