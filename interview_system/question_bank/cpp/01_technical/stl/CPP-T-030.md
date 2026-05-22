---
id: CPP-T-030
role: cpp
type: technical
topic: stl
difficulty: hard
source: ai_generated
tags:
  - cpp
  - technical
  - stl
  - allocator
  - 内存分配
  - 定制化
---

# 问题

allocator 在 STL 里扮演什么角色？什么时候你会真的关注它？

# 考察点

- allocator
- 内存分配
- 定制化

# 参考答案

先给结论：allocator 是容器和底层内存获取策略之间的接口层。大多数业务代码不需要自己实现 allocator，但在性能敏感、对象池化、共享内存或特殊内存区域场景下，它会直接影响系统行为。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- 为什么 polymorphic allocator 在某些场景更实用？
- 自定义 allocator 时最容易踩哪些坑？

# 相关知识

- 对象池
- pmr
- 内存资源
