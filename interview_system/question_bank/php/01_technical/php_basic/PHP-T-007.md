---
id: PHP-T-007
role: php
type: technical
topic: php_basic
difficulty: medium
source: ai_generated
tags:
  - php
  - technical
  - php_basic
  - namespace
  - autoload
---

# 问题

命名空间在 PHP 项目里解决了什么问题？

# 考察点

- 名称冲突
- 代码组织
- 自动加载

# 参考答案

先讲结论：命名空间解决的核心问题是全局名称冲突，尤其在大型项目或引入第三方包后，类名、函数名和常量名容易撞车。

在工程里，配合 Composer 的 PSR-4 自动加载后，命名空间还能让代码目录结构、类定位和模块边界更清晰。

容易踩坑的是 如果项目里命名空间设计混乱，后面即使能运行，团队协作和代码检索效率也会变差。。面试回答时，最好把概念、典型场景和常见误区一起说明。

# 可追问

- 命名空间和目录结构一定是一一对应的吗？
- use 导入和全限定名各自适合什么场景？

# 相关知识

- PSR-4
- autoload
- use 导入
