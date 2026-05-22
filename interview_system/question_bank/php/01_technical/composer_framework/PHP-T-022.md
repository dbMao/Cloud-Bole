---
id: PHP-T-022
role: php
type: technical
topic: composer_framework
difficulty: easy
source: ai_generated
tags:
  - php
  - technical
  - composer_framework
  - psr4
  - autoload
---

# 问题

PSR-4 自动加载的基本原理是什么？

# 考察点

- 命名空间映射
- 自动加载机制
- 目录组织

# 参考答案

先讲结论：PSR-4 的核心是把命名空间前缀映射到目录，再根据类的全限定名推导出文件路径，实现按需加载。

在工程里，这让现代 PHP 项目不需要手工 `require` 每个类文件，目录结构、命名空间和类定义也更容易统一。

容易踩坑的是 常见问题是命名空间、目录层级和文件名不一致，结果自动加载找不到类。。面试回答时，最好把概念、适用场景和典型问题一起讲清楚。

# 可追问

- PSR-0 和 PSR-4 的差异大吗？
- 为什么自动加载能减少手工 include？

# 相关知识

- PSR-4
- autoload
- 命名空间
