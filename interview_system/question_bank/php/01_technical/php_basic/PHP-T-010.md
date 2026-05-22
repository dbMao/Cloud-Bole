---
id: PHP-T-010
role: php
type: technical
topic: php_basic
difficulty: medium
source: ai_generated
tags:
  - php
  - technical
  - php_basic
  - closure
  - callback
---

# 问题

匿名函数和闭包在 PHP 里是怎么工作的？

# 考察点

- 作用域捕获
- use 关键字
- 回调设计

# 参考答案

先讲结论：PHP 的匿名函数本身就是闭包对象，可以通过 `use` 捕获外部变量；值捕获和引用捕获的语义不同。

在工程里，这在数组处理、事件回调、中间件链和依赖延迟执行里很常见，因为它能把行为作为参数传递。

容易踩坑的是 容易忽略的点是闭包捕获了什么对象、生命周期有多长，以及是否会把不该长期持有的数据一起带进去。。面试回答时，最好把概念、典型场景和常见误区一起说明。

# 可追问

- `use ($a)` 和 `use (&$a)` 有什么区别？
- 闭包为什么在中间件和容器里很常见？

# 相关知识

- Closure
- 变量捕获
- 回调函数
