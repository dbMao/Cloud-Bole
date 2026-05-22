---
id: PHP-T-002
role: php
type: technical
topic: php_basic
difficulty: easy
source: ai_generated
tags:
  - php
  - technical
  - php_basic
  - include
  - require
---

# 问题

`include`、`require`、`include_once`、`require_once` 的区别是什么？

# 考察点

- 加载失败行为
- 重复加载控制
- 工程化组织方式

# 参考答案

先讲结论：`include` 失败通常是 warning，`require` 失败会导致致命错误；`*_once` 会避免同一文件被重复加载。

在工程里，在配置文件、核心引导文件、类定义文件这类必须成功加载的地方，更常用 `require` 或自动加载；可选模板片段才适合 `include`。

容易踩坑的是 滥用 `*_once` 掩盖项目结构问题，或者靠手工 include 管理依赖，会让维护成本越来越高。面试回答时，最好把概念、典型场景和常见误区一起说明。

# 可追问

- 现代 PHP 项目为什么更偏向 Composer 自动加载？
- 重复加载一个类文件会出现什么问题？

# 相关知识

- 自动加载
- 致命错误
- 入口文件
