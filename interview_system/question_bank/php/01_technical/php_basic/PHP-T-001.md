---
id: PHP-T-001
role: php
type: technical
topic: php_basic
difficulty: easy
source: ai_generated
tags:
  - php
  - technical
  - php_basic
  - comparison
  - type_juggling
---

# 问题

PHP 中 `==` 和 `===` 的区别是什么？

# 考察点

- 弱类型比较
- 严格比较
- 隐式类型转换

# 参考答案

先讲结论：`==` 会做类型转换后再比较，`===` 要求类型和值都相同。

在工程里，在接口参数、权限判断和登录状态判断里，优先使用 `===`，这样可以避免字符串、数字、布尔值混比带来的歧义。

容易踩坑的是 把 `0`、`"0"`、`false`、`null` 混在一起比较，容易出现逻辑漏洞。面试回答时，最好把概念、典型场景和常见误区一起说明。

# 可追问

- 为什么 `empty("0")` 会让人踩坑？
- 什么时候 `==` 还有使用价值？

# 相关知识

- 类型转换
- empty/isset
- 布尔上下文
