---
id: PHP-T-029
role: php
type: technical
topic: laravel_thinkphp
difficulty: easy
source: ai_generated
tags:
  - php
  - technical
  - laravel_thinkphp
  - laravel
  - lifecycle
---

# 问题

Laravel 的一次典型请求生命周期大致会经过哪些关键环节？

# 考察点

- 入口文件
- 内核与中间件
- 控制器分发

# 参考答案

先讲结论：通常会从 `public/index.php` 进入，创建应用实例、注册服务提供者、经过 HTTP Kernel 和中间件，再路由分发到控制器或闭包处理，最后返回响应。

在工程里，理解这条链路有助于定位请求初始化、配置加载、鉴权、异常处理和响应包装分别发生在哪一层。

容易踩坑的是 如果只会用控制器写接口，却讲不清请求在框架里是怎么流转的，排障时很容易卡住。。面试回答时，最好把概念、适用场景和典型问题一起讲清楚。

# 可追问

- 服务提供者在这条链路里扮演什么角色？
- 全局中间件和路由中间件有什么区别？

# 相关知识

- 请求生命周期
- HTTP Kernel
- 中间件
