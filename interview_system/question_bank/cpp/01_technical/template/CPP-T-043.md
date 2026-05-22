---
id: CPP-T-043
role: cpp
type: technical
topic: template
difficulty: medium
source: ai_generated
tags:
  - cpp
  - technical
  - template
  - typename
  - class
  - 依赖名
---

# 问题

typename 和 class 在模板参数里有什么区别？

# 考察点

- typename
- class
- 依赖名

# 参考答案

先给结论：在模板参数声明位置上，typename 和 class 基本等价；但在模板内部，typename 还有一个重要职责，就是告诉编译器某个依赖名代表类型。很多模板编译错误都和这里的歧义有关。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- 为什么在依赖上下文里必须显式写 typename？
- 什么时候 template 关键字也需要一起出现？

# 相关知识

- 依赖名
- 两阶段查找
- 模板语法
