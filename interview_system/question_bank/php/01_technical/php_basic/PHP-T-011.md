---
id: PHP-T-011
role: php
type: technical
topic: php_basic
difficulty: hard
source: ai_generated
tags:
  - php
  - technical
  - php_basic
  - request_lifecycle
  - php_fpm
---

# 问题

PHP 请求从 Nginx 到 PHP-FPM 再到脚本执行，大致经历了什么过程？

# 考察点

- Web 请求链路
- FastCGI 协作
- PHP-FPM 作用

# 参考答案

先讲结论：一个典型链路是：Nginx 接收 HTTP 请求，根据配置把 PHP 请求通过 FastCGI 转发给 PHP-FPM；PHP-FPM 选择空闲 worker 处理，请求初始化运行环境、加载入口脚本、执行框架逻辑，最后把结果回传给 Nginx。

在工程里，这个过程解释了为什么 PHP-FPM 进程数、请求超时、入口文件性能、OPcache 命中率都会直接影响接口表现。

容易踩坑的是 如果只会背“PHP 是解释执行”，却讲不清 Nginx、FastCGI、PHP-FPM 的分工，面试里通常会显得不够工程化。。面试回答时，最好把概念、典型场景和常见误区一起说明。

# 可追问

- 为什么 PHP-FPM worker 打满会出现 502 或超时？
- OPcache 在这条链路里起什么作用？

# 相关知识

- Nginx
- FastCGI
- PHP-FPM
- OPcache
