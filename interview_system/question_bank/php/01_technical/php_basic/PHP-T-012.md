---
id: PHP-T-012
role: php
type: technical
topic: php_basic
difficulty: hard
source: ai_generated
tags:
  - php
  - technical
  - php_basic
  - long_running
  - worker
---

# 问题

长生命周期 PHP 进程和传统 PHP-FPM 请求模型在开发习惯上有什么不同？

# 考察点

- 无状态请求模型
- 长驻内存思维
- 资源释放

# 参考答案

先讲结论：传统 PHP-FPM 模型下，请求结束后大部分状态会被回收，开发者常常默认“这次请求结束就干净了”；长生命周期进程如 Swoole、Workerman、常驻消费者则不是这样。

在工程里，一旦进程常驻，静态变量、单例、连接对象、缓存数据和第三方 SDK 状态都可能跨请求残留，所以初始化、清理和并发安全要重新审视。

容易踩坑的是 很多从 FPM 迁移到长驻模型的问题，不在于框架 API 不会用，而在于思维还停留在“请求结束自动重置”。。面试回答时，最好把概念、典型场景和常见误区一起说明。

# 可追问

- 为什么单例在长驻进程里风险更大？
- 长驻模型下最容易出现哪类内存问题？

# 相关知识

- Swoole
- 进程常驻
- 状态污染
