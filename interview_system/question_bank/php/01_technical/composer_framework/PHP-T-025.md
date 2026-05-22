---
id: PHP-T-025
role: php
type: technical
topic: composer_framework
difficulty: medium
source: ai_generated
tags:
  - php
  - technical
  - composer_framework
  - install_update
  - deployment
---

# 问题

`composer install` 和 `composer update` 的区别是什么？

# 考察点

- 依赖安装流程
- 锁文件行为
- 日常开发规范

# 参考答案

先讲结论：`install` 更强调按照 lock 文件安装已有版本结果，`update` 会重新解析约束并生成新的依赖组合。

在工程里，在日常开发和部署里，通常优先使用 `install`，只有明确要升级依赖时才执行 `update`，并配合回归测试。

容易踩坑的是 如果线上部署时直接跑 `update`，等于把依赖变更混进发布流程，风险会明显上升。。面试回答时，最好把概念、适用场景和典型问题一起讲清楚。

# 可追问

- 为什么很多 CI/CD 只允许执行 `composer install`？
- 升级某一个包时应该怎么更稳地操作？

# 相关知识

- install
- update
- 依赖升级
