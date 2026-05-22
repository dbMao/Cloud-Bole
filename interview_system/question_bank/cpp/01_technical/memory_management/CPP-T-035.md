---
id: CPP-T-035
role: cpp
type: technical
topic: memory_management
difficulty: medium
source: ai_generated
tags:
  - cpp
  - technical
  - memory_management
  - Rule of Three
  - Rule of Five
  - Rule of Zero
---

# 问题

Rule of Three、Rule of Five 和 Rule of Zero 应该怎么理解？

# 考察点

- Rule of Three
- Rule of Five
- Rule of Zero

# 参考答案

先给结论：这些规则本质都在提醒你：一旦类自己接管资源，就要认真考虑拷贝、移动和析构的一致性；如果能把资源管理交给标准库类型，就尽量让编译器生成默认特殊成员函数。现代 C++ 更鼓励 Rule of Zero。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- 什么时候显式 default 或 delete 这些特殊成员函数更合适？
- 为什么 Rule of Zero 更利于维护？

# 相关知识

- 特殊成员函数
- 资源管理
- 现代 C++
