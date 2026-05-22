---
id: PHP-T-028
role: php
type: technical
topic: composer_framework
difficulty: hard
source: ai_generated
tags:
  - php
  - technical
  - composer_framework
  - package_design
  - reusable
---

# 问题

如果让你设计一个可复用的 Composer 包，你会优先考虑哪些事情？

# 考察点

- 包边界设计
- 版本兼容性
- 发布规范

# 参考答案

先讲结论：一个可复用 Composer 包首先要边界清晰，只暴露稳定且必要的公共接口，不把应用内部耦合、环境假设和业务细节带进去。

在工程里，其次要考虑版本策略、依赖最小化、文档、测试和升级兼容性，因为包一旦给别人用，后续每次改动都在扩大影响面。

容易踩坑的是 很多“抽出来的公共包”后来难用，不是功能不够，而是职责没收干净、API 不稳定。。面试回答时，最好把概念、适用场景和典型问题一起讲清楚。

# 可追问

- 为什么公共包要尽量减少外部依赖？
- 包的破坏性变更应该怎么管理？

# 相关知识

- 公共包设计
- SemVer
- 向后兼容
