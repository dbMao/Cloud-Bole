## Q001

* role: devops
* category: technical
* difficulty: easy
* tags: DevOps, 协作, 交付, 基础

### question

什么是 DevOps，它想解决开发和运维之间的哪些问题

### answer_points

* 打通开发测试运维协作链路
* 强调自动化与快速反馈
* 减少手工交接和等待
* 兼顾交付效率与稳定性

### follow_up

* 如果只有工具没有协作文化会怎样
* 你在项目里见过哪些 DevOps 落地方式

## Q002

* role: devops
* category: technical
* difficulty: easy
* tags: CI/CD, 持续集成, 持续交付, 基础

### question

CI 和 CD 分别指什么，在交付流程中各起什么作用

### answer_points

* CI 关注频繁集成与尽早发现问题
* CD 关注可重复交付和发布
* 两者都依赖自动化流水线
* 目标是缩短变更到上线的路径

### follow_up

* 持续交付和持续部署有什么区别
* CI/CD 最少要包含哪些环节

## Q003

* role: devops
* category: technical
* difficulty: easy
* tags: Git, 版本控制, 基础命令, 协作

### question

Git 中 clone、fetch、pull 有什么区别

### answer_points

* clone 用于首次拉取完整仓库
* fetch 只更新远端引用不合并
* pull 等于 fetch 加合并或变基
* 理解差异有助于避免误操作

### follow_up

* 什么时候更适合先 fetch 再处理
* pull --rebase 适合什么场景

## Q004

* role: devops
* category: technical
* difficulty: easy
* tags: Git, 分支策略, 代码合并, 历史管理

### question

Git 中 merge 和 rebase 的区别是什么

### answer_points

* merge 保留分叉历史并产生合并提交
* rebase 重写提交基线让历史更线性
* 两者都要关注冲突处理
* 团队应统一使用规范

### follow_up

* 什么情况下不建议 rebase 已共享分支
* 你们团队如何约束合并方式

## Q005

* role: devops
* category: technical
* difficulty: easy
* tags: Git, 冲突处理, 协作, 代码合并

### question

当代码合并出现冲突时，你通常怎么处理

### answer_points

* 先确认冲突文件和上下文
* 理解双方改动意图再决策
* 本地编译测试后再提交
* 避免只为消冲突而破坏功能

### follow_up

* 如何降低高频冲突出现概率
* 冲突解决后你会做哪些验证

## Q006

* role: devops
* category: technical
* difficulty: easy
* tags: Git, 分支策略, 发布管理, 协作

### question

为什么很多团队会使用主干分支加发布分支的策略

### answer_points

* 主干保证日常集成速度
* 发布分支隔离上线准备工作
* 有利于并行修复和版本维护
* 需要配套保护规则与回合并策略

### follow_up

* 这种策略适合哪些团队规模
* 如果分支太多会带来什么问题

## Q007

* role: devops
* category: technical
* difficulty: easy
* tags: Jenkins, CI/CD, 构建节点, 基础

### question

Jenkins 中 Agent 的作用是什么

### answer_points

* Agent 负责实际执行流水线任务
* 可以按环境或能力分配构建资源
* 帮助主节点解耦与扩展
* 需要关注安全与稳定性

### follow_up

* 什么时候需要多个 Agent 池
* Agent 和 Runner 的思路有什么相似点

## Q008

* role: devops
* category: technical
* difficulty: easy
* tags: GitLab CI, 流水线, stage, 基础

### question

GitLab CI 中 stage 的作用是什么

### answer_points

* stage 用于定义任务执行阶段
* 控制任务前后顺序和并发边界
* 让流水线结构更清晰
* 常见阶段有构建测试发布

### follow_up

* job 和 stage 是什么关系
* 如何让部分 job 并行执行

## Q009

* role: devops
* category: technical
* difficulty: easy
* tags: 制品管理, 构建, 可追溯, 发布

### question

为什么构建后的制品不应该每次都重新打包

### answer_points

* 同一版本制品应一次构建多次部署
* 避免环境差异引入不一致
* 便于回滚和审计追踪
* 还能降低构建成本和发布时间

### follow_up

* 常见制品库有哪些用途
* 如何给制品做版本标识

## Q010

* role: devops
* category: technical
* difficulty: easy
* tags: 发布策略, 蓝绿发布, 发布治理, 稳定性

### question

什么是蓝绿发布，它适合解决什么问题

### answer_points

* 准备两套可切换环境承载版本
* 切流时可快速回退到旧版本
* 降低发布窗口内风险
* 代价是资源占用较高

### follow_up

* 蓝绿发布对数据库变更有什么要求
* 蓝绿和滚动发布有什么区别

## Q011

* role: devops
* category: technical
* difficulty: easy
* tags: 发布策略, 金丝雀发布, 灰度发布, 风险控制

### question

什么是金丝雀发布，和一次性全量发布相比有什么优势

### answer_points

* 先让少量流量进入新版本验证
* 通过指标观察逐步放量
* 有助于提前发现兼容性问题
* 降低全量故障影响范围

### follow_up

* 金丝雀放量通常看哪些指标
* 什么情况下应立即停止放量

## Q012

* role: devops
* category: technical
* difficulty: easy
* tags: Linux, 系统基础, 性能指标, 运维基础

### question

在 Linux 中，load average 反映的是什么

### answer_points

* 表示一段时间内可运行和不可中断任务平均数
* 常看 1 分钟 5 分钟 15 分钟
* 需结合 CPU 核数判断压力
* 不能单独代表 CPU 使用率

### follow_up

* 高 load 但 CPU 不高可能是什么原因
* 排查时还会看哪些指标

## Q013

* role: devops
* category: technical
* difficulty: easy
* tags: Linux, 进程管理, 排查, 基础命令

### question

ps 和 top 分别适合解决什么问题

### answer_points

* ps 更适合静态查看进程信息
* top 更适合实时观察资源变化
* 两者常结合定位异常进程
* 还要关注线程和进程树关系

### follow_up

* 定位高 CPU 进程后下一步怎么做
* 还有哪些常用排查命令

## Q014

* role: devops
* category: technical
* difficulty: easy
* tags: Linux, 文本处理, 日志分析, Shell

### question

grep、awk、sed 在日志处理中各自常见的用途是什么

### answer_points

* grep 适合过滤匹配内容
* awk 适合按列解析和统计
* sed 适合替换或批量编辑
* 组合使用可快速处理日志

### follow_up

* 如果日志很大怎样提升处理效率
* 你常用过哪些组合命令

## Q015

* role: devops
* category: technical
* difficulty: easy
* tags: Shell, 自动化, 幂等性, 运维脚本

### question

为什么自动化脚本要尽量做到幂等

### answer_points

* 重复执行结果应可预期
* 减少中断重试带来的副作用
* 便于流水线和批量任务复用
* 能提升故障恢复可靠性

### follow_up

* 你写幂等脚本常用哪些技巧
* 哪些操作天然不幂等

## Q016

* role: devops
* category: technical
* difficulty: easy
* tags: Docker, 容器, 镜像, 基础

### question

Docker 镜像和容器的区别是什么

### answer_points

* 镜像是只读的运行模板
* 容器是镜像启动后的实例
* 镜像负责分发标准环境
* 容器负责承载实际进程

### follow_up

* 为什么说镜像不可变有价值
* 容器退出通常意味着什么

## Q017

* role: devops
* category: technical
* difficulty: easy
* tags: Docker, Dockerfile, 构建优化, 镜像

### question

Dockerfile 中分层和缓存为什么重要

### answer_points

* 每条指令通常形成镜像层
* 合理排序可复用缓存加快构建
* 无效层会放大镜像体积
* 需要兼顾可读性和安全性

### follow_up

* 哪些指令最容易导致缓存失效
* 如何优化依赖安装步骤

## Q018

* role: devops
* category: technical
* difficulty: easy
* tags: Docker, 数据卷, 持久化, 容器

### question

数据卷在容器里主要解决什么问题

### answer_points

* 解决容器重建后数据保留问题
* 方便日志和数据目录独立管理
* 支持宿主机或网络存储挂载
* 有助于配置与代码解耦

### follow_up

* 什么数据不适合直接放容器层
* 数据卷会带来哪些权限问题

## Q019

* role: devops
* category: technical
* difficulty: easy
* tags: Kubernetes, Pod, Deployment, 基础

### question

什么是 Pod，为什么业务通常通过 Deployment 来管理副本

### answer_points

* Pod 是 K8s 最小调度单元
* Deployment 负责副本管理和滚动更新
* 直接管理裸 Pod 缺少自愈能力
* 控制器更适合声明式维护状态

### follow_up

* Deployment 回滚依赖什么能力
* 还有哪些常见工作负载控制器

## Q020

* role: devops
* category: technical
* difficulty: easy
* tags: Kubernetes, Service, 网络, 暴露方式

### question

Kubernetes Service 的 ClusterIP、NodePort、LoadBalancer 有什么区别

### answer_points

* ClusterIP 仅集群内访问
* NodePort 通过节点端口暴露
* LoadBalancer 结合云负载均衡对外服务
* 选择取决于流量入口和环境能力

### follow_up

* Ingress 和 Service 的关系是什么
* 生产环境为什么少直接用 NodePort

## Q021

* role: devops
* category: technical
* difficulty: easy
* tags: Kubernetes, ConfigMap, Secret, 配置管理

### question

ConfigMap 和 Secret 有什么区别

### answer_points

* 两者都用于注入配置数据
* Secret 适合敏感信息并支持额外保护
* ConfigMap 适合普通配置项
* 都要关注版本变更和更新方式

### follow_up

* Secret 是否等于真正加密存储
* 配置变更后如何让应用生效

## Q022

* role: devops
* category: technical
* difficulty: easy
* tags: Kubernetes, 探针, 发布稳定性, 健康检查

### question

readiness probe 和 liveness probe 分别用于什么场景

### answer_points

* readiness 决定是否接收流量
* liveness 用于判断是否需要重启
* 两者配置不当都会放大故障
* 应结合应用启动和依赖特性设置

### follow_up

* startup probe 解决什么问题
* 探针失败阈值如何设置

## Q023

* role: devops
* category: technical
* difficulty: easy
* tags: Kubernetes, Ingress, 网关, 流量入口

### question

Ingress 在容器平台里主要承担什么角色

### answer_points

* 统一管理 HTTP 和 HTTPS 入口规则
* 按域名路径转发到后端服务
* 支持 TLS 终止和基础治理
* 通常与 Nginx Ingress 等控制器配合

### follow_up

* Ingress 和网关产品有什么边界
* 什么场景下需要多个入口层

## Q024

* role: devops
* category: technical
* difficulty: easy
* tags: Nginx, 反向代理, 负载均衡, 基础

### question

Nginx 作为反向代理最核心的价值是什么

### answer_points

* 隐藏后端拓扑并统一接入
* 支持负载均衡和连接管理
* 可承担静态资源与 TLS 终止
* 也是发布流量治理常见组件

### follow_up

* Nginx 常见负载均衡策略有哪些
* 反向代理层为什么常出现在发布架构里

## Q025

* role: devops
* category: technical
* difficulty: easy
* tags: HTTP, HTTPS, 网络协议, 安全基础

### question

HTTP 和 HTTPS 的主要区别是什么

### answer_points

* HTTPS 在 HTTP 上增加 TLS 加密
* 可提供身份校验和传输保护
* 能降低明文窃听和篡改风险
* 会引入证书与握手成本

### follow_up

* 证书过期会带来什么表现
* 在入口层通常如何做 TLS 终止

## Q026

* role: devops
* category: technical
* difficulty: easy
* tags: DNS, 网络基础, 域名解析, 基础

### question

一次域名解析大致会经历哪些步骤

### answer_points

* 客户端先查本地缓存与系统缓存
* 再向递归解析器发起查询
* 递归解析器逐级访问权威链路
* 最终返回记录并按 TTL 缓存

### follow_up

* 为什么修改解析后有时不会马上生效
* TTL 设置对发布有什么影响

## Q027

* role: devops
* category: technical
* difficulty: easy
* tags: Prometheus, 监控, 指标采集, 基础

### question

Prometheus 为什么采用拉取式采集模型

### answer_points

* 服务端主动按周期抓取目标指标
* 便于统一管理采集频率和超时
* 目标暴露简单 HTTP 指标接口即可
* 也支持通过网关处理特殊场景

### follow_up

* 什么场景下会用 pushgateway
* 抓取失败通常先查哪些点

## Q028

* role: devops
* category: technical
* difficulty: easy
* tags: Grafana, 可视化, 监控平台, 基础

### question

Grafana 在可观测性体系中的主要作用是什么

### answer_points

* 负责把指标日志等数据可视化
* 支持仪表盘和多数据源聚合
* 便于发布观测和趋势分析
* 也常用于共享统一看板

### follow_up

* 好仪表盘应避免哪些问题
* 发布看板通常会放哪些核心图表

## Q029

* role: devops
* category: technical
* difficulty: easy
* tags: 可观测性, Metrics, Logs, Traces, 基础

### question

Metrics、Logs、Traces 分别更擅长回答什么问题

### answer_points

* Metrics 适合看趋势和告警
* Logs 适合查详细上下文
* Traces 适合看请求链路耗时
* 三者结合才更利于排障

### follow_up

* 发布后优先看哪类数据
* 如果只能先补一种能力你会怎么选

## Q030

* role: devops
* category: technical
* difficulty: easy
* tags: SLA, SLO, SLI, 稳定性, 基础

### question

SLA、SLO、SLI 三者是什么关系

### answer_points

* SLI 是可量化观测指标
* SLO 是内部目标阈值
* SLA 是对外承诺和赔付约束
* 通常先定义 SLI 再制定 SLO 和 SLA

### follow_up

* 错误预算和 SLO 有什么关系
* 哪些指标不适合作为 SLI
