---
id: PHP-T-031
role: php
type: technical
topic: laravel_thinkphp
difficulty: medium
source: ai_generated
tags:
  - php
  - technical
  - laravel_thinkphp
  - route
  - middleware
---

# 问题

在 Laravel 项目里，路由、中间件、控制器各自的职责应该怎么划分？

# 考察点

- 分层职责
- 请求预处理
- 业务边界

# 参考答案

先讲结论：路由负责把 URL 映射到处理入口，中间件负责通用拦截与预处理，控制器负责组织请求参数和调用业务服务。

在工程里，这种分层能让鉴权、限流、日志、跨域、参数清洗等横切逻辑不必散落在每个控制器里。

容易踩坑的是 常见问题是控制器越来越胖，把校验、事务、第三方调用和规则判断都塞进去，导致后续难测也难复用。。面试回答时，最好把概念、适用场景和典型问题一起讲清楚。

# 可追问

- 什么逻辑适合放中间件，什么逻辑不适合？
- 胖控制器通常该怎么拆？

# 相关知识

- 中间件
- 控制器瘦身
- 服务层
