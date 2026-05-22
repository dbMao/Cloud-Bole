---
id: JAVA-T-025
role: java
type: technical
topic: jvm
difficulty: medium
source: ai_generated
tags:
  - java
  - technical
  - jvm
  - GC Roots
  - 可达性分析
  - 对象回收
---

# 问题

什么是 GC Roots？可达性分析为什么重要？

# 考察点

- GC Roots
- 可达性分析
- 对象回收

# 参考答案

先给结论：GC Roots 是垃圾回收的起点集合，常见包括栈中的引用、静态字段、常量和本地方法引用。JVM 通过从根出发做可达性分析，判断对象是否还在业务可访问链路上。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 哪些对象即使不可达也可能暂时不被回收？
- 引用类型对可达性分析有什么影响？

# 相关知识

- 强软弱虚引用
- STW
- 根扫描
