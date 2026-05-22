---
id: PHP-T-027
role: php
type: technical
topic: composer_framework
difficulty: hard
source: ai_generated
tags:
  - php
  - technical
  - composer_framework
  - dependency_conflict
  - debug
---

# 问题

Composer 依赖冲突通常是怎么产生的？遇到冲突时你会怎么排查？

# 考察点

- 间接依赖冲突
- 版本约束分析
- 排障思路

# 参考答案

先讲结论：依赖冲突本质上是多个包对同一个依赖给出了不兼容的版本要求，Composer 无法同时满足这些约束。

在工程里，排查时要先看冲突提示里是谁依赖了谁、卡在哪个包的哪个版本范围，再结合 `why`、`why-not`、升级日志和框架版本要求缩小范围。

容易踩坑的是 这类问题不适合靠反复删包碰运气，真正关键的是看清约束链条和升级边界。。面试回答时，最好把概念、适用场景和典型问题一起讲清楚。

# 可追问

- `composer why-not` 适合解决什么问题？
- 为什么间接依赖升级比直接依赖更隐蔽？

# 相关知识

- 依赖图
- why-not
- 版本冲突
