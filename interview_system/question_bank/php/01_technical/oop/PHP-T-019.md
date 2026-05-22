---
id: PHP-T-019
role: php
type: technical
topic: oop
difficulty: hard
source: ai_generated
tags:
  - php
  - technical
  - oop
  - lsb
  - self_static
---

# 问题

`self`、`static`、`parent` 和 late static binding 分别是什么含义？

# 考察点

- 继承解析规则
- 静态绑定
- 可扩展性

# 参考答案

先讲结论：`self` 在定义类上下文里解析，`parent` 指向父类，`static` 在很多场景下支持晚期静态绑定，会根据实际调用类决定解析结果。

在工程里，这在工厂方法、Active Record、继承扩展这类代码里很关键，因为用错关键字会直接影响子类是否能按预期覆写和返回正确实例。

容易踩坑的是 如果只会背“`static` 更动态”，但说不出它对继承层次的影响，通常说明还没真正理解 late static binding。。面试回答时，最好把概念、典型场景和常见误区一起说明。

# 可追问

- `new self()` 和 `new static()` 的差别是什么？
- 为什么很多框架底层会用到 late static binding？

# 相关知识

- late static binding
- 继承工厂
- 关键字解析
