---
id: CPP-T-007
role: cpp
type: technical
topic: cpp_basic
difficulty: medium
source: ai_generated
tags:
  - cpp
  - technical
  - cpp_basic
  - static
  - 存储期
  - 类级别成员
---

# 问题

static 在局部变量、全局变量、成员变量和成员函数上分别起什么作用？

# 考察点

- static
- 存储期
- 类级别成员

# 参考答案

先给结论：static 的含义要放到上下文里看：局部 static 表示静态存储期，全局 static 影响链接可见性，静态成员变量属于类而不是对象，静态成员函数没有 this 指针。回答时不要把它们混成同一种语义。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- 局部 static 的初始化为什么在现代 C++ 里常被用来做单例？
- 文件内 static 变量和匿名命名空间有什么关系？

# 相关知识

- 静态存储期
- 内部链接
- 类成员
