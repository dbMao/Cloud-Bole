## Q093

* role: golang
* category: scenario
* difficulty: easy
* tags: CPU排查, pprof, 基础排障

### question

某个 Go HTTP 服务最近 CPU 持续偏高，但 QPS 没明显增长。作为值班后端，你会先怎么排查？

### answer_points

* 先确认监控时间点、变更记录和是否为单实例异常
* 查看 CPU、goroutine、错误率、RT、日志量等基础指标
* 采集 pprof 或 goroutine dump，判断是否为空转、热循环或锁竞争
* 对照最近发布、配置变更和流量结构变化定位根因

### follow_up

* 如果不能立即开 pprof，你会先看哪些替代证据？
* 如何区分是代码问题还是容器资源限制问题？

## Q094

* role: golang
* category: scenario
* difficulty: easy
* tags: RT升高, 下游超时, 接口排查

### question

某个查询接口的 RT 突然从 50ms 上升到 300ms，你会如何快速判断是 Go 服务自身变慢还是下游依赖变慢？

### answer_points

* 先看服务内部分段耗时、下游调用耗时和错误码变化
* 对比入口 RT 与数据库、Redis、RPC 子调用指标
* 结合 trace 判断慢点是否集中在某个依赖或某段逻辑
* 若仅单实例异常，再查 GC、CPU、连接池和热点日志

### follow_up

* 没有 trace 时你会怎么补足证据？
* 如果多个下游都变慢，你先看什么？

## Q095

* role: golang
* category: scenario
* difficulty: easy
* tags: goroutine泄漏, 监控, 生命周期

### question

你发现一个 Go 服务的 goroutine 数量持续增长，但 QPS 比较稳定。你会如何判断是否存在 goroutine 泄漏？

### answer_points

* 先确认增长趋势是否长期存在，而非瞬时峰值
* 采集 goroutine profile，观察大量阻塞点是否集中
* 排查 channel 接收阻塞、无超时调用、后台协程无退出条件等代码
* 结合发布记录判断是否某次改动引入生命周期缺陷

### follow_up

* 哪些监控可以提前暴露 goroutine 泄漏？
* 如果泄漏只在特定接口触发，你怎么定位？

## Q096

* role: golang
* category: scenario
* difficulty: easy
* tags: 内存增长, heap, 排障

### question

某 Go 服务内存占用持续上涨，重启后短时间恢复正常。你会如何做第一轮排查？

### answer_points

* 先确认是流量增长、缓存增长还是异常泄漏
* 查看 heap profile、GC 频率、对象分布和热点接口
* 排查大切片引用、缓存未过期、请求对象堆积等常见问题
* 结合业务时间点看是否有批处理、定时任务或新功能上线

### follow_up

* 如何区分“缓存正常增长”和“真正泄漏”？
* 哪类代码最容易导致大对象长期被引用？

## Q097

* role: golang
* category: scenario
* difficulty: easy
* tags: channel死锁, goroutine, 定位

### question

一个新上线的异步处理模块偶发卡死，怀疑和 channel 使用有关。你会怎么定位？

### answer_points

* 查看 goroutine dump，确认是否大量阻塞在 send/recv
* 核对生产者消费者数量、缓冲区容量和关闭时机
* 检查是否存在无人消费、重复关闭或 select 分支遗漏
* 通过最小化复现场景和单测复现卡死路径

### follow_up

* 哪种 channel 误用最容易导致“偶发卡死”？
* 你会如何给这个模块补什么测试？

## Q098

* role: golang
* category: scenario
* difficulty: easy
* tags: 锁竞争, 并发优化, 排查

### question

某个热点接口在高峰期出现明显抖动，怀疑是共享 map 加锁导致的。你会怎么验证？

### answer_points

* 先看接口 RT、CPU 和 goroutine 阻塞趋势
* 采集 mutex profile 或 block profile 观察锁热点
* 检查共享 map 的访问模式、锁粒度和临界区逻辑
* 用压测和 benchmark 对比改造前后的锁竞争表现

### follow_up

* 如果确认锁竞争严重，你的第一版优化会怎么做？
* 什么情况下你不会直接换成 `sync.Map`？

## Q099

* role: golang
* category: scenario
* difficulty: easy
* tags: 发布故障, 超时, 回滚

### question

某 Go 服务发布后突然出现大量超时告警，你作为发布值班同学会怎么处理？

### answer_points

* 先看是否与本次变更强相关，并快速评估影响范围
* 对比发布前后 RT、错误率、CPU、连接池、下游耗时
* 优先止血，必要时回滚或关闭新功能开关
* 保留现场证据后再定位代码、配置或依赖侧问题

### follow_up

* 什么情况下你会优先降级而不是直接回滚？
* 发布后观察窗口里你最关注哪些指标？

## Q100

* role: golang
* category: scenario
* difficulty: easy
* tags: 雪崩防护, 限流, 降级

### question

某个 Go 微服务依赖一个经常抖动的下游接口，你会给它加哪些基础保护措施，防止故障传染？

### answer_points

* 设置明确超时，避免请求长期阻塞
* 对瞬时错误做有限重试，并限制重试次数
* 加限流、熔断和降级兜底，避免把实例拖死
* 补齐依赖级监控和告警，尽早发现异常趋势

### follow_up

* 什么样的错误适合重试，什么不适合？
* 如果下游完全不可用，你的降级策略会怎么定？

## Q101

* role: golang
* category: scenario
* difficulty: easy
* tags: worker pool, 异步任务, 并发控制

### question

有一个 Go 任务系统需要并发处理图片转码任务，但下游存储接口容易被打满。你会如何设计基础版 worker pool？

### answer_points

* 固定 worker 数量，限制并发请求规模
* 设置有界队列，避免任务无限堆积
* 为单任务设置超时和失败重试上限
* 打出队列长度、成功率、耗时和失败原因指标

### follow_up

* 队列打满时你会怎么处理新任务？
* 如何让 worker pool 支持优雅退出？

## Q102

* role: golang
* category: scenario
* difficulty: easy
* tags: 幂等, 重复请求, 接口设计

### question

一个 Go 写接口因为客户端重试，偶尔会出现重复创建数据。你会如何补一版基础幂等方案？

### answer_points

* 定义业务唯一键或请求幂等键
* 在写入前后做去重校验，防止重复执行
* 幂等结果要能重复返回，而不是简单报错
* 将重试策略、超时和日志一起补齐，便于追踪重复请求

### follow_up

* 幂等键放在哪里更合适，Header 还是 Body？
* 如果第一次执行成功但响应丢了怎么办？

## Q103

* role: golang
* category: scenario
* difficulty: easy
* tags: 限流, 网关, 服务保护

### question

某个 Go 服务突然被营销流量打爆，你需要先做一版快速限流止血。你会怎么下手？

### answer_points

* 先确认限流维度，如接口、用户、IP、租户或全局
* 在网关或服务入口加本地限流，优先快速止血
* 对非核心流量返回明确限流结果或降级数据
* 观察成功率、RT 和下游压力，动态调整阈值

### follow_up

* 为什么快速止血阶段不一定先做分布式限流？
* 核心用户和普通用户的限流策略要如何区分？

## Q104

* role: golang
* category: scenario
* difficulty: easy
* tags: 数据库慢查询, Go优化, 接口性能

### question

某接口慢主要是数据库查询耗时高，但短时间内没法改表结构。你在 Go 层可以先做哪些优化？

### answer_points

* 减少无效字段查询和重复查询次数
* 引入缓存、批量查询或结果复用降低数据库压力
* 设置超时和连接池参数，避免请求堆积
* 对非关键字段做异步化或延迟加载

### follow_up

* 哪些优化属于止血，哪些属于长期治理？
* 为什么不能把所有问题都甩给数据库同学？

## Q105

* role: golang
* category: scenario
* difficulty: easy
* tags: 日志建设, 排障, 可观测性

### question

线上问题复现困难，团队发现日志字段经常缺失。你会如何改造 Go 服务日志，提升基础排障能力？

### answer_points

* 统一接入结构化日志格式和字段规范
* 为请求链路补 traceId、请求ID、用户ID、错误码等字段
* 区分访问日志、业务日志、错误日志，减少混杂
* 为关键写操作和下游失败补足上下文信息

### follow_up

* 哪些日志字段最容易遗漏但最关键？
* 怎么防止日志越补越乱？

## Q106

* role: golang
* category: scenario
* difficulty: easy
* tags: 配置热更新, 开关治理, 风险控制

### question

你负责的 Go 服务需要支持配置热更新，例如限流阈值和灰度开关。你会优先关注哪些风险？

### answer_points

* 配置变更后是否能被所有实例及时感知
* 更新过程是否线程安全，避免读到不一致状态
* 配置值是否合法，是否有兜底默认值和回滚机制
* 变更要有审计、告警和灰度范围控制

### follow_up

* 什么配置你会坚持只允许重启生效？
* 热更新失败时服务应该怎么表现？

## Q107

* role: golang
* category: scenario
* difficulty: easy
* tags: 优雅退出, 信号处理, 服务关闭

### question

某个 Go 服务在重启时偶尔丢请求，你会如何检查优雅退出是否真正生效？

### answer_points

* 查看进程收到退出信号后的日志和退出耗时
* 确认是否先摘流，再停止接收新请求
* 核对在途请求、后台任务、连接池是否被正确收尾
* 在测试环境模拟滚动发布验证是否还有请求中断

### follow_up

* K8s 环境下还要检查哪些配置？
* 如果退出时间过长，你会怎么取舍？

## Q108

* role: golang
* category: scenario
* difficulty: easy
* tags: context取消, 超时传播, 下游调用

### question

你发现某个请求已经超时返回了，但对应的 Go 后台查询还在继续跑。你会怎么修这个问题？

### answer_points

* 检查请求 context 是否正确传到所有下游函数
* 确认数据库、RPC、HTTP 客户端是否使用带 context 的接口
* 为耗时 goroutine 增加取消监听和退出逻辑
* 补测试验证客户端取消或超时时下游能尽快停止

### follow_up

* 哪些库表面支持 context，实际仍可能无法及时停止？
* 如何避免为了解决取消问题引入新的 goroutine 泄漏？

## Q109

* role: golang
* category: scenario
* difficulty: easy
* tags: Redis超时, 缓存, 接口降级

### question

某个依赖 Redis 的 Go 接口开始频繁超时，但数据库仍正常。你会如何先保证接口可用性？

### answer_points

* 先确认是否为 Redis 自身异常、网络抖动或连接池问题
* 适当降级到数据库回源，并控制回源并发
* 对非核心字段允许返回默认值或旧缓存
* 同时限制超时和重试，避免把问题放大到数据库

### follow_up

* 如何防止 Redis 故障时数据库被一起打挂？
* 回源逻辑里最容易遗漏什么保护措施？

## Q110

* role: golang
* category: scenario
* difficulty: easy
* tags: MQ消费, 积压, 基础治理

### question

你负责的 Go 消费者服务出现消息积压，业务方催得很急。第一轮你会怎么判断瓶颈是在消费端还是在下游依赖？

### answer_points

* 看消费速率、消息堆积曲线和实例资源使用
* 分析单条消息处理耗时、失败率和重试情况
* 区分是消费者并发不足，还是数据库/RPC 调用过慢
* 必要时临时扩容或降级非关键逻辑，先恢复消费能力

### follow_up

* 什么情况下盲目扩容会让问题更糟？
* 如何判断是“慢”还是“卡住不动”？

## Q111

* role: golang
* category: scenario
* difficulty: easy
* tags: 健康检查, K8s, 服务治理

### question

某个 Go 服务实例经常被 Kubernetes 重启，但应用日志看起来不明显报错。你会从哪些角度排查健康检查问题？

### answer_points

* 查看 liveness/readiness 探针配置和失败时间点
* 对照应用启动耗时、GC 抖动、线程阻塞和依赖探活逻辑
* 判断是否把重依赖检查放进了存活探针导致误杀
* 结合容器事件、资源限制和应用日志交叉验证

### follow_up

* 为什么 readiness 和 liveness 不能混用？
* 探针接口里哪些逻辑不应该做？

## Q112

* role: golang
* category: scenario
* difficulty: easy
* tags: 单元测试, 回归风险, 工程实践

### question

一个 Go 服务最近频繁因为小改动引起线上回归。作为开发同学，你会先补哪类测试来降低风险？

### answer_points

* 优先补核心业务逻辑和历史高故障点的单元测试
* 为接口参数校验、状态转换、错误分支补表驱动测试
* 对关键下游交互补集成测试或契约测试
* 把回归用例沉淀到 CI，形成发布前门槛

### follow_up

* 哪类测试最能快速止住高频回归？
* 如何避免测试写了很多但依然挡不住线上问题？
