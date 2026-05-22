## Q001

* role: golang
* category: technical
* difficulty: easy
* tags: Go基础, 变量, 零值

### question

Go 语言里变量的零值是什么概念？在后端开发里为什么要特别注意零值带来的影响？

### answer_points

* 未显式初始化的变量会自动获得类型对应的零值
* 数值是 0，布尔是 false，字符串是空串，指针/切片/map/channel/interface 是 nil
* 零值能减少未初始化错误，但也可能掩盖业务字段未赋值的问题
* 接口入参、配置项、数据库字段映射时要区分零值和“未传值”

### follow_up

* `nil slice` 和空切片在使用上有什么差异？
* 你会如何在配置加载时避免零值误用？

## Q002

* role: golang
* category: technical
* difficulty: easy
* tags: 常量, iota, 枚举

### question

`const` 和 `iota` 在 Go 中通常怎么用？适合解决哪些后端工程里的问题？

### answer_points

* `const` 用于定义编译期常量，不能在运行时修改
* `iota` 常用于定义一组递增枚举值
* 适合状态码、日志级别、任务类型、权限标识等场景
* 需要配合注释或字符串映射提升可读性

### follow_up

* 什么时候你不会用 `iota` 定义业务状态？
* 如何把枚举值安全地输出到日志和接口响应中？

## Q003

* role: golang
* category: technical
* difficulty: easy
* tags: 指针, 值传递, 参数传递

### question

Go 里函数参数传递是值传递还是引用传递？这和指针有什么关系？

### answer_points

* Go 统一是值传递，传入的是实参的副本
* 如果副本里保存的是地址，表现上会像“引用”
* 传结构体会复制字段，传指针能修改原对象
* 后端代码里要根据数据大小、可变性和并发安全来选择传值还是传指针

### follow_up

* 为什么切片作为参数时修改元素会影响原数据？
* 什么时候传指针反而会带来问题？

## Q004

* role: golang
* category: technical
* difficulty: easy
* tags: struct, method, 组合

### question

Go 中 `struct` 和方法通常如何组织？为什么 Go 更强调组合而不是继承？

### answer_points

* `struct` 用来组织数据，方法绑定在类型上实现行为
* Go 没有传统类继承，常通过嵌入组合复用能力
* 组合能降低层级耦合，便于拆分服务端模块职责
* 在工程里更适合把日志、配置、DAO、客户端等能力组合进业务对象

### follow_up

* 嵌入字段的方法提升规则是什么？
* 组合和接口搭配时有哪些好处？

## Q005

* role: golang
* category: technical
* difficulty: easy
* tags: interface, 多态, 解耦

### question

Go 的 `interface` 有什么作用？在服务端开发里常见的使用方式有哪些？

### answer_points

* 接口定义行为集合，实现类型不需要显式声明
* 用于依赖抽象、便于测试替身、隔离外部组件
* 常见于存储层、消息队列客户端、支付/鉴权适配层
* 接口要小而稳定，避免为抽象而抽象

### follow_up

* 为什么很多 Go 项目会把接口定义在使用方而不是实现方？
* 空接口和具体接口的使用边界是什么？

## Q006

* role: golang
* category: technical
* difficulty: easy
* tags: slice, 底层, 扩容

### question

请解释一下 Go 中切片 `slice` 的基本结构，以及它为什么在后端代码里非常常见。

### answer_points

* 切片底层包含指针、长度、容量三个部分
* 它是对底层数组的一个描述，不是数组本身
* 支持动态扩容，适合处理请求列表、批量结果、消息集合
* 多个切片可能共享同一底层数组，需要注意修改影响和并发安全

### follow_up

* `append` 什么时候会触发底层数组重分配？
* 切片截取后为什么可能导致内存无法及时释放？

## Q007

* role: golang
* category: technical
* difficulty: easy
* tags: map, 哈希表, 并发安全

### question

Go 的 `map` 有哪些使用注意点？为什么说它默认不是并发安全的？

### answer_points

* `map` 是哈希表结构，查找和插入通常效率较高
* 未初始化的 `map` 为 nil，读可以，写会 panic
* 多 goroutine 并发读写同一个 map 可能触发数据竞争甚至运行时报错
* 需要加锁、分片、`sync.Map` 或单线程串行化处理

### follow_up

* 什么场景适合用 `sync.Map`？
* 如何避免热 key 导致单锁竞争？

## Q008

* role: golang
* category: technical
* difficulty: easy
* tags: string, 字节, 编码

### question

Go 的字符串为什么是只读的？这对处理中文、日志和 HTTP 参数有什么影响？

### answer_points

* `string` 本质是只读字节序列，不能原地修改
* Go 字符串通常按 UTF-8 编码处理，但下标访问拿到的是字节
* 处理中文时要区分字节长度和 rune 数量
* 做日志截断、签名、参数校验时要注意编码和多字节字符问题

### follow_up

* 如何安全地遍历包含中文的字符串？
* `[]byte` 和 `string` 互转有哪些开销？

## Q009

* role: golang
* category: technical
* difficulty: easy
* tags: make, new, 内存分配

### question

`make` 和 `new` 的区别是什么？在写 Go 服务时分别常用在哪些地方？

### answer_points

* `new` 分配零值内存并返回指针
* `make` 用于初始化切片、map、channel 这三类内建引用类型
* `make` 返回的是类型本身，不是指针
* 后端代码里常用 `make` 创建缓冲 channel、请求切片、缓存 map

### follow_up

* 为什么 `new(map[string]int)` 通常没法直接拿来写入？
* `make([]T, 0, n)` 的意义是什么？

## Q010

* role: golang
* category: technical
* difficulty: easy
* tags: defer, 资源释放, 错误处理

### question

`defer` 的执行时机是什么？在服务端代码里最常见的用途有哪些？

### answer_points

* `defer` 会在当前函数返回前按后进先出顺序执行
* 常用于关闭文件、释放锁、归还连接、结束 trace span
* 可以简化异常路径下的清理逻辑
* 热路径里过多 `defer` 也要关注性能影响

### follow_up

* `defer` 参数求值发生在什么时候？
* 在循环里使用 `defer` 为什么要谨慎？

## Q011

* role: golang
* category: technical
* difficulty: easy
* tags: panic, recover, 异常处理

### question

Go 中 `panic` 和 `recover` 应该如何理解？后端服务里什么时候可以用，什么时候不建议用？

### answer_points

* `panic` 用于不可恢复的严重错误，会中断正常流程
* `recover` 只能在 `defer` 中捕获 panic
* 框架层常用于兜底，防止单个请求导致进程崩溃
* 业务层常规错误应优先返回 `error`，不要滥用 panic

### follow_up

* HTTP 中间件里如何统一 recover？
* goroutine 内 panic 为什么可能不会被主流程感知？

## Q012

* role: golang
* category: technical
* difficulty: easy
* tags: error, 错误处理, 包装

### question

Go 为什么强调显式返回 `error`？这种方式对后端工程有什么好处？

### answer_points

* 错误作为返回值，调用方必须明确处理
* 控制流更直接，便于定位失败点
* 适合链路上逐层包装上下文，形成可读错误栈
* 有利于把业务错误、系统错误、重试错误分层管理

### follow_up

* `errors.Is` 和 `errors.As` 的适用场景是什么？
* 如何设计对外暴露和对内记录的错误信息？

## Q013

* role: golang
* category: technical
* difficulty: easy
* tags: goroutine, 并发, 轻量线程

### question

什么是 goroutine？它和操作系统线程相比有什么特点？

### answer_points

* goroutine 是 Go 运行时管理的轻量级并发执行单元
* 初始栈小，创建成本通常比线程低
* 由运行时调度到多个线程上执行
* 适合大量网络请求、异步任务、批处理并发等后端场景

### follow_up

* goroutine 开太多会带来哪些问题？
* 为什么 I/O 密集型场景很适合 goroutine？

## Q014

* role: golang
* category: technical
* difficulty: easy
* tags: channel, 通信, 并发模型

### question

channel 在 Go 中的核心用途是什么？它与共享内存加锁相比有什么思路差异？

### answer_points

* channel 用于 goroutine 之间传递数据和同步事件
* 强调通过通信来共享数据，而不是直接共享可变状态
* 可以天然表达生产者消费者、任务分发、结果汇聚
* 但复杂场景仍需结合锁、context 和限流控制

### follow_up

* 无缓冲 channel 和有缓冲 channel 有什么区别？
* 什么时候用 channel 反而不如直接加锁简单？

## Q015

* role: golang
* category: technical
* difficulty: easy
* tags: select, channel, 超时控制

### question

`select` 语句在 Go 并发中解决了什么问题？常见使用场景有哪些？

### answer_points

* `select` 可同时等待多个 channel 操作
* 适合处理超时、取消、多路结果竞争
* 常用于请求超时控制、worker 退出、心跳检测
* 分支选择是随机公平近似，不应依赖固定顺序

### follow_up

* `default` 分支会带来什么影响？
* 如何用 `select` 配合 `context.Done()` 做取消？

## Q016

* role: golang
* category: technical
* difficulty: easy
* tags: Mutex, sync, 并发安全

### question

`sync.Mutex` 适合解决什么问题？使用时有哪些基本注意事项？

### answer_points

* 保护共享可变数据，避免并发读写竞态
* 临界区要尽量小，减少锁持有时间
* 加锁和解锁要成对出现，常配合 `defer Unlock()`
* 不要复制已经使用过的互斥锁对象

### follow_up

* 什么情况下应该考虑 `RWMutex`？
* 如果锁竞争严重，你会先看哪些指标？

## Q017

* role: golang
* category: technical
* difficulty: easy
* tags: WaitGroup, goroutine, 协调

### question

`sync.WaitGroup` 的作用是什么？在批量并发请求场景中通常怎么用？

### answer_points

* 用于等待一组 goroutine 执行完成
* 启动 goroutine 前调用 `Add`，结束时调用 `Done`
* 主流程调用 `Wait` 阻塞直到计数归零
* 常用于批量 RPC、并行查询、任务分片处理

### follow_up

* 为什么 `Add` 和 goroutine 启动顺序要小心？
* `WaitGroup` 能不能用来做错误传播？

## Q018

* role: golang
* category: technical
* difficulty: easy
* tags: context, 超时, 取消

### question

Go 里的 `context.Context` 主要解决什么问题？在 HTTP 服务里为什么几乎必须传递它？

### answer_points

* 用于跨函数传递取消信号、截止时间和请求级元数据
* 能在请求超时、客户端断开、服务关闭时及时停止下游操作
* 有助于避免 goroutine 泄漏和无效资源占用
* 数据库、RPC、缓存等下游调用都应尽量接收 context

### follow_up

* 为什么不建议把 context 存到 struct 字段里长期持有？
* `WithTimeout` 和 `WithCancel` 有什么区别？

## Q019

* role: golang
* category: technical
* difficulty: easy
* tags: JSON, 编解码, 标签

### question

Go 中使用 `encoding/json` 做结构体编解码时，需要注意哪些基础点？

### answer_points

* 只有导出字段才能被默认编解码
* 通过 `json` tag 控制字段名、忽略和 `omitempty`
* 数字、时间、嵌套对象要注意类型匹配
* 接口对外协议要关注兼容性和字段变更风险

### follow_up

* `omitempty` 在数值字段上可能带来什么歧义？
* 遇到动态 JSON 结构时你会怎么处理？

## Q020

* role: golang
* category: technical
* difficulty: easy
* tags: net/http, Handler, HTTP服务

### question

用 Go 标准库 `net/http` 开发一个基础 HTTP 服务，核心会涉及哪些对象？

### answer_points

* 通过 `http.Handler` 或 `HandlerFunc` 处理请求
* `http.Request` 提供方法、头、参数、Body 等请求信息
* `http.ResponseWriter` 用于写状态码、响应头和响应体
* `http.Server` 负责监听、超时、优雅关闭等服务级配置

### follow_up

* 为什么服务端要显式设置读写超时？
* 中间件通常是怎么在 `net/http` 中实现的？

## Q021

* role: golang
* category: technical
* difficulty: easy
* tags: 中间件, HTTP, 工程实践

### question

HTTP 中间件在 Go 服务中通常承担哪些职责？为什么它是常见的工程组织方式？

### answer_points

* 可复用横切逻辑，如日志、鉴权、限流、recover、trace
* 让业务处理函数更聚焦核心逻辑
* 通过链式组合统一入口治理能力
* 便于在多个服务间复用一致的接入规范

### follow_up

* 中间件顺序为什么会影响最终行为？
* 哪些逻辑不适合放进通用中间件？

## Q022

* role: golang
* category: technical
* difficulty: easy
* tags: 数据库, 连接池, sql.DB

### question

Go 标准库里的 `database/sql` 为什么说 `sql.DB` 不是一个单纯的连接？

### answer_points

* `sql.DB` 本质上是数据库连接池管理器
* 会复用底层连接，负责并发安全和生命周期管理
* 需要配置最大打开数、最大空闲数、连接存活时间
* 不应在每次请求里频繁创建和关闭 `sql.DB`

### follow_up

* 连接池参数配置不当会出现哪些线上问题？
* 为什么事务要基于 `Tx` 而不是直接用 `DB`？

## Q023

* role: golang
* category: technical
* difficulty: easy
* tags: 事务, 数据一致性, 数据库

### question

数据库事务在 Go 后端里一般用来解决什么问题？使用时有哪些基础原则？

### answer_points

* 用于保证一组操作的原子性和一致性
* 事务范围应尽量小，避免长事务占用连接
* 失败时要回滚，成功时再提交
* 不要在事务里做耗时网络调用，避免放大锁等待

### follow_up

* 如何处理事务提交成功但后续操作失败的问题？
* 什么时候需要幂等而不是单纯依赖事务？

## Q024

* role: golang
* category: technical
* difficulty: easy
* tags: Redis, 缓存, 工程实践

### question

在 Go 服务里接入 Redis 最基础的用途有哪些？常见风险点是什么？

### answer_points

* 可用于缓存热点数据、分布式锁、计数器、会话存储
* 需要设置合理过期时间，避免脏数据长期存在
* 要处理缓存穿透、击穿、雪崩等问题
* 网络超时和序列化失败也要纳入错误处理

### follow_up

* 什么场景不适合直接把 Redis 当主存储？
* 如何设计一个简单的缓存回源流程？

## Q025

* role: golang
* category: technical
* difficulty: easy
* tags: 消息队列, 异步, 解耦

### question

Go 后端为什么经常会接入消息队列？它解决了哪些常见问题？

### answer_points

* 实现异步处理，降低主链路响应时间
* 在服务间做削峰填谷和系统解耦
* 便于任务重试、延迟处理和事件驱动
* 仍需考虑消息丢失、重复消费和顺序性问题

### follow_up

* 消费端如何做幂等处理？
* 什么时候同步调用比发消息更合适？

## Q026

* role: golang
* category: technical
* difficulty: easy
* tags: 微服务, RPC, 服务拆分

### question

微服务架构对 Go 后端开发意味着什么？和单体服务相比主要差异有哪些？

### answer_points

* 服务按业务能力拆分，独立部署和扩缩容
* 服务间通过 HTTP 或 RPC 通信
* 带来团队协作和技术自治，也引入调用链复杂度
* 需要额外关注注册发现、配置、监控、容错和版本兼容

### follow_up

* 什么情况下不应该过早拆微服务？
* Go 为什么常被用于微服务开发？

## Q027

* role: golang
* category: technical
* difficulty: easy
* tags: 日志, 可观测性, 调试

### question

为什么线上 Go 服务必须有结构化日志？相比随手 `fmt.Println` 有什么提升？

### answer_points

* 结构化日志便于机器检索、聚合和告警分析
* 能稳定记录 traceId、用户ID、请求路径、错误码等字段
* 更适合 ELK、Loki 等日志平台做过滤和统计
* 有助于跨服务排查问题，而不是依赖人工阅读文本

### follow_up

* 哪些字段适合统一打在每条请求日志里？
* 如何避免日志过量影响性能和成本？

## Q028

* role: golang
* category: technical
* difficulty: easy
* tags: 单元测试, testing, 工程质量

### question

Go 里的单元测试通常怎么写？为什么后端团队需要持续补测试？

### answer_points

* 使用 `testing` 包编写 `TestXxx` 函数
* 通过表驱动测试覆盖多组输入输出
* 可以降低重构风险，帮助快速验证边界行为
* 对核心业务逻辑、工具函数和协议转换尤其重要

### follow_up

* 什么样的逻辑更适合做表驱动测试？
* 单元测试和集成测试的边界怎么划分？

## Q029

* role: golang
* category: technical
* difficulty: easy
* tags: GoModules, 依赖管理, 工程结构

### question

Go Modules 解决了什么问题？在团队协作里有哪些直接价值？

### answer_points

* 统一管理项目依赖和版本
* 通过 `go.mod` 和 `go.sum` 保证依赖可复现
* 支持最小版本选择，减少环境差异问题
* 有助于 CI、多人协作和服务独立发布

### follow_up

* `go mod tidy` 一般在什么时候执行？
* 私有仓库依赖要注意哪些配置？

## Q030

* role: golang
* category: technical
* difficulty: easy
* tags: Docker, K8s, 云原生

### question

作为 Go 后端工程师，为什么需要具备 Docker 和 Kubernetes 的基础认知？

### answer_points

* Go 服务通常以容器方式交付和部署
* 需要理解镜像构建、启动参数、环境变量和健康检查
* K8s 会影响服务发现、资源限制、滚动发布和故障恢复
* 这些认知有助于定位“代码没问题但线上表现异常”的问题

### follow_up

* Go 服务做容器化时为什么常用多阶段构建？
* 资源限制配置不合理会如何影响 Go 运行时？
