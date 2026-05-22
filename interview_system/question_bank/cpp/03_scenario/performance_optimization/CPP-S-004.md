---
id: CPP-S-004
role: cpp
type: scenario
topic: performance_optimization
difficulty: hard
source: ai_generated
tags:
  - cpp
  - scenario
  - performance_optimization
  - gateway
  - scaling
---

# 问题

如果你的 C++ 网关服务在单机上随着 CPU 核数增加，吞吐并没有线性提升，你会怎么分析瓶颈？

# 考察点

- 多核扩展性分析
- 共享状态和锁竞争
- NUMA 与缓存一致性开销
- 线程模型优化

# 参考答案

这类问题通常不是机器不够强，而是程序的并行扩展性有瓶颈。我会先确认随着核数增加，线程是否真的忙起来，还是少数线程忙、部分线程闲。

在 C++ 网关里，常见问题包括全局连接锁、accept 压在单线程、跨线程投递过多、false sharing、NUMA 下频繁访问远端内存。定位时我会结合锁统计、perf、线程栈和拓扑信息，看扩展受限在哪一层。

优化上会朝分片和局部性方向走，比如按连接做线程归属、拆分全局队列、减少共享写、按 NUMA 绑定线程和内存。目标不是绝对线性，而是在可维护前提下把共享开销压低。

# 可追问

- false sharing 是怎么拖慢多核性能的？
- 什么时候应该按连接做线程绑定？
- SO_REUSEPORT 在这类场景里有什么帮助？

# 处理框架

1. 先确认扩展性问题是 CPU、锁、调度还是内存局部性导致。
2. 分析线程忙闲分布、锁竞争和跨线程通信路径。
3. 找出全局共享写热点，尽量做分片、亲和和局部化处理。
4. 对比优化前后的吞吐、上下文切换和 cache miss。
5. 保留回滚方案，避免为了极致性能牺牲过多可维护性。

# 相关知识

- false sharing
- NUMA
- 线程亲和性
- SO_REUSEPORT
