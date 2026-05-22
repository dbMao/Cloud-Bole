---
id: JAVA-T-050
role: java
type: technical
topic: spring
difficulty: medium
source: ai_generated
tags:
  - java
  - technical
  - spring
  - Spring MVC
  - DispatcherServlet
  - 拦截器
---

# 问题

Spring MVC 一次请求从进入到返回大致经历哪些环节？

# 考察点

- Spring MVC
- DispatcherServlet
- 拦截器

# 参考答案

先给结论：请求会先到 DispatcherServlet，再由 HandlerMapping 找处理器、由 HandlerAdapter 执行控制器，最后经过视图解析或消息转换器返回结果。面试里最好补充拦截器、异常处理器和参数解析器的角色。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- @ResponseBody 是在哪一步把对象转成 JSON 的？
- 拦截器和过滤器分别更适合放在哪一层？

# 相关知识

- HandlerMapping
- 消息转换器
- 异常处理
