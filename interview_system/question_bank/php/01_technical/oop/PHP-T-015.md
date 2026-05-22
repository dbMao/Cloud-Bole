---
id: PHP-T-015
role: php
type: technical
topic: oop
difficulty: medium
source: ai_generated
tags:
  - php
  - technical
  - oop
  - visibility
  - encapsulation
---

# 问题

`public`、`protected`、`private` 的使用边界怎么把握？

# 考察点

- 可见性控制
- 封装边界
- 继承设计

# 参考答案

先讲结论：`public` 面向外部调用契约，`protected` 面向继承体系内部扩展，`private` 面向类自身实现细节。

在工程里，判断边界时，可以先问一个问题：这个方法或属性是不是外部必须知道的业务能力，还是当前实现细节。多数情况下，应该尽量收紧可见性，而不是默认全开。

容易踩坑的是 如果内部细节暴露过多，后面别人会把它当成稳定接口使用，重构成本会迅速上升。。面试回答时，最好把概念、典型场景和常见误区一起说明。

# 可追问

- 为什么说默认收紧可见性能降低维护成本？
- 属性通常为什么不建议直接 `public` 暴露？

# 相关知识

- 可见性
- 封装边界
- 继承扩展
