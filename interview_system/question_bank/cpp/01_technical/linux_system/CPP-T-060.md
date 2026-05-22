---
id: CPP-T-060
role: cpp
type: technical
topic: linux_system
difficulty: medium
source: ai_generated
tags:
  - cpp
  - technical
  - linux_system
  - mmap
  - 内存映射
  - 零拷贝
---

# 问题

mmap 适合解决哪些问题？

# 考察点

- mmap
- 内存映射
- 零拷贝

# 参考答案

先给结论：mmap 常用于文件映射、进程间共享内存和某些零拷贝优化场景。它能减少显式 read/write 带来的用户态缓冲搬运，但也会引入页错误、映射一致性和访问异常等新的问题。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- mmap 为什么不等于完全没有拷贝成本？
- 文件映射写回时要注意什么？

# 相关知识

- 页错误
- 共享内存
- 零拷贝
