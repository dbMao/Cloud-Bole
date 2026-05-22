---
id: JAVA-T-007
role: java
type: technical
topic: java_basic
difficulty: medium
source: ai_generated
tags:
  - java
  - technical
  - java_basic
  - 异常体系
  - checked
  - unchecked
---

# 问题

checked exception 和 unchecked exception 应该如何使用？

# 考察点

- 异常体系
- checked
- unchecked

# 参考答案

先给结论：checked exception 强迫调用方感知并处理，适合可恢复的外部依赖错误；unchecked exception 更适合编程错误或不希望层层透传的系统异常。设计异常体系时先想清楚边界和恢复策略。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 事务默认对哪类异常回滚？
- 包装异常时要保留哪些关键信息？

# 相关知识

- 异常传播
- 事务回滚
- 异常封装
