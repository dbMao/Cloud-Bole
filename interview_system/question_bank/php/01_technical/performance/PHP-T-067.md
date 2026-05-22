---
id: PHP-T-067
role: php
type: technical
topic: performance
difficulty: easy
source: ai_generated
tags:
  - php
  - technical
  - performance
  - opcache
  - bytecode
---

# 问题

OPcache 在 PHP 项目里主要解决什么问题？

# 考察点

- 字节码缓存
- 请求性能
- 部署注意点

# 参考答案

先讲结论：OPcache 会把 PHP 脚本编译后的字节码缓存起来，避免每次请求都重复做解析和编译，从而降低 CPU 开销。

在工程里，这对访问频繁、文件数量多的 PHP 应用很有价值，通常也是线上环境的基础优化项。

容易踩坑的是 但它不是所有性能问题的答案，遇到慢 SQL、慢依赖或业务逻辑热点时，根因仍在别处。。面试里如果能把风险、治理方式和业务影响连起来讲，会更有说服力。

# 可追问

- 为什么开启 OPcache 后发布流程要考虑缓存刷新？
- CLI 场景会不会也受 OPcache 影响？

# 相关知识

- OPcache
- 字节码缓存
- 部署刷新
