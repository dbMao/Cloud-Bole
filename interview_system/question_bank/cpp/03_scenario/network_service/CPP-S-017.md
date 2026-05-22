---
id: CPP-S-017
role: cpp
type: scenario
topic: network_service
difficulty: medium
source: ai_generated
tags:
  - cpp
  - scenario
  - network_service
  - epoll
  - busy_loop
---

# 问题

如果一个基于 epoll 的 C++ 服务在几乎没有流量时 CPU 却很高，你会怎么分析 epoll busy loop 问题？

# 考察点

- epoll 空转排查
- 事件未消费干净的典型错误
- ET/LT 模式差异
- 定时器和 eventfd 检查

# 参考答案

流量不高但 CPU 高，我会先怀疑事件循环在空转。常见原因包括：边沿触发模式下没有把 socket 读到 EAGAIN、eventfd 或 timerfd 触发后没读干净、某个 fd 一直可写但代码每次都被唤醒。

我会先看 epoll_wait 返回频率和事件类型，再针对高频 fd 做抓取，看它是不是重复被唤醒。C++ 网络程序里这类 bug 很隐蔽，因为逻辑上没报错，但循环每次都在干无效工作。

修复时要回到事件语义本身，确保每类 fd 都被正确消费、正确关闭、正确注销。必要时加事件循环采样日志或指标，确认 CPU 高真的是空转而不是业务回调繁忙。

# 可追问

- ET 和 LT 模式各自容易踩什么坑？
- 为什么可写事件更容易造成空转？
- 如何快速定位是哪个 fd 在反复唤醒？

# 处理框架

1. 确认 CPU 高是否来自事件循环而不是业务回调。
2. 观察 epoll_wait 返回频率、事件类型和高频 fd。
3. 检查 socket、timerfd、eventfd 是否被完整消费。
4. 修复注销和错误处理逻辑，避免事件反复触发。
5. 补监控和日志，确保后续能快速识别空转。

# 相关知识

- epoll
- ET/LT
- eventfd
- timerfd
