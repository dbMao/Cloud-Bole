---
id: PHP-T-009
role: php
type: technical
topic: php_basic
difficulty: medium
source: ai_generated
tags:
  - php
  - technical
  - php_basic
  - generator
  - yield
---

# 问题

Generator 和普通数组返回相比有什么优势？

# 考察点

- 惰性计算
- 内存占用
- 遍历场景

# 参考答案

先讲结论：Generator 通过 `yield` 实现按需生成数据，不需要一次性把全部结果放进数组，所以在大数据遍历、批处理和流式读取里更省内存。

在工程里，比如导出数据、逐行读取文件、分批扫描数据库时，Generator 往往比一次性组装大数组更稳。

容易踩坑的是 但 Generator 不适合所有场景，如果业务后续需要随机访问、重复遍历或立即统计总数，就要重新评估数据结构。。面试回答时，最好把概念、典型场景和常见误区一起说明。

# 可追问

- Generator 和普通迭代器有什么关系？
- 为什么 Generator 适合大批量数据处理？

# 相关知识

- yield
- Iterator
- 流式处理
