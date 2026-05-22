---
id: PHP-T-076
role: php
type: technical
topic: algorithm
difficulty: easy
source: ai_generated
tags:
  - php
  - technical
  - algorithm
  - sort
  - complexity
---

# 问题

PHP 中常见排序函数和排序算法复杂度，面试里通常需要理解到什么程度？

# 考察点

- 排序复杂度
- 内置排序函数
- 稳定性意识

# 参考答案

先讲结论：面试里通常不要求你手写底层实现，但要知道常见排序的大致复杂度、稳定性，以及 `sort`、`rsort`、`asort`、`usort` 这类函数分别影响什么。

在工程里，在业务开发里，更多是正确选函数、理解键和值是否保留、比较函数怎么写，而不是造轮子。

容易踩坑的是 如果排序逻辑涉及多字段或稳定性要求，却只会随手 `sort`，很容易出现隐蔽 bug。。面试里如果能把风险、治理方式和业务影响连起来讲，会更有说服力。

# 可追问

- `sort` 和 `asort` 的区别是什么？
- 稳定排序在业务里什么时候重要？

# 相关知识

- 排序复杂度
- sort/asort/usort
- 稳定性
