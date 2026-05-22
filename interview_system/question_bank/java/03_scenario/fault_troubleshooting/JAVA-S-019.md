---
id: JAVA-S-019
role: java
type: scenario
topic: fault_troubleshooting
difficulty: hard
source: ai_generated
tags:
  - java
  - scenario
  - fault_troubleshooting
  - Full GC
  - GC 分析
  - 内存压力
---

# 问题

Full GC 频繁但堆看起来还没满，你会如何分析？

# 考察点

- Full GC
- GC 分析
- 内存压力

# 参考答案

我会按“先确认影响范围，再止血，再定位，再修复，最后复盘”的顺序来处理。Full GC 频繁不代表一定是堆空间不够，也可能是元空间、显式 System.gc、晋升失败、老年代碎片或参数配置不合理。排查时必须结合 GC 日志和对象分布，而不是只看一个内存占用百分比。

面试里回答场景题时，关键不是一句“我会排查日志”，而是要说出你为什么先做这一步、这一步会拿到什么证据，以及下一步如何据此收敛问题范围。

# 可追问

- 为什么碎片也会诱发 Full GC？
- 什么证据能说明是晋升失败而不是单纯对象太多？

# 处理框架

- 先确认触发 Full GC 的直接原因
- 结合 GC 日志看回收前后变化
- 分析对象年龄和分布情况
- 回到参数和代码层做针对优化

# 相关知识

- GC 日志
- 元空间
- 晋升失败
