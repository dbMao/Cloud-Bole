---
id: JAVA-T-036
role: java
type: technical
topic: concurrency
difficulty: medium
source: ai_generated
tags:
  - java
  - technical
  - concurrency
  - wait
  - notify
  - sleep
---

# 问题

wait/notify 和 sleep 的区别是什么？

# 考察点

- wait
- notify
- sleep

# 参考答案

先给结论：sleep 是 Thread 的静态方法，只让当前线程暂停但不释放锁；wait 是 Object 的方法，必须在同步块里调用，并会释放当前持有的监视器。回答时要把它们的语义和使用场景区分开。

面试里比较稳的表达方式是先把概念边界说清，再补充底层机制、适用场景和常见误区。这样既能证明你不是只背过定义，也能体现你知道它为什么会影响真实系统设计和编码决策。

# 可追问

- 为什么 wait 要放在 while 里而不是 if？
- notify 和 notifyAll 如何取舍？

# 相关知识

- 监视器
- 条件等待
- 虚假唤醒
