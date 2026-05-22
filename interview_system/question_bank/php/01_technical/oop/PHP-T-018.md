---
id: PHP-T-018
role: php
type: technical
topic: oop
difficulty: medium
source: ai_generated
tags:
  - php
  - technical
  - oop
  - clone
  - deep_copy
---

# 问题

对象克隆和深拷贝在 PHP 中要注意什么？

# 考察点

- 对象复制语义
- 浅拷贝与深拷贝
- __clone

# 参考答案

先讲结论：PHP 对对象赋值时，默认是对象句柄共享而不是完整复制；使用 `clone` 才会生成新对象，但内部引用属性可能仍然需要手工处理。

在工程里，如果对象里还持有其他对象、资源句柄或外部连接，就要明确哪些可以共享，哪些必须在 `__clone` 里重新构建。

容易踩坑的是 很多 bug 不是“不知道 clone”，而是不清楚复制以后哪些状态仍然指向旧对象。。面试回答时，最好把概念、典型场景和常见误区一起说明。

# 可追问

- `clone` 默认是浅拷贝还是深拷贝？
- 哪些资源不适合通过 clone 复制？

# 相关知识

- clone
- __clone
- 对象句柄
