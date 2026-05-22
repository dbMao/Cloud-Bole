---
id: PHP-T-059
role: php
type: technical
topic: network
difficulty: medium
source: ai_generated
tags:
  - php
  - technical
  - network
  - nginx
  - fastcgi
---

# 问题

Nginx 为什么经常和 PHP-FPM 配合使用？

# 考察点

- 反向代理与应用执行
- 静态动态分工
- FastCGI

# 参考答案

先讲结论：Nginx 很擅长处理高并发连接、静态资源和反向代理，PHP-FPM 负责管理 PHP worker 执行脚本，两者分工明确。

在工程里，这样既能发挥 Nginx 的网络处理能力，也能通过 PHP-FPM 管理 worker 数量、超时和进程生命周期。

容易踩坑的是 如果把所有问题都归因于“PHP 慢”，而忽略 Nginx 和 FPM 的分工边界，排障思路就会失真。。面试回答时，最好把原理、适用场景和成本一起说出来。

# 可追问

- 为什么 PHP 本身不直接像常驻 Web Server 那样处理所有连接？
- 502 在这套链路里通常意味着什么？

# 相关知识

- Nginx
- PHP-FPM
- FastCGI
