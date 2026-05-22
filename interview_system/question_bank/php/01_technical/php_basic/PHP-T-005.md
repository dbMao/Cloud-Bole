---
id: PHP-T-005
role: php
type: technical
topic: php_basic
difficulty: medium
source: ai_generated
tags:
  - php
  - technical
  - php_basic
  - reference
  - cow
---

# 问题

PHP 的引用传递和写时复制机制是怎样的？

# 考察点

- 值语义与引用语义
- 写时复制
- 性能理解

# 参考答案

先讲结论：PHP 普通变量赋值大多采用写时复制，也就是多个变量先共享同一份底层 zval，只有真正写入时才分离；引用则是多个变量直接绑定到同一语义实体。

在工程里，这也是为什么很多看起来“复制了一份数组”的代码，在没有修改之前不一定真的发生了完整内存拷贝。

容易踩坑的是 常见误区是把引用当成性能优化手段到处使用，结果让变量关系变得难以理解，反而增加维护风险。。面试回答时，最好把概念、典型场景和常见误区一起说明。

# 可追问

- 数组传参什么时候会真的触发拷贝？
- 引用在 foreach 里为什么容易出 bug？

# 相关知识

- zval
- copy on write
- foreach 引用
