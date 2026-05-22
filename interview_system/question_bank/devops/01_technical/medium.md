## Q031

* role: devops
* category: technical
* difficulty: medium
* tags: CI/CD, 流水线设计, 构建测试, 工程化

### question

设计一条标准 CI 流水线时，你通常会拆成哪些阶段，为什么

### answer_points

* 代码校验与依赖准备要尽早失败
* 构建测试扫描应分层执行
* 制品发布要与环境部署解耦
* 每阶段都应产出清晰结果和日志

### follow_up

* 哪些阶段适合并行
* 你会如何定义失败即停止的关卡

## Q032

* role: devops
* category: technical
* difficulty: medium
* tags: Git, 分支策略, 发布治理, 协作

### question

主干开发和 Git Flow 各适合什么团队场景

### answer_points

* 主干开发强调小步快跑和频繁集成
* Git Flow 适合版本维护较重场景
* 选择要看团队节奏和发布复杂度
* 关键是配套规则而不是分支名本身

### follow_up

* 如果团队冲突很多你会怎么选
* 分支策略落地失败常见原因是什么

## Q033

* role: devops
* category: technical
* difficulty: medium
* tags: Jenkins, 流水线治理, 复用, 平台化

### question

Jenkins Shared Library 能解决哪些流水线治理问题

### answer_points

* 抽取共用步骤减少重复脚本
* 统一最佳实践和安全控制
* 便于升级流水线能力
* 还能降低业务线维护成本

### follow_up

* 哪些逻辑适合放共享库
* 共享库如何做版本管理

## Q034

* role: devops
* category: technical
* difficulty: medium
* tags: GitHub Actions, 流水线优化, 并行, 缓存

### question

GitHub Actions 中 matrix 和 cache 常用于哪些优化场景

### answer_points

* matrix 用于多版本多平台并行验证
* cache 减少依赖重复下载
* 两者能缩短反馈时间
* 要避免缓存污染和无效并行

### follow_up

* 缓存 key 如何设计更稳妥
* 哪些任务不适合做 matrix

## Q035

* role: devops
* category: technical
* difficulty: medium
* tags: 制品管理, 版本管理, 可追溯, 发布

### question

制品版本号为什么要兼顾唯一性、可读性和可追溯性

### answer_points

* 版本号应能唯一定位一次构建
* 最好能关联分支提交和构建号
* 便于回滚审计和灰度比较
* 还要避免人为手工改版本

### follow_up

* 你更倾向语义化版本还是构建号
* 如何定位线上版本对应源码

## Q036

* role: devops
* category: technical
* difficulty: medium
* tags: 回滚, 发布治理, 自动化, 风险控制

### question

你如何理解流水线中的自动回滚和人工回滚边界

### answer_points

* 自动回滚适合有明确健康门禁的场景
* 人工回滚适合复杂依赖或数据变更场景
* 核心是先定义触发条件和回滚路径
* 避免回滚本身成为二次故障

### follow_up

* 哪些指标可作为自动回滚条件
* 回滚为什么需要预演

## Q037

* role: devops
* category: technical
* difficulty: medium
* tags: CI/CD, 质量门禁, 测试, 治理

### question

质量门禁在 CI/CD 中通常包含哪些内容

### answer_points

* 至少覆盖编译通过和单元测试
* 可加入代码扫描制品扫描和覆盖率
* 关键分支和生产发布门禁应更严格
* 规则要可执行而不是只停留在文档

### follow_up

* 门禁过多会带来什么问题
* 如何减少只为过门禁而修流程的现象

## Q038

* role: devops
* category: technical
* difficulty: medium
* tags: Docker, 镜像优化, 构建效率, 发布

### question

为什么容器镜像过大，会明显拖慢交付效率

### answer_points

* 构建传输拉取时间都会变长
* 节点缓存命中率下降
* 发布窗口和回滚时间都会被放大
* 还可能增加安全扫描成本

### follow_up

* 你会先从哪些层面瘦身镜像
* 镜像过大是否一定意味着 Dockerfile 有问题

## Q039

* role: devops
* category: technical
* difficulty: medium
* tags: Docker, 多阶段构建, 安全, 构建优化

### question

多阶段构建适合解决哪些问题

### answer_points

* 将编译环境和运行环境分离
* 减少最终镜像体积与攻击面
* 让 Dockerfile 更适合标准化
* 有利于缓存和依赖治理

### follow_up

* 哪些产物适合在 builder 阶段生成
* 多阶段构建有哪些常见误区

## Q040

* role: devops
* category: technical
* difficulty: medium
* tags: Docker, 容器网络, 服务发现, 云原生

### question

在容器环境里，你如何理解容器网络和服务发现的关系

### answer_points

* 容器网络负责实例间可达性
* 服务发现负责按稳定名称访问实例
* 两者共同支撑动态调度环境
* 需要避免依赖固定 IP 的老习惯

### follow_up

* K8s 为什么强调通过 Service 访问
* 跨命名空间访问要注意什么

## Q041

* role: devops
* category: technical
* difficulty: medium
* tags: Kubernetes, 滚动更新, 发布策略, 可用性

### question

Kubernetes 滚动更新的 maxUnavailable 和 maxSurge 会如何影响发布

### answer_points

* maxUnavailable 决定更新时可减少的实例数
* maxSurge 决定额外拉起的新实例数
* 两者共同影响速度和容量
* 配置要考虑启动时间与资源余量

### follow_up

* 如果资源紧张如何权衡这两个参数
* 为什么有时滚动更新比想象中慢

## Q042

* role: devops
* category: technical
* difficulty: medium
* tags: Kubernetes, 资源管理, 调度, 稳定性

### question

requests 和 limits 为什么会影响调度与稳定性

### answer_points

* requests 影响调度器预留资源
* limits 约束运行时资源上限
* 配置不合理会导致抢占或 OOM
* 也是容量评估的重要输入

### follow_up

* QoS 分类和它们有什么关系
* 只配 limits 不配 requests 有什么风险

## Q043

* role: devops
* category: technical
* difficulty: medium
* tags: Kubernetes, HPA, 自动扩缩容, 稳定性

### question

HPA 生效依赖哪些前提，为什么它不等于万能扩容

### answer_points

* 需要有可用指标源和正确 requests
* 扩容有采样周期和启动耗时
* 无法解决代码瓶颈或下游限流
* 还要结合容量上限和冷启动成本

### follow_up

* CPU 不是好指标时怎么办
* HPA 和定时扩容如何配合

## Q044

* role: devops
* category: technical
* difficulty: medium
* tags: Kubernetes, PDB, 高可用, 变更治理

### question

PodDisruptionBudget 在生产集群中有什么价值

### answer_points

* 限制主动中断时可同时影响的副本数
* 降低节点维护和升级带来的风险
* 保护有状态或关键服务可用性
* 需要和副本数及探针一起设计

### follow_up

* PDB 是否能防住所有故障
* 单副本服务配置 PDB 有什么局限

## Q045

* role: devops
* category: technical
* difficulty: medium
* tags: Helm, 模板管理, 配置复用, 发布

### question

Helm Chart 中 values、template、release 三者如何配合

### answer_points

* template 定义资源模板
* values 提供可变配置输入
* release 代表一次安装或升级记录
* 组合后能支持多环境复用与回滚

### follow_up

* 什么内容不适合暴露成 values
* Helm 回滚依赖哪些前提

## Q046

* role: devops
* category: technical
* difficulty: medium
* tags: Kustomize, 配置管理, 多环境, Kubernetes

### question

Kustomize 更适合解决哪类多环境配置问题

### answer_points

* 基于原始 YAML 叠加差异配置
* 避免复制多份几乎相同文件
* 适合与 Git 管理结合
* 对简单环境差异治理很直接

### follow_up

* Kustomize 和 Helm 该怎么选
* overlay 设计混乱会带来什么问题

## Q047

* role: devops
* category: technical
* difficulty: medium
* tags: 密钥管理, CI/CD, 安全治理, 自动化

### question

在 CI/CD 中管理密钥时，哪些原则最重要

### answer_points

* 敏感信息不落仓库明文
* 按最小权限发放和隔离使用
* 支持轮换审计和过期策略
* 日志与报错不能泄露密钥内容

### follow_up

* 你倾向用什么方式注入密钥
* 如何降低运维手工保管密钥的风险

## Q048

* role: devops
* category: technical
* difficulty: medium
* tags: 配置管理, 环境一致性, 发布治理, 自动化

### question

你会如何治理开发、测试、生产环境配置长期不一致的问题

### answer_points

* 配置来源要统一并版本化
* 环境差异只保留必要部分
* 变更通过流水线发布而非手改
* 定期做比对和漂移检查

### follow_up

* 哪些配置必须显式区分环境
* 配置漂移如何被及时发现

## Q049

* role: devops
* category: technical
* difficulty: medium
* tags: Nginx, 负载均衡, 健康检查, 发布治理

### question

Nginx 上游健康检查和负载均衡策略为什么会影响发布质量

### answer_points

* 健康检查决定异常实例摘除速度
* 负载均衡策略影响流量分布
* 配置不当会让问题实例持续接流量
* 发布时应关注连接复用与摘除延迟

### follow_up

* 常见健康检查方式有哪些
* 发布期间为什么要关注长连接行为

## Q050

* role: devops
* category: technical
* difficulty: medium
* tags: HTTP, Nginx, 性能优化, 网络

### question

HTTP Keep-Alive 为什么会影响入口层吞吐和延迟

### answer_points

* 复用连接可减少握手开销
* 能提升代理层吞吐和响应延迟
* 但过长连接也会占用资源
* 参数应结合流量模型调优

### follow_up

* 在高并发下你会关注哪些连接指标
* Keep-Alive 和后端超时如何协同

## Q051

* role: devops
* category: technical
* difficulty: medium
* tags: HTTPS, 证书管理, 自动化, 发布治理

### question

TLS 证书轮换自动化时，通常要考虑哪些环节

### answer_points

* 证书申请续期和部署要自动化
* 要验证链路兼容和生效范围
* 轮换过程要避免中断服务
* 还要保留审计与到期告警

### follow_up

* 双证书切换适合什么场景
* 证书更新后为什么还可能访问异常

## Q052

* role: devops
* category: technical
* difficulty: medium
* tags: Prometheus, 指标治理, 标签, 监控

### question

Prometheus 标签设计为什么要关注基数问题

### answer_points

* 高基数会带来存储和查询压力
* 错误标签会放大告警和看板复杂度
* 标签应服务于聚合维度而非记录所有细节
* 需要建立埋点规范

### follow_up

* 哪些标签最容易失控
* 如何治理已有高基数指标

## Q053

* role: devops
* category: technical
* difficulty: medium
* tags: Alertmanager, 告警治理, 路由, 可观测性

### question

Alertmanager 的路由、分组、静默各解决什么问题

### answer_points

* 路由决定告警发给谁
* 分组减少同类告警风暴
* 静默用于计划性变更期间降噪
* 三者一起提升告警可操作性

### follow_up

* 静默为什么不能替代规则优化
* 升级值班后路由如何设计

## Q054

* role: devops
* category: technical
* difficulty: medium
* tags: 日志系统, 日志采集, Kubernetes, 可观测性

### question

日志采集用 Sidecar 和 DaemonSet 各有什么优缺点

### answer_points

* Sidecar 隔离性强但资源开销大
* DaemonSet 统一采集更易运维
* 选择取决于日志格式和隔离需求
* 还要考虑多行日志和 stdout 规范

### follow_up

* 什么情况下必须用 Sidecar
* 日志采集失败会如何影响排障

## Q055

* role: devops
* category: technical
* difficulty: medium
* tags: 日志系统, Loki, ELK, 平台选型

### question

Loki 和 ELK 在日志平台建设上通常如何取舍

### answer_points

* ELK 检索能力强生态成熟
* Loki 更强调与标签和对象存储结合
* 要结合成本查询需求和团队能力选择
* 没有绝对优劣只有适配场景

### follow_up

* 什么业务更适合 ELK
* 日志平台选型为什么不能只看功能清单

## Q056

* role: devops
* category: technical
* difficulty: medium
* tags: 可观测性, Traces, 发布排障, 链路追踪

### question

分布式追踪在发布问题定位中最直接的价值是什么

### answer_points

* 能看到请求经过的服务链路
* 便于定位耗时集中在哪一跳
* 有助于区分代码问题和依赖问题
* 对跨服务发布回归尤其有价值

### follow_up

* 如果链路采样率过低怎么办
* TraceID 如何和日志关联

## Q057

* role: devops
* category: technical
* difficulty: medium
* tags: SLO, 告警治理, 稳定性, 可观测性

### question

基于 SLO 设计告警，和传统阈值告警有什么不同

### answer_points

* 更关注用户感知和目标偏离
* 减少只看底层波动的误报
* 适合把告警与服务等级联系起来
* 需要先定义可靠 SLI

### follow_up

* 哪些场景仍需要底层阈值告警
* SLO 告警为什么更适合值班治理

## Q058

* role: devops
* category: technical
* difficulty: medium
* tags: SLO, 错误预算, 稳定性治理, 发布决策

### question

错误预算在稳定性治理里有什么意义

### answer_points

* 把可靠性目标转化为可消耗空间
* 帮助平衡上线速度与风险
* 预算被过度消耗时要收紧变更
* 也能促进跨团队共同决策

### follow_up

* 错误预算超支后你会采取哪些动作
* 为什么它不只是 SRE 团队的事情

## Q059

* role: devops
* category: technical
* difficulty: medium
* tags: Terraform, IaC, 状态管理, 云资源

### question

Terraform 的状态文件为什么要重点管理

### answer_points

* 状态记录资源真实映射关系
* 丢失或冲突会导致误判与漂移
* 远端状态便于协作与锁定
* 还要保护其中的敏感信息

### follow_up

* 状态锁解决什么问题
* 什么时候需要拆分多个 state

## Q060

* role: devops
* category: technical
* difficulty: medium
* tags: Ansible, 自动化, 配置管理, 幂等

### question

Ansible 的幂等性和 inventory 设计为什么重要

### answer_points

* 幂等保证重复执行结果稳定
* inventory 决定目标分组和变量边界
* 设计合理才便于批量变更
* 还能降低紧急操作风险

### follow_up

* 你如何管理不同环境变量
* 哪些模块最容易写出非幂等任务

## Q061

* role: devops
* category: technical
* difficulty: medium
* tags: 云平台, 网络隔离, 发布架构, 安全组

### question

在云上做应用交付时，VPC、子网、安全组为什么需要和发布方案一起考虑

### answer_points

* 网络拓扑决定服务可达性
* 安全组影响发布过程中的端口开放
* 多环境应有明确隔离边界
* 发布失败常常不只是应用问题

### follow_up

* 灰度环境通常如何隔离
* 云上排查网络问题你先看什么

## Q062

* role: devops
* category: technical
* difficulty: medium
* tags: 发布平台, 权限控制, 审计, 变更管理

### question

一个发布平台的权限和审计模型至少要覆盖哪些能力

### answer_points

* 区分查看执行审批等不同权限
* 关键环境和关键操作要双重控制
* 每次变更要可追溯到人和制品
* 审计记录要支持事后复盘

### follow_up

* 哪些操作必须强制审批
* 如何避免管理员权限过大
