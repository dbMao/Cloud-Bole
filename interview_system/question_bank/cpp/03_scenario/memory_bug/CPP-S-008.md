---
id: CPP-S-008
role: cpp
type: scenario
topic: memory_bug
difficulty: medium
source: ai_generated
tags:
  - cpp
  - scenario
  - memory_bug
  - double_free
  - heap_corruption
---

# 问题

如果一个 C++ 模块升级后偶发出现 double free 或 heap corruption，你会怎么定位责任代码？

# 考察点

- 重复释放的典型成因
- 堆损坏的定位思路
- 所有权模型审查
- 工具与日志配合

# 参考答案

这类问题我会先怀疑所有权边界被破坏了，比如多个对象都认为自己该释放同一块资源，或者从裸指针迁移到智能指针的过程中出现了重复接管。表面 free 报错的位置往往不是根因。

定位时我会优先在测试环境打开 ASan、UBSan 和 glibc 内存检查，把问题尽量前移到第一次非法访问或释放；同时审查最近改动里是否新增了手工 delete、跨模块传指针或自定义析构逻辑。

如果问题触发概率低，我会给关键对象打唯一 ID，记录创建、转移和释放链路，最终把资源所有权从约定俗成改成代码里能表达清楚的 unique_ptr、move 或禁止复制。

# 可追问

- 为什么堆损坏经常在离根因很远的地方崩？
- unique_ptr 能完全避免 double free 吗？
- 什么情况下自定义 deleter 很重要？

# 处理框架

1. 先把问题尽量前移，用 sanitizer 捕获第一次非法访问或释放。
2. 审查最近改动中的资源所有权和生命周期变化。
3. 给关键对象建立创建到释放的追踪链，定位重复持有点。
4. 将隐式约定改为显式所有权模型，降低再次引入风险。
5. 补回归测试，覆盖异常路径和边界输入。

# 相关知识

- AddressSanitizer
- UBSan
- unique_ptr
- 资源所有权
