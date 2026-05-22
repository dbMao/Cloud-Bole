---
id: JAVA-T-015
role: java
type: technical
topic: collections
difficulty: easy
source: ai_generated
tags:
  - java
  - technical
  - collections
  - HashSet
  - 去重
  - hashCode
---

# 问题

HashSet 为什么能够去重？

# 考察点

- HashSet
- 去重
- hashCode

# 参考答案

先给结论：HashSet 底层通常借助 HashMap，把元素当作 key 存储。是否重复，先看 hashCode 再看 equals，所以自定义对象想正确去重，必须同时保证这两个方法的契约。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 如果只重写 equals 不重写 hashCode 会怎样？
- HashSet 能保证遍历顺序吗？

# 相关知识

- HashMap
- 对象相等性
- LinkedHashSet
