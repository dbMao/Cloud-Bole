---
id: PHP-T-057
role: php
type: technical
topic: network
difficulty: medium
source: ai_generated
tags:
  - php
  - technical
  - network
  - tcp
  - handshake
---

# 问题

TCP 为什么要三次握手、四次挥手？

# 考察点

- 连接建立与关闭
- 可靠传输基础
- 状态同步

# 参考答案

先讲结论：三次握手的关键目的是让双方都确认收发能力和初始序列号；四次挥手则因为 TCP 连接是全双工的，两个方向的关闭通常要分别完成。

在工程里，理解这一点有助于分析连接建立失败、半关闭、TIME_WAIT 和连接异常释放等网络问题。

容易踩坑的是 如果只把它当成背诵题，后面一旦问到 TIME_WAIT、半连接队列就容易接不上。。面试回答时，最好把原理、适用场景和成本一起说出来。

# 可追问

- 为什么不能只两次握手？
- TIME_WAIT 为什么通常出现在主动关闭方？

# 相关知识

- TCP 三次握手
- 四次挥手
- TIME_WAIT
