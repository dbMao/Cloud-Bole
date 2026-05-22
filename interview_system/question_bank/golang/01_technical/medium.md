## Q031

* role: golang
* category: technical
* difficulty: medium
* tags: interface, nil, 类型系统

### question

为什么 Go 中会出现“接口不为 nil，但里面的指针值是 nil”的情况？这会带来什么实际问题？

### answer_points

* 接口底层包含动态类型和动态值两个部分
* 当动态类型存在、动态值为 nil 时，接口整体不等于 nil
* 可能导致错误判断失效，比如返回自定义 error 时误判
* 需要统一错误返回方式，避免把 `*MyError(nil)` 包进接口

### follow_up

* 这种问题在 `error` 返回值里最常见的坑是什么？
* 你会如何在代码评审里规避这个问题？

## Q032

* role: golang
* category: technical
* difficulty: medium
* tags: slice, 共享底层数组, 内存

### question

切片共享底层数组会导致哪些常见 bug？你在真实后端代码里怎么规避？

### answer_points

* 子切片修改元素可能影响原切片或其他视图
* `append` 前后是否扩容会导致行为差异，容易引发误判
* 大对象小切片长期引用会造成内存滞留
* 可通过拷贝新切片、限制暴露范围、明确所有权来规避

### follow_up

* 如何安全复制一个切片？
* 什么场景下你会主动做深拷贝？

## Q033

* role: golang
* category: technical
* difficulty: medium
* tags: map, 扩容, 迭代

### question

Go 的 `map` 在遍历和扩容方面有哪些你会提醒团队注意的点？

### answer_points

* 遍历顺序不稳定，不能依赖固定顺序输出
* map 扩容和迁移由运行时完成，性能可能受 key 分布影响
* 并发写会出问题，遍历同时写也有风险
* 对外输出稳定结果时应先提取 key 再排序

### follow_up

* 为什么有些配置下 map 会出现明显性能波动？
* 如果要做高频读写字典，你会怎么设计？

## Q034

* role: golang
* category: technical
* difficulty: medium
* tags: 方法集, 接口实现, 指针接收者

### question

Go 中值接收者和指针接收者的方法集差异是什么？这会如何影响接口实现？

### answer_points

* 值类型的方法集不包含指针接收者方法
* 指针类型的方法集包含值接收者和指针接收者方法
* 接口匹配看方法集是否完整满足
* 在服务端对象较大、需要修改状态或避免复制时常用指针接收者

### follow_up

* 为什么混用值接收者和指针接收者可能影响可读性？
* 你如何为一个 service 类型选择接收者类型？

## Q035

* role: golang
* category: technical
* difficulty: medium
* tags: defer, 命名返回值, 错误处理

### question

`defer` 配合命名返回值时会出现哪些容易踩坑的行为？举一个服务端开发中的例子说明。

### answer_points

* `defer` 能在返回前修改命名返回值
* 参数求值时机和闭包捕获行为不同，容易造成结果偏差
* 可能导致错误被覆盖、日志记录与实际返回不一致
* 常见于事务封装、统一埋点、连接释放逻辑

### follow_up

* 事务函数里如何避免 defer 不小心吞掉原始错误？
* 什么时候不建议依赖命名返回值？

## Q036

* role: golang
* category: technical
* difficulty: medium
* tags: errors, 包装, 错误分类

### question

在 Go 后端项目中，如何设计一套可追踪、可分类、可对外收敛的错误处理方式？

### answer_points

* 底层错误保留原始上下文，逐层包装补充业务信息
* 使用 `errors.Is/As` 判断哨兵错误或特定类型错误
* 对外统一转换为业务错误码，对内保留详细日志
* 区分可重试、参数错误、依赖错误、内部错误等类别

### follow_up

* 业务错误码和 HTTP 状态码应该如何配合？
* 如何防止敏感信息通过错误直接暴露给调用方？

## Q037

* role: golang
* category: technical
* difficulty: medium
* tags: context, 传递规范, 工程实践

### question

在一个 Go 微服务项目里，`context` 的传递规范通常应该怎么定？为什么？

### answer_points

* `context` 应作为函数第一个参数显式传递
* 只保存请求级别元数据，不存可选业务参数
* 不应长期缓存或跨请求复用，避免生命周期混乱
* 超时、取消、traceId 传递需要贯穿数据库、RPC、缓存调用

### follow_up

* 为什么不建议把用户对象整体塞进 context？
* context key 应该如何定义以避免冲突？

## Q038

* role: golang
* category: technical
* difficulty: medium
* tags: channel, 关闭, 并发控制

### question

channel 的关闭语义是什么？在多生产者或多消费者场景下应该如何设计关闭逻辑？

### answer_points

* 关闭 channel 后不能再发送，但仍可继续接收直到数据取尽
* 通常由发送方负责关闭，关闭表示“不会再有新数据”
* 多生产者场景需要统一协调关闭时机，避免重复关闭 panic
* 可结合 `WaitGroup`、专门管理 goroutine 或 `context` 实现退出

### follow_up

* 为什么不能通过接收方随意关闭共享 channel？
* 如何优雅停止一个 worker pool？

## Q039

* role: golang
* category: technical
* difficulty: medium
* tags: select, default, 忙等

### question

`select` 带 `default` 分支为什么容易写出高 CPU 的代码？如何避免？

### answer_points

* 有 `default` 时若其他分支未就绪会立即执行，不会阻塞
* 在循环里反复空转会形成忙等，导致 CPU 飙高
* 可用阻塞等待、定时器、退避策略或事件通知替代
* 线上排查时常表现为无效循环和 goroutine 活跃但无实际吞吐

### follow_up

* 如何定位是哪个 goroutine 在空转？
* `time.After` 和 `Ticker` 在这种场景下怎么选？

## Q040

* role: golang
* category: technical
* difficulty: medium
* tags: RWMutex, 锁竞争, 性能

### question

`sync.RWMutex` 一定比 `Mutex` 性能好吗？你会如何做选择？

### answer_points

* 不一定，取决于读写比例、临界区长度和竞争强度
* 读多写少且读持锁时间短时可能更有优势
* 写锁会阻塞读，极端情况下可能导致整体吞吐下降
* 应通过 benchmark 或 pprof 数据验证，而不是凭感觉替换

### follow_up

* 什么样的场景下 `RWMutex` 反而更慢？
* 你会如何改造高竞争热点锁？

## Q041

* role: golang
* category: technical
* difficulty: medium
* tags: sync.Once, 初始化, 单例

### question

`sync.Once` 的语义是什么？在 Go 服务里适合用来做哪些初始化工作？

### answer_points

* 保证某段逻辑在进程生命周期内只执行一次
* 并发场景下可安全初始化全局资源
* 适合懒加载配置、客户端、正则、字典表等共享对象
* 若初始化失败需要额外设计重试或错误暴露机制

### follow_up

* `Once` 里初始化失败后为什么要谨慎设计？
* 和 `init()` 相比你更倾向什么时候使用 `Once`？

## Q042

* role: golang
* category: technical
* difficulty: medium
* tags: sync.Pool, GC, 性能优化

### question

`sync.Pool` 在 Go 后端中通常怎么用？它能解决什么问题，又有哪些误区？

### answer_points

* 用于缓存短生命周期、可复用对象，降低频繁分配开销
* 常见于 buffer、临时结构体、序列化对象复用
* pool 中对象可能被 GC 清空，不能当稳定缓存使用
* 使用前后要做好重置，避免脏数据串请求

### follow_up

* 哪些对象适合放进 `sync.Pool`？
* 为什么连接、事务对象不适合放进 `sync.Pool`？

## Q043

* role: golang
* category: technical
* difficulty: medium
* tags: sync.Cond, 条件变量, 协调

### question

`sync.Cond` 适合解决什么类型的并发协作问题？相比 channel 有什么取舍？

### answer_points

* 适合多个 goroutine 等待某个共享条件变化
* 可以精细控制唤醒一个或全部等待者
* 在复杂状态机或资源条件等待时比 channel 更直接
* 但使用门槛更高，需要和锁配合并注意条件循环检查

### follow_up

* 为什么 `Wait` 通常要放在 `for` 循环里？
* 你在什么情况下更愿意选 channel？

## Q044

* role: golang
* category: technical
* difficulty: medium
* tags: 竞态条件, race, 并发安全

### question

什么是竞态条件？Go 项目里如何发现和修复竞态问题？

### answer_points

* 多个执行单元并发访问共享数据且至少一个为写，会导致结果不确定
* 可通过 `go test -race` 辅助发现典型数据竞争
* 修复方式包括加锁、消息串行化、不可变数据、拷贝隔离
* 线上还要结合日志、pprof、代码审查识别高风险路径

### follow_up

* `-race` 有哪些限制和成本？
* 哪类竞态最容易在代码评审时漏掉？

## Q045

* role: golang
* category: technical
* difficulty: medium
* tags: 逃逸分析, 内存, 性能

### question

什么是 Go 的逃逸分析？为什么它和服务性能优化相关？

### answer_points

* 编译器判断变量是否必须分配到堆上
* 逃逸到堆会增加 GC 压力和分配开销
* 返回局部变量地址、闭包捕获、大对象传递等可能触发逃逸
* 优化时要结合实际热点，而不是机械追求“零逃逸”

### follow_up

* 如何查看某段代码是否发生逃逸？
* 为什么有些逃逸是合理且值得接受的？

## Q046

* role: golang
* category: technical
* difficulty: medium
* tags: 反射, reflect, 动态处理

### question

反射在 Go 服务端开发中常见于哪些场景？为什么很多团队会限制反射的滥用？

### answer_points

* 常见于 ORM、配置加载、序列化、通用校验、依赖注入框架
* 反射能提升通用性，但会降低类型安全和可读性
* 运行时开销通常高于直接代码，热路径要谨慎
* 滥用会让错误更晚暴露，维护成本更高

### follow_up

* 哪些场景可以用泛型替代反射？
* 如果必须用反射，怎样控制性能影响？

## Q047

* role: golang
* category: technical
* difficulty: medium
* tags: 泛型, 类型参数, 复用

### question

Go 泛型适合解决哪些工程问题？在服务端代码里你会避免哪些不必要的泛型设计？

### answer_points

* 适合抽象重复容器逻辑、通用工具函数和类型安全集合
* 可以减少 `interface{}` 和类型断言带来的样板代码
* 不适合过度抽象业务逻辑，避免读写门槛升高
* 设计时要优先清晰性，再考虑复用收益

### follow_up

* 泛型和接口在复用上如何分工？
* 你会把 DAO 层做成泛型吗？为什么？

## Q048

* role: golang
* category: technical
* difficulty: medium
* tags: JSON, 自定义编解码, 协议设计

### question

什么时候你会为 Go 结构体实现自定义 JSON 编解码逻辑？主要是为了解决什么问题？

### answer_points

* 需要处理非标准时间格式、兼容旧字段、脱敏输出等场景
* 可实现 `MarshalJSON`/`UnmarshalJSON` 控制协议细节
* 能补充校验、默认值和字段转换逻辑
* 但要防止逻辑过重，影响可维护性和性能

### follow_up

* 自定义编解码里如何避免递归调用自己？
* 何时更适合拆 DTO，而不是直接自定义序列化？

## Q049

* role: golang
* category: technical
* difficulty: medium
* tags: HTTP, 超时, Server配置

### question

Go 的 `http.Server` 中常见的超时配置有哪些？为什么线上服务不能只靠默认值？

### answer_points

* 常见有 `ReadTimeout`、`ReadHeaderTimeout`、`WriteTimeout`、`IdleTimeout`
* 默认值往往不足以抵御慢连接和异常客户端
* 合理超时能保护线程资源、连接数和下游稳定性
* 需要结合反向代理、网关和接口 SLA 统一规划

### follow_up

* `ReadHeaderTimeout` 在防御哪类问题上特别有用？
* 长连接或流式响应场景下超时该怎么设计？

## Q050

* role: golang
* category: technical
* difficulty: medium
* tags: gRPC, HTTP2, 服务通信

### question

gRPC 在 Go 微服务中有什么典型优势？它相比普通 HTTP JSON 接口的主要取舍是什么？

### answer_points

* 基于 HTTP/2 和 protobuf，序列化效率高、协议更严格
* 支持双向流、代码生成和多语言协作
* 更适合服务间内部通信，不一定适合作为开放接口
* 需要额外处理网关转换、调试门槛和兼容性演进

### follow_up

* protobuf 字段演进时要注意哪些兼容规则？
* 什么时候内部服务仍然会选择 HTTP JSON？

## Q051

* role: golang
* category: technical
* difficulty: medium
* tags: RPC, 连接复用, 资源管理

### question

为什么 Go 服务访问下游 RPC 时通常要做连接复用？如果每次请求都新建连接会有什么后果？

### answer_points

* 新建连接涉及握手、认证、TLS 和内核资源开销
* 高频建连会增加延迟并放大 CPU、端口和 FD 消耗
* 连接池或长连接可提升吞吐并降低抖动
* 还需要配合健康检查、超时和重连策略管理连接生命周期

### follow_up

* 长连接场景下如何处理连接失效？
* 连接池配置不合理会引出哪些问题？

## Q052

* role: golang
* category: technical
* difficulty: medium
* tags: 数据库, prepared statement, 性能

### question

在 Go 中访问数据库时，预编译语句和参数化查询除了防止注入，还有哪些实际价值？

### answer_points

* 可减少重复 SQL 解析和编译成本
* 有助于稳定执行计划和提升高频查询效率
* 参数化查询让业务代码更清晰，减少字符串拼接错误
* 仍需结合连接池、索引和事务范围整体优化

### follow_up

* 为什么 SQL 性能问题不能只在 Go 层解决？
* 批量写入时你会如何设计参数和事务策略？

## Q053

* role: golang
* category: technical
* difficulty: medium
* tags: Redis, 缓存一致性, 回源

### question

Go 服务设计缓存时，如何理解“缓存一致性不是绝对实时一致”？常见策略有哪些？

### answer_points

* 缓存和数据库天然存在短暂不一致窗口
* 常见策略有旁路缓存、失效更新、延迟双删、消息通知
* 关键在于控制不一致时间和业务影响范围
* 需要结合幂等、重试和监控评估可接受性

### follow_up

* 什么业务可以接受最终一致，什么不行？
* 缓存删除失败时你会怎么补偿？

## Q054

* role: golang
* category: technical
* difficulty: medium
* tags: MQ, 幂等, 重试

### question

Go 消费消息队列时，为什么“至少一次投递”会要求消费逻辑具备幂等性？

### answer_points

* 网络抖动、确认失败、消费者重启都可能导致重复投递
* 幂等能避免重复扣款、重复发券、重复状态变更
* 常用幂等键、去重表、状态机校验控制重复执行
* 消费重试和死信策略要和幂等方案一起设计

### follow_up

* 如何选择幂等键的粒度？
* 消费顺序和幂等设计之间有什么关系？

## Q055

* role: golang
* category: technical
* difficulty: medium
* tags: 限流, 中间件, 稳定性

### question

Go 服务里做限流时，令牌桶和漏桶的核心差别是什么？通常如何落地到 HTTP 或 RPC 服务？

### answer_points

* 令牌桶允许一定突发流量，漏桶更强调平滑输出
* 限流可以部署在网关、服务入口或关键下游调用前
* 需要定义维度，如全局、接口、租户、用户、实例级别
* 超限后的返回码、降级文案和监控告警要一并设计

### follow_up

* 什么场景更适合本地限流，什么场景要做分布式限流？
* 限流阈值应该如何确定？

## Q056

* role: golang
* category: technical
* difficulty: medium
* tags: 熔断, 重试, 超时

### question

超时、重试、熔断这三种机制在 Go 服务治理里分别解决什么问题？为什么要配套设计？

### answer_points

* 超时限制单次调用等待时间，避免资源长期占用
* 重试用于处理瞬时失败，但会放大流量和延迟
* 熔断在依赖持续异常时快速失败，防止雪崩扩散
* 三者需要统一预算和策略，避免相互叠加造成更大压力

### follow_up

* 为什么不能对所有错误都直接重试？
* 超时预算通常怎样沿调用链拆分？

## Q057

* role: golang
* category: technical
* difficulty: medium
* tags: 配置管理, 热更新, 工程实践

### question

Go 服务做配置管理时，为什么要区分启动配置和运行时动态配置？

### answer_points

* 启动配置决定依赖地址、端口、密钥等关键初始化参数
* 动态配置适合灰度开关、限流阈值、降级策略等可在线调整项
* 混用会导致重启成本高或热更新风险大
* 需要定义配置来源、校验、变更审计和回滚机制

### follow_up

* 热更新配置时如何避免瞬时不一致？
* 哪些配置你会坚持只允许重启生效？

## Q058

* role: golang
* category: technical
* difficulty: medium
* tags: 监控, 指标, 可观测性

### question

为一个 Go HTTP 服务设计基础监控指标时，你会优先关注哪些指标，为什么？

### answer_points

* 流量类：QPS、并发数、请求大小
* 质量类：成功率、错误码分布、超时率
* 延迟类：P50/P95/P99 RT，观察尾延迟
* 资源类：CPU、内存、goroutine、GC、连接池、下游依赖指标

### follow_up

* 为什么只看平均 RT 容易误判？
* 业务指标和技术指标应如何结合？

## Q059

* role: golang
* category: technical
* difficulty: medium
* tags: 链路追踪, trace, 微服务

### question

链路追踪在 Go 微服务里主要解决什么问题？它和普通日志相比补足了什么能力？

### answer_points

* 把一次请求跨服务调用串成完整链路
* 能看到每个 span 的耗时、调用顺序和错误位置
* 更适合定位分布式场景下的慢点和异常传播
* 和结构化日志结合后，能同时获得上下文与细节

### follow_up

* traceId 一般如何透传？
* 为什么 trace 不能完全替代日志？

## Q060

* role: golang
* category: technical
* difficulty: medium
* tags: benchmark, pprof, 性能分析

### question

Go 中 benchmark 和 pprof 分别适合解决什么问题？二者如何配合做性能优化？

### answer_points

* benchmark 用于量化函数或模块在特定输入下的性能表现
* pprof 用于定位 CPU、内存、锁、阻塞等热点来源
* benchmark 负责“证明变快了”，pprof 负责“找到慢在哪里”
* 优化应先测量基线，再改动，再复测验证收益

### follow_up

* 为什么只靠肉眼读代码很难做准性能优化？
* benchmark 设计时如何避免测到无关因素？

## Q061

* role: golang
* category: technical
* difficulty: medium
* tags: 工程结构, 分层, 可维护性

### question

一个中型 Go 后端项目的目录结构通常如何分层，才能兼顾可维护性和业务迭代？

### answer_points

* 入口层负责启动、配置、路由、依赖装配
* 业务层承载用例逻辑，避免直接依赖传输协议细节
* 基础设施层封装数据库、缓存、MQ、外部客户端
* 公共包要克制，避免“utils 黑洞”和跨层乱引用

### follow_up

* 你如何避免 package 之间形成循环依赖？
* 什么时候按领域拆分比按技术层拆分更合适？

## Q062

* role: golang
* category: technical
* difficulty: medium
* tags: 优雅退出, 信号处理, 资源释放

### question

Go 服务为什么需要优雅退出？实现时通常要协调哪些资源和步骤？

### answer_points

* 避免进程被直接杀掉时丢请求、丢任务、丢日志
* 需要停止接收新流量，等待在途请求完成
* 要通知后台 goroutine、消费者、定时任务尽快退出
* 同时关闭连接池、刷新缓冲日志、结束 trace 和清理资源

### follow_up

* K8s 场景下优雅退出要配合哪些配置？
* 什么情况下你会设置退出超时兜底？
