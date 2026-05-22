---
id: JAVA-T-048
role: java
type: technical
topic: spring
difficulty: medium
source: ai_generated
tags:
  - java
  - technical
  - spring
  - @Autowired
  - 按类型注入
  - 歧义
---

# 问题

@Autowired 按类型注入时常见会遇到什么问题？

# 考察点

- @Autowired
- 按类型注入
- 歧义

# 参考答案

先给结论：按类型注入最常见的问题是存在多个候选 Bean，或者代理对象与真实类型不一致。好的回答会提到 @Qualifier、@Primary、构造器注入以及接口抽象设计。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 为什么更推荐构造器注入？
- @Resource 和 @Autowired 的核心差异是什么？

# 相关知识

- @Qualifier
- @Primary
- 构造器注入
