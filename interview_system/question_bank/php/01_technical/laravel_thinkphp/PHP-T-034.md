---
id: PHP-T-034
role: php
type: technical
topic: laravel_thinkphp
difficulty: medium
source: ai_generated
tags:
  - php
  - technical
  - laravel_thinkphp
  - thinkphp
  - facade
---

# 问题

ThinkPHP 里的中间件、Facade 和依赖注入各自适合做什么？

# 考察点

- ThinkPHP 常见能力
- 调用方式差异
- 解耦设计

# 参考答案

先讲结论：中间件适合处理请求前后的统一逻辑，Facade 提供简化调用入口，依赖注入更适合表达真实依赖关系和提升可测试性。

在工程里，在 ThinkPHP 项目里，Facade 写起来快，但业务复杂后更推荐通过依赖注入保持边界清晰。

容易踩坑的是 如果项目大量依赖静态门面而缺少显式依赖，后面排障和单元测试都会比较吃力。。面试回答时，最好把概念、适用场景和典型问题一起讲清楚。

# 可追问

- Facade 为什么写起来方便却可能影响测试？
- 中间件和控制器前置逻辑该怎么分？

# 相关知识

- ThinkPHP
- Facade
- 依赖注入
