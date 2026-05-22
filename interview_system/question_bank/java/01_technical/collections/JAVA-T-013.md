---
id: JAVA-T-013
role: java
type: technical
topic: collections
difficulty: easy
source: ai_generated
tags:
  - java
  - technical
  - collections
  - List
  - Set
  - Map
---

# 问题

List、Set、Map 三种集合接口的核心差异是什么？

# 考察点

- List
- Set
- Map

# 参考答案

先给结论：List 强调有序可重复，Set 强调去重，Map 强调键值映射。回答这类题不要只停在定义层面，要补充典型实现、时间复杂度和适用场景。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 为什么 Map 不属于 Collection 体系？
- LinkedHashSet 解决了什么问题？

# 相关知识

- Collection
- 迭代器
- 常见实现
