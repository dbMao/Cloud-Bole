---
id: PHP-T-021
role: php
type: technical
topic: composer_framework
difficulty: easy
source: ai_generated
tags:
  - php
  - technical
  - composer_framework
  - composer_json
  - dependency
---

# 问题

`composer.json` 在 PHP 项目里主要承担什么职责？

# 考察点

- 依赖声明
- 自动加载配置
- 项目元信息

# 参考答案

先讲结论：`composer.json` 是项目的依赖与构建描述文件，通常用来声明包依赖、自动加载规则、脚本命令和项目元信息。

在工程里，团队协作时，大家看到 `composer.json` 就能知道项目依赖了哪些库、命名空间怎么映射、安装和发布时有哪些脚本步骤。

容易踩坑的是 如果把环境配置、业务常量和杂项脚本都堆进去，后期维护会越来越混乱。。面试回答时，最好把概念、适用场景和典型问题一起讲清楚。

# 可追问

- `composer.json` 和 `composer.lock` 的职责有什么区别？
- 自动加载规则通常写在哪里？

# 相关知识

- Composer
- 自动加载
- 依赖管理
