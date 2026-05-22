---
id: JAVA-T-049
role: java
type: technical
topic: spring
difficulty: medium
source: ai_generated
tags:
  - java
  - technical
  - spring
  - 事务传播
  - REQUIRED
  - REQUIRES_NEW
---

# 问题

Spring 事务传播行为常见有哪些？

# 考察点

- 事务传播
- REQUIRED
- REQUIRES_NEW

# 参考答案

先给结论：事务传播描述的是当前方法被调用时，如何加入或创建事务。最常见的是 REQUIRED、REQUIRES_NEW、SUPPORTS，回答时不要只背定义，还要讲清楚嵌套调用时的业务影响。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- REQUIRES_NEW 为什么会让外层事务感知不到内层提交？
- NESTED 和 REQUIRES_NEW 有什么区别？

# 相关知识

- 事务边界
- 嵌套事务
- 回滚策略
