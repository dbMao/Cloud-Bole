---
id: PHP-T-006
role: php
type: technical
topic: php_basic
difficulty: medium
source: ai_generated
tags:
  - php
  - technical
  - php_basic
  - exception
  - warning
---

# 问题

异常、错误、warning、notice 在 PHP 里有什么区别？

# 考察点

- 运行时问题分类
- 异常处理方式
- 线上治理思路

# 参考答案

先讲结论：Exception 和 Error 都可以被 `Throwable` 统一捕获，但它们表达的语义不同；warning 和 notice 更多是运行时提示，不一定会立刻中断脚本。

在工程里，工程上要区分业务异常、程序错误和环境问题。业务可预期问题应当转成可处理的异常；真正的代码缺陷则要通过日志、告警和修复闭环解决。

容易踩坑的是 如果只会在最外层一把 `catch`，却不区分错误级别和上下文，排障时会非常被动。。面试回答时，最好把概念、典型场景和常见误区一起说明。

# 可追问

- 为什么很多框架会统一接管异常处理？
- 哪些 warning 不应该在线上被忽略？

# 相关知识

- Throwable
- 错误级别
- 统一异常处理
