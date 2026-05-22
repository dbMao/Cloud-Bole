---
id: JAVA-T-004
role: java
type: technical
topic: java_basic
difficulty: easy
source: ai_generated
tags:
  - java
  - technical
  - java_basic
  - ==
  - equals
  - hashCode
---

# 问题

== 和 equals 在 Java 中分别比较什么？

# 考察点

- ==
- equals
- hashCode

# 参考答案

先给结论：== 比较基本类型的值，比较对象时看引用是否指向同一地址；equals 由类自己定义语义，通常用于比较内容是否相等。稳定写法还要同时关注 equals 与 hashCode 的契约。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 为什么重写 equals 往往要一起重写 hashCode？
- 字符串常量池会怎样影响 == 的结果？

# 相关知识

- 对象相等性
- hashCode
- 常量池
