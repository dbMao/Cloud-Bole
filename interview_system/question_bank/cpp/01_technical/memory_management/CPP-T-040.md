---
id: CPP-T-040
role: cpp
type: technical
topic: memory_management
difficulty: hard
source: ai_generated
tags:
  - cpp
  - technical
  - memory_management
  - 内存泄漏
  - use-after-free
  - 排查工具
---

# 问题

线上遇到内存泄漏和 use-after-free 时，你会如何定位？

# 考察点

- 内存泄漏
- use-after-free
- 排查工具

# 参考答案

先给结论：这类问题通常要借助工具和证据链一起定位：内存泄漏更看增长对象和持有路径，use-after-free 更看访问时机和生命周期失配。稳定做法是先用 Sanitizer、valgrind 或 core dump 复现，再结合代码路径收缩范围。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- AddressSanitizer 和 valgrind 的适用差异是什么？
- 为什么有些 use-after-free 只在线上高并发下出现？

# 相关知识

- ASan
- valgrind
- core dump
