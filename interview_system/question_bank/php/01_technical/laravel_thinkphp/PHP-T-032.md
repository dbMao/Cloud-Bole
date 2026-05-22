---
id: PHP-T-032
role: php
type: technical
topic: laravel_thinkphp
difficulty: medium
source: ai_generated
tags:
  - php
  - technical
  - laravel_thinkphp
  - container
  - di
---

# 问题

Laravel 的服务容器为什么对项目可维护性很重要？

# 考察点

- 容器解析
- 依赖注入
- 解耦

# 参考答案

先讲结论：服务容器把对象创建和依赖解析集中起来管理，让业务类更多依赖抽象而不是手工 new 具体实现。

在工程里，这样做的好处是模块边界更清晰，替换实现、单元测试和统一配置都更方便。

容易踩坑的是 如果团队虽然用了 Laravel，但业务代码里仍然大量静态 Facade、全局状态和直接实例化，容器的价值就发挥不出来。。面试回答时，最好把概念、适用场景和典型问题一起讲清楚。

# 可追问

- 容器绑定单例和普通绑定有什么差别？
- 构造注入为什么比在方法里临时 new 更推荐？

# 相关知识

- Service Container
- 依赖注入
- 绑定生命周期
