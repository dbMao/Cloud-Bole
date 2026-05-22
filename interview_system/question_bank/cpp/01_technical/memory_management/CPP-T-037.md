---
id: CPP-T-037
role: cpp
type: technical
topic: memory_management
difficulty: medium
source: ai_generated
tags:
  - cpp
  - technical
  - memory_management
  - 对齐
  - padding
  - 内存布局
---

# 问题

对象对齐、padding 和 sizeof 为什么会影响内存布局？

# 考察点

- 对齐
- padding
- 内存布局

# 参考答案

先给结论：编译器会按对齐要求插入填充字节，以提升访问效率并满足平台约束。所以成员声明顺序、目标平台和类型宽度都会影响 sizeof 结果。性能敏感结构体里，这往往直接关系到缓存命中和传输开销。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- 为什么调整成员顺序可能显著改变 sizeof？
- packed 结构为什么要谨慎使用？

# 相关知识

- 缓存行
- 结构体布局
- 对齐规则
