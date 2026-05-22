## Q113

* role: golang
* category: scenario
* difficulty: medium
* tags: 锁竞争, 热点接口, 并发优化

### question

某个 Go 服务的高并发写接口在热点时段 RT 明显上升，排查发现大量时间耗在单个全局锁上。你会如何分析并改造？

### answer_points

* 先确认锁保护的数据范围和真正的共享资源边界
* 通过 mutex profile、代码路径和业务量分布定位竞争来源
* 评估拆锁、分片、局部缓存、异步化等优化手段
* 改造后要结合压测验证吞吐提升和正确性不退化

### follow_up

* 哪些场景下拆锁可能引入数据一致性问题？
* 如果无法改动数据结构，你还有什么折中方案？

## Q114

* role: golang
* category: scenario
* difficulty: medium
* tags: goroutine泄漏, HTTP客户端, context

### question

某个调用外部 HTTP 服务的 Go 模块上线后，goroutine 数每天都在涨。你会从哪些典型问题入手排查？

### answer_points

* 检查请求是否设置超时和 context 取消
* 核对响应体是否被读取并关闭，连接是否被复用
* 排查重试协程、异步日志或回调是否缺退出条件
* 结合 goroutine dump 看阻塞点是否集中在网络 I/O 或 channel

### follow_up

* 为什么不关闭 response body 会引出连带问题？
* 如果泄漏只在超时场景出现，你会重点看哪里？

## Q115

* role: golang
* category: scenario
* difficulty: medium
* tags: GC抖动, 延迟尖刺, 性能优化

### question

某个 Go 接口平均 RT 正常，但 P99 在高峰期会突然拉高，怀疑和 GC 抖动有关。你会如何验证并优化？

### answer_points

* 观察 GC 次数、停顿时间、分配速率和尾延迟是否相关
* 用 heap/alloc profile 找高分配热点和大对象路径
* 评估对象复用、减少临时分配、降低日志序列化开销等优化
* 改动后对比 GC 指标和 P99，确认收益是否稳定

### follow_up

* 为什么平均 RT 正常不能说明服务没问题？
* 什么时候不该急着做对象池优化？

## Q116

* role: golang
* category: scenario
* difficulty: medium
* tags: 数据库连接池, 超时, 容量治理

### question

某个 Go 服务在流量峰值时频繁出现数据库超时，但数据库 CPU 并不高。你会如何判断是不是连接池打满导致的？

### answer_points

* 查看连接池等待时间、活跃连接数、空闲连接数指标
* 对照请求并发、事务时长和慢 SQL 比例分析占用原因
* 检查是否存在长事务、连接泄漏或连接生命周期过长
* 在保证数据库承载范围内调整池参数并优化持连接时间

### follow_up

* 连接池参数调大后为什么可能反而更差？
* 代码层哪些写法最容易造成连接占用过久？

## Q117

* role: golang
* category: scenario
* difficulty: medium
* tags: Redis热点, 缓存击穿, singleflight

### question

一个热点配置 key 过期后，大量 Go 实例同时回源数据库，导致数据库瞬间打满。你会如何改造？

### answer_points

* 对同一 key 的回源请求做并发合并或互斥控制
* 引入随机过期和异步刷新，避免集中失效
* 对热点 key 做本地缓存或预热
* 配合降级和监控，防止 Redis 故障扩散到数据库

### follow_up

* 本地缓存会带来什么一致性问题？
* 这种场景下为什么 singleflight 常常有用？

## Q118

* role: golang
* category: scenario
* difficulty: medium
* tags: MQ重试, 死信, 幂等

### question

你的 Go 消费者处理订单消息时，偶发下游超时导致消息反复重试，业务方投诉重复通知很多。你会如何治理？

### answer_points

* 先补消费幂等，保证重复消息不会重复生效
* 区分可重试和不可重试错误，限制重试次数
* 为持续失败消息设置死信队列和人工处理机制
* 结合下游超时、熔断和告警缩小重试风暴

### follow_up

* 哪些错误你会直接进死信而不是继续重试？
* 幂等和死信之间的职责边界是什么？

## Q119

* role: golang
* category: scenario
* difficulty: medium
* tags: trace, 链路排查, 微服务

### question

用户反馈一个跨多个 Go 微服务的下单流程偶发超时，你会如何利用 trace 和日志把慢点找出来？

### answer_points

* 先按 traceId 聚合同一请求的全链路 span
* 看耗时最长的服务段、重试次数和错误传播路径
* 对照对应服务日志，补齐入参、错误和关键业务状态
* 进一步拆分是网络、序列化、数据库还是业务锁导致的延迟

### follow_up

* 如果部分服务还没接 trace，你怎么补排查链路？
* 哪些 trace 字段最值得统一规范？

## Q120

* role: golang
* category: scenario
* difficulty: medium
* tags: 配置变更, 故障注入, 灰度

### question

某次配置热更新后，只有一部分 Go 实例出现异常返回，另一部分正常。你会如何分析这种“不一致故障”？

### answer_points

* 核对配置中心推送状态和各实例实际生效版本
* 检查配置加载是否线程安全、是否存在本地缓存旧值
* 对比异常实例和正常实例的日志、指标、启动参数
* 设计灰度发布、版本打点和回滚机制，避免下次再现

### follow_up

* 为什么配置也需要像代码一样做版本化？
* 如何快速让所有实例回到一致状态？

## Q121

* role: golang
* category: scenario
* difficulty: medium
* tags: 优雅退出, 消费者, 重复消费

### question

一个 Go 消费者服务在滚动发布时经常出现重复消费和任务丢失，你会怎么梳理退出流程并修复？

### answer_points

* 先停止拉取新消息，再处理在途任务
* 确认 ack 提交时机与业务落库顺序是否正确
* 为退出过程设置超时和状态打点，避免卡死或强杀
* 结合幂等和补偿机制兜底，降低退出中的不一致风险

### follow_up

* 为什么“先停进程再停消费”很危险？
* 哪些监控能反映优雅退出是否真的生效？

## Q122

* role: golang
* category: scenario
* difficulty: medium
* tags: gRPC, 超时预算, 服务治理

### question

某条 gRPC 调用链一共串了 4 个 Go 服务，最上游超时时间设置为 800ms。你会如何分配超时预算并避免层层放大？

### answer_points

* 从总预算里预留入口处理和网络波动余量
* 按依赖重要性和历史耗时为每层设置子超时
* 超时应通过 context 逐层透传，避免子调用无限等待
* 禁止每层再额外无脑重试，防止预算被放大消耗

### follow_up

* 为什么下游超时不能都直接设成 800ms？
* 如果某层必须重试，你会怎样限制成本？

## Q123

* role: golang
* category: scenario
* difficulty: medium
* tags: 限流熔断, 服务治理, 降级

### question

你接手的 Go 服务几乎没有治理能力，下游抖动时会直接把自己拖死。你会如何分阶段落地限流、熔断和降级？

### answer_points

* 先补超时和依赖级监控，建立最基本止损能力
* 对关键依赖加熔断，对入口和热点路径加限流
* 为非核心功能准备降级逻辑和兜底数据
* 分阶段灰度上线，并通过演练验证治理规则是否有效

### follow_up

* 治理能力为什么不能一次性全开？
* 你会优先在哪一层做限流，为什么？

## Q124

* role: golang
* category: scenario
* difficulty: medium
* tags: 大批量任务, 并发控制, 下游保护

### question

一个 Go 批处理程序需要在半小时内处理完 100 万条数据，但不能把下游 RPC 服务打挂。你会如何设计并发模型？

### answer_points

* 先按批次切分任务，控制整体并发和单实例速率
* 用 worker pool 或令牌机制限制对下游的并发请求数
* 为每批任务设置超时、重试和失败记录
* 持续观察吞吐、错误率和下游压力，动态调参

### follow_up

* 为什么并发度不应该只看本服务 CPU？
* 如何处理长尾任务拖慢整体完成时间？

## Q125

* role: golang
* category: scenario
* difficulty: medium
* tags: 接口幂等, 状态机, 业务一致性

### question

某个 Go 写接口既会写数据库，又会发消息通知其他服务。现在要求支持安全重试，你会怎么设计幂等和一致性？

### answer_points

* 先以业务主键或请求号保障数据库写入幂等
* 发消息动作要和主事务结果关联，避免写成但没发或重复发
* 可以引入本地消息表、重试任务或事件外盒模式
* 对外返回要能表达“已处理”而不是简单报重复

### follow_up

* 为什么仅靠分布式事务思路通常不够落地？
* 如果消息发送成功但消费者重复处理怎么办？

## Q126

* role: golang
* category: scenario
* difficulty: medium
* tags: 结构化日志, 故障复盘, 规范建设

### question

团队 Go 服务很多，但日志字段风格完全不统一，导致跨服务排障效率很低。你会怎么推进一次日志规范改造？

### answer_points

* 先定义统一核心字段和日志等级规范
* 在公共中间件或日志库中封装默认字段注入
* 对关键服务分批改造，并提供示例和校验规则
* 用故障复盘案例说明收益，推动团队逐步统一

### follow_up

* 哪些字段必须全服务统一？
* 如何避免日志规范落地后又逐渐失控？

## Q127

* role: golang
* category: scenario
* difficulty: medium
* tags: pprof, 性能热点, 代码优化

### question

你通过 pprof 发现一个 Go 接口的大量 CPU 都耗在 JSON 序列化上。接下来你会如何判断优化方向？

### answer_points

* 先确认返回体大小、字段数量和序列化频率
* 排查是否有重复序列化、结构体设计冗余或日志重复打印
* 评估字段裁剪、对象复用、替代库或协议变更的收益和成本
* 优化后用 benchmark、压测和线上指标验证是否真实受益

### follow_up

* 什么情况下换 JSON 库意义不大？
* 如何避免为了性能牺牲过多可维护性？

## Q128

* role: golang
* category: scenario
* difficulty: medium
* tags: panic恢复, 中间件, 稳定性

### question

某个 Go HTTP 服务偶发 panic，虽然进程没挂，但用户请求直接 500。你会如何完善 recover 中间件和故障信息？

### answer_points

* 在入口统一 recover，防止单请求 panic 扩散
* 记录 panic 值、堆栈、请求参数摘要和 traceId
* 对敏感信息做脱敏，避免直接打出完整 body
* 补监控告警和问题接口聚合，便于后续治理

### follow_up

* 为什么只 recover 不等于问题解决了？
* 哪些 panic 你会考虑直接让进程退出？

## Q129

* role: golang
* category: scenario
* difficulty: medium
* tags: 健康检查, 依赖探活, 稳定性

### question

某 Go 服务把数据库和 Redis 全量探活都放进了 `/health`，结果下游抖动时实例不断被摘流。你会怎么改？

### answer_points

* 区分存活探针和就绪探针，不把重依赖逻辑塞给 liveness
* readiness 只反映是否适合接流，而不是所有依赖都绝对健康
* 对下游探活设置超时、缓存结果和失败阈值
* 结合降级能力，避免依赖短抖动就导致全实例退出服务

### follow_up

* 为什么健康检查接口本身也可能成为故障源？
* 哪些依赖你不会放进 readiness？

## Q130

* role: golang
* category: scenario
* difficulty: medium
* tags: GoModules, 依赖升级, 回归

### question

一次 Go 依赖升级后，线上出现 JSON 兼容性问题和部分下游请求失败。你会如何做排查和回滚控制？

### answer_points

* 先确认变更涉及的直接依赖和间接依赖范围
* 比对升级前后的行为差异、序列化结果和网络协议变化
* 评估是否立即回滚依赖版本，恢复线上稳定性
* 补充依赖升级测试基线和灰度流程，防止再次发生

### follow_up

* 间接依赖变更为什么也可能影响线上行为？
* 你会为依赖升级补哪类回归测试？

## Q131

* role: golang
* category: scenario
* difficulty: medium
* tags: K8s资源限制, RT抖动, 容器排障

### question

某个 Go 服务迁移到 Kubernetes 后，代码没变但 RT 明显变差。你会从哪些容器和运行时因素排查？

### answer_points

* 查看 CPU 限额、内存限制、实例副本数和节点负载
* 对比 `GOMAXPROCS`、GC 行为和容器节流情况
* 检查网络链路、Service 转发和探针配置是否增加额外开销
* 结合应用 profile 判断是资源约束还是代码热点被放大

### follow_up

* CPU throttling 会给 Go 服务带来什么典型症状？
* 为什么容器化后连接数和超时也可能需要重调？

## Q132

* role: golang
* category: scenario
* difficulty: medium
* tags: 反射优化, 动态能力, 性能权衡

### question

你发现某个通用 Go 框架大量使用反射，导致业务高峰时 CPU 压力很大。你会如何评估是优化框架还是限制使用场景？

### answer_points

* 先确认反射调用是否在高频热路径上
* 量化框架带来的通用收益和实际性能损耗
* 对热点场景可考虑缓存元信息、代码生成或手写直连实现
* 对非热点场景保留通用性，避免过度优化影响开发效率

### follow_up

* 如何判断一个框架优化值得投入？
* 如果框架是团队共用基础库，你会怎么推动改造？

## Q133

* role: golang
* category: scenario
* difficulty: medium
* tags: 数据竞争, race, 并发bug

### question

某个 Go 服务在压测时偶发数据错乱，线上又很难稳定复现，你怀疑是竞态问题。你会怎么推进定位？

### answer_points

* 先缩小到可疑模块，补压测和最小复现用例
* 用 `-race` 和代码审查查找共享变量的并发访问
* 重点看缓存、全局状态、异步回调和复用对象
* 修复后通过测试和压测验证错误不再出现

### follow_up

* 为什么竞态问题常常线上难复现？
* `-race` 没报错就一定没问题吗？

## Q134

* role: golang
* category: scenario
* difficulty: medium
* tags: 服务拆分, 单体迁移, Go技术栈

### question

团队准备把一个老单体迁移成多个 Go 微服务，但基础设施能力一般。你会如何规划第一阶段迁移，而不是一次性大拆？

### answer_points

* 先选择边界清晰、依赖相对独立的模块试点拆分
* 补齐基础发布、监控、日志和配置能力再扩大范围
* 保持接口兼容，避免核心链路同时大改
* 用双写、旁路或适配层逐步迁移数据和调用关系

### follow_up

* 什么信号说明当前不适合继续拆分？
* 拆分试点成功后你会优先推广哪类服务？

## Q135

* role: golang
* category: scenario
* difficulty: medium
* tags: benchmark, 压测, 优化验证

### question

你做了一轮 Go 服务性能优化，老板问“到底快了多少”。你会如何设计验证方案，让结论更可信？

### answer_points

* 建立优化前后的 benchmark 和压测基线
* 对比 RT、QPS、CPU、内存、alloc/op、错误率等多维指标
* 保持环境、输入数据和流量模型尽量一致
* 结合 pprof 证明热点确实下降，而不是偶然波动

### follow_up

* 为什么只看单次压测结果不够？
* 线上观察期你会继续盯哪些指标？

## Q136

* role: golang
* category: scenario
* difficulty: medium
* tags: 代码结构, 重构, 可维护性

### question

你接手的 Go 服务目录混乱、公共包滥用，导致需求开发经常改一处炸多处。你会如何做一轮低风险重构？

### answer_points

* 先梳理依赖关系和高变更热点模块
* 通过接口隔离、包边界整理和目录分层逐步收敛
* 配合测试补齐和小步提交，避免一次性大改
* 先解决最影响迭代效率的问题，再逐步治理历史包袱

### follow_up

* 为什么低风险重构要先补测试？
* 你会如何说服团队接受这类“非功能性”投入？
