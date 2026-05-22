---
id: JAVA-T-030
role: java
type: technical
topic: jvm
difficulty: hard
source: ai_generated
tags:
  - java
  - technical
  - jvm
  - OOM
  - 排查
  - dump
---

# 问题

JVM 常见 OOM 类型有哪些？你会怎么排查？

# 考察点

- OOM
- 排查
- dump

# 参考答案

先给结论：排查 OOM 时，先分清是堆、元空间、直接内存还是线程数打满，再结合日志、监控和 dump 文件定位。好的回答应体现“先确认类型，再找增长源头，最后回到代码和流量模型”的思路。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 堆 OOM 和 Metaspace OOM 的排查路径有什么不同？
- 为什么直接增大堆不一定能解决问题？

# 相关知识

- heap dump
- MAT
- 线程分析
