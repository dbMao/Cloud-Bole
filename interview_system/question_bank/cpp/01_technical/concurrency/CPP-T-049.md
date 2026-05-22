---
id: CPP-T-049
role: cpp
type: technical
topic: concurrency
difficulty: easy
source: ai_generated
tags:
  - cpp
  - technical
  - concurrency
  - std::thread
  - join
  - detach
---

# 问题

std::thread 的 join 和 detach 有什么区别？

# 考察点

- std::thread
- join
- detach

# 参考答案

先给结论：join 表示等待线程结束并回收线程对象关联状态，detach 表示让线程自行运行并与当前线程对象分离。实际工程里，detach 只有在你非常清楚线程生命周期和资源边界时才应谨慎使用。

面试里比较稳的回答方式，是先讲清概念边界，再补充底层机制、常见场景和易错点。这样既能体现你理解这项 C++ 语言或系统能力本身，也能说明你知道它在真实工程里为什么重要。

# 可追问

- 为什么大量 detach 线程通常是危险信号？
- 线程对象析构时如果既没 join 也没 detach 会怎样？

# 相关知识

- 线程生命周期
- 资源回收
- joinable
