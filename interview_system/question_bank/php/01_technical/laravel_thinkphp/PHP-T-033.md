---
id: PHP-T-033
role: php
type: technical
topic: laravel_thinkphp
difficulty: medium
source: ai_generated
tags:
  - php
  - technical
  - laravel_thinkphp
  - config
  - env
---

# 问题

Laravel 中配置、`.env`、配置缓存分别是什么关系？

# 考察点

- 配置来源
- 启动时加载
- 配置缓存

# 参考答案

先讲结论：`.env` 主要提供环境变量来源，配置文件负责把这些变量组织成业务可用配置，配置缓存则把最终结果预编译成更快的读取形式。

在工程里，线上环境通常会开启配置缓存，以减少每次请求都重新解析配置的成本。

容易踩坑的是 要注意不要在业务代码里到处直接读 `.env`，否则开启配置缓存后很容易出现行为不一致。。面试回答时，最好把概念、适用场景和典型问题一起讲清楚。

# 可追问

- 为什么框架通常建议通过 `config()` 读取配置？
- 配置缓存失效时常见表现是什么？

# 相关知识

- .env
- config cache
- 配置读取
