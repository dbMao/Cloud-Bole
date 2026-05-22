---
id: PHP-T-008
role: php
type: technical
topic: php_basic
difficulty: medium
source: ai_generated
tags:
  - php
  - technical
  - php_basic
  - trait
  - reuse
---

# 问题

Trait 的作用是什么？和继承相比怎么选？

# 考察点

- 代码复用
- 组合优先于继承
- 冲突处理

# 参考答案

先讲结论：Trait 主要用于横向复用一组方法实现，它不代表严格的 is-a 关系，更像把可复用能力混入多个类。

在工程里，在日志、格式化、通用辅助能力这类场景里，Trait 可以减少重复代码，但领域建模和层级关系仍应优先靠接口与继承表达。

容易踩坑的是 常见问题是把 Trait 用成“万能代码收纳箱”，导致类行为来源不清晰，后面排查方法覆盖和冲突会比较痛苦。。面试回答时，最好把概念、典型场景和常见误区一起说明。

# 可追问

- Trait 冲突时该怎么解决？
- 为什么说 Trait 不能替代接口设计？

# 相关知识

- Trait 冲突解决
- 接口设计
- 组合复用
