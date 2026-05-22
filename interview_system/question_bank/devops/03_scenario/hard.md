## Q135

* role: devops
* category: scenario
* difficulty: hard
* tags: 平台工程, 发布平台, 架构设计, 路线规划

### question

公司希望建设统一发布平台，覆盖多语言、多环境、多集群交付，你会如何规划能力边界和建设顺序

### answer_points

* 先聚焦标准发布主路径和高频痛点
* 把流水线制品发布审批审计作为核心
* 通过插件适配语言和环境差异
* 分阶段交付避免一开始做成大而全

### follow_up

* 第一版最该舍弃哪些需求
* 如何验证平台真的解决了痛点

## Q136

* role: devops
* category: scenario
* difficulty: hard
* tags: 回滚治理, 稳定性, 发布流程, 复盘

### question

某服务近三个月频繁回滚，你会如何从流程和技术两方面做系统治理

### answer_points

* 先按原因分类看是质量配置还是容量问题
* 流程上补发布前门禁和演练
* 技术上加强灰度可观测和兼容设计
* 用指标持续跟踪改进是否生效

### follow_up

* 如何避免把责任只压给开发
* 什么数据最能说明治理效果

## Q137

* role: devops
* category: scenario
* difficulty: hard
* tags: Kubernetes, 多租户, 变更管理, 平台治理

### question

多个团队共用一个集群，变更窗口互相冲突且经常抢资源，你会如何建立治理机制

### answer_points

* 明确租户边界配额和变更优先级
* 关键窗口设统一协调机制
* 通过平台预约和审计减少口头协调
* 事后复盘冲突根因并优化规则

### follow_up

* 哪些变更必须强制预约
* 如何平衡灵活性和统一治理

## Q138

* role: devops
* category: scenario
* difficulty: hard
* tags: 成本优化, Kubernetes, 容量规划, 平台治理

### question

容器平台资源成本越来越高，但利用率持续偏低，你会如何做一轮平台级优化

### answer_points

* 先建立团队和工作负载维度成本可见性
* 识别高估 requests 与空闲节点
* 推动弹性策略和规格优化
* 设置优化红线防止影响稳定性

### follow_up

* 如何让业务愿意配合资源治理
* 优化后应追哪些效果指标

## Q139

* role: devops
* category: scenario
* difficulty: hard
* tags: 蓝绿发布, 有状态服务, 数据一致性, 发布治理

### question

一个有状态服务想做蓝绿发布，但数据一致性风险很高，你会怎么设计方案

### answer_points

* 先评估是否真的适合蓝绿
* 应用与数据层要设计兼容和切换点
* 灰度验证读写路径与回切能力
* 必要时改用更保守策略

### follow_up

* 什么情况下不建议做蓝绿
* 回切时最怕出现什么问题

## Q140

* role: devops
* category: scenario
* difficulty: hard
* tags: 平台故障, 应急响应, 发布平台, 稳定性

### question

大促期间发布平台本身出现故障，影响多个业务上线，你会如何组织应急

### answer_points

* 先冻结非必要变更并恢复平台关键功能
* 建立统一指挥分工和对外沟通
* 为关键业务提供受控降级方案
* 事后补齐平台高可用与演练

### follow_up

* 平台故障时如何决定哪些业务可以走人工兜底
* 对外同步应包含哪些信息

## Q141

* role: devops
* category: scenario
* difficulty: hard
* tags: 混合云, 平台工程, 交付标准化, 云原生

### question

公司同时使用本地机房和公有云，交付方式非常割裂，你会如何推进标准化

### answer_points

* 抽象统一的制品配置和发布接口
* 把云差异收敛在平台适配层
* 先选共同能力最高的路径落地
* 保留少量例外并持续缩减

### follow_up

* 哪些能力最适合先统一
* 如何避免平台为了兼容而过度复杂

## Q142

* role: devops
* category: scenario
* difficulty: hard
* tags: 制品管理, 审计, 软件供应链, 发布治理

### question

公司希望做到从源码到线上版本的全链路可追溯，你会如何设计实现

### answer_points

* 要求每次构建绑定提交和依赖快照
* 制品要有唯一摘要和签名
* 部署记录必须关联审批人环境和结果
* 线上版本能反查到构建输入

### follow_up

* 如何处理历史遗留版本不可追溯
* 哪些链路点最容易丢信息

## Q143

* role: devops
* category: scenario
* difficulty: hard
* tags: 变更管理, 审批流, 发布治理, 平台工程

### question

审批链条越来越长，开发抱怨发布太慢，你会如何平衡效率和风险控制

### answer_points

* 先按风险等级区分审批强度
* 低风险标准变更尽量自动化放行
* 高风险变更保留人工把关和审计
* 用数据证明审批是否真的降低事故

### follow_up

* 什么样的变更可以免审批
* 如何防止风险分级被人为钻空子

## Q144

* role: devops
* category: scenario
* difficulty: hard
* tags: 可观测性, 平台建设, 发布排障, 路线规划

### question

关键业务链路缺少统一可观测性，导致每次发布出问题都难定位，你会如何补齐路线图

### answer_points

* 先覆盖核心流量入口和关键依赖链路
* 统一指标日志追踪基础标签
* 把接入能力模板化并设准入门槛
* 通过几个高频故障场景验证价值

### follow_up

* 第一阶段最少要补哪些数据
* 如何推动老系统接入而不是无限延期

## Q145

* role: devops
* category: scenario
* difficulty: hard
* tags: 联合发布, 发布编排, 跨团队协作, 风险控制

### question

一次多服务联合发布涉及几十个服务和多个团队，你会如何组织发布和回滚预案

### answer_points

* 设总负责人和清晰沟通频道
* 把服务分层并定义先后顺序
* 每一步都有放行标准和回滚点
* 关键业务提前演练依赖链路

### follow_up

* 怎样避免多团队同时各自操作失控
* 回滚时顺序为什么也要设计

## Q146

* role: devops
* category: scenario
* difficulty: hard
* tags: Kubernetes, 集群升级, 高可用, 变更治理

### question

业务要求在不停服前提下完成集群升级，你会如何规划实施

### answer_points

* 先盘点业务是否满足多副本和探针条件
* 分批升级节点并观察关键指标
* 对特殊工作负载准备隔离方案
* 升级前后都要做兼容与回退预案

### follow_up

* 哪些应用最可能在升级时暴露问题
* 如何设置暂停检查点

## Q147

* role: devops
* category: scenario
* difficulty: hard
* tags: SLO, 错误预算, 稳定性治理, 推动落地

### question

组织开始引入 SLO 和错误预算，但研发团队抵触很强，你会如何推进落地

### answer_points

* 先选关键服务试点并用真实事故说明价值
* 指标设计要贴近用户影响和发布决策
* 把预算用于协作而非考核
* 通过复盘持续校准规则

### follow_up

* 为什么一上来全公司推行容易失败
* 错误预算超支后应有什么动作

## Q148

* role: devops
* category: scenario
* difficulty: hard
* tags: 容灾演练, 灾备切换, 平台治理, 稳定性

### question

你负责组织平台级灾备切换演练，如何保证演练既真实又可控

### answer_points

* 先定义演练目标范围和停止条件
* 准备观测面板和回退方案
* 分阶段验证流量数据依赖链切换
* 演练后形成缺陷闭环和整改跟踪

### follow_up

* 哪些系统必须先做桌面演练
* 如何避免演练影响真实业务

## Q149

* role: devops
* category: scenario
* difficulty: hard
* tags: 值班体系, 告警治理, 故障响应, 机制建设

### question

值班交接混乱导致重大告警处理延误，你会如何改造 on-call 机制

### answer_points

* 统一交接模板和值班手册
* 明确升级路径和响应时限
* 把高频问题沉淀为 runbook
* 定期复盘交接质量和告警有效性

### follow_up

* 怎样判断交接质量是否提升
* runbook 失效时怎么维护

## Q150

* role: devops
* category: scenario
* difficulty: hard
* tags: 事故复盘, 平台工程, 机制建设, 稳定性

### question

一次事故恢复后，团队只停留在写复盘文档，没有形成机制改进，你会如何推动沉淀到平台能力

### answer_points

* 把问题拆成可落地的流程和工具改进项
* 区分必须平台化和可文档化部分
* 设负责人和截止时间追踪
* 后续通过演练验证整改有效

### follow_up

* 哪些问题最适合直接平台化
* 如何防止复盘项长期挂账

## Q151

* role: devops
* category: scenario
* difficulty: hard
* tags: 权限控制, 发布平台, 审计, 安全治理

### question

发布平台历史上管理员权限过大，审计也不清晰，你会如何重构权限模型

### answer_points

* 按角色和环境拆分最小权限
* 关键操作双人复核或审批
* 管理员权限要细分并留痕
* 同步梳理 break-glass 应急通道

### follow_up

* 如何处理已有超级管理员的惯性
* 什么操作必须保留审批证据

## Q152

* role: devops
* category: scenario
* difficulty: hard
* tags: Kubernetes, 迁移规划, 平台工程, 云原生

### question

某业务从单体系统迁移到 Kubernetes 平台，DevOps 侧如何提供完整支持方案

### answer_points

* 从构建制品配置发布观测逐步接入
* 先保证单体在容器里稳定运行
* 再引入弹性和标准发布策略
* 对外提供模板文档和迁移支持

### follow_up

* 迁移早期最容易忽视什么
* 哪些能力不应一开始强行全部上齐

## Q153

* role: devops
* category: scenario
* difficulty: hard
* tags: IaC, Terraform, 自动化治理, 平台迁移

### question

公司想推动 IaC，但现状大量资源靠人工维护，你会如何设计迁移路径

### answer_points

* 先选标准化程度高的资源试点
* 明确人工变更冻结和入口收敛
* 边迁移边治理状态与权限
* 用模板模块降低业务使用门槛

### follow_up

* 哪些资源不适合第一批纳管
* 如何处理历史漂移资源

## Q154

* role: devops
* category: scenario
* difficulty: hard
* tags: 紧急变更, 变更管理, 风险控制, 文化治理

### question

线上频繁出现紧急变更且几乎没有评审，你会如何治理这种文化和流程

### answer_points

* 先量化紧急变更比例和事故关联
* 建立事后补评审和例外审批机制
* 推动问题前移减少被动救火
* 对滥用紧急通道设置约束

### follow_up

* 为什么只靠禁止无效
* 如何让业务理解治理不是拖慢速度

## Q155

* role: devops
* category: scenario
* difficulty: hard
* tags: 多地域, 发布排障, 可观测性, 故障分析

### question

全量发布后只在部分地域出现错误率上升，你会如何分析是版本问题还是基础设施问题

### answer_points

* 先对比地域流量版本依赖和网络路径
* 确认是否与区域资源差异相关
* 结合日志追踪和基础设施监控定位
* 必要时按地域回滚或摘流

### follow_up

* 哪些指标最能帮助地域对比
* 为什么部分地域问题很容易误判

## Q156

* role: devops
* category: scenario
* difficulty: hard
* tags: 告警治理, 批任务, 噪声控制, 可观测性

### question

批处理任务产生大量短暂错误告警，严重干扰值班，你会如何治理

### answer_points

* 区分实时服务告警和批任务状态提醒
* 优化统计窗口与抑制规则
* 对可自愈任务改成汇总告警
* 让值班聚焦真正影响业务的问题

### follow_up

* 什么告警适合做日报而不是实时推送
* 如何评估噪声治理后的收益

## Q157

* role: devops
* category: scenario
* difficulty: hard
* tags: Jenkins, 平台演进, CI/CD, 架构治理

### question

自建 Jenkins 平台不稳定且扩展困难，你会如何做平台演进决策

### answer_points

* 先量化故障成本和维护负担
* 评估重构改造还是迁移新方案
* 保留现有流水线兼容与迁移路径
* 先解决高频痛点再做大迁移

### follow_up

* 什么情况下适合继续深耕现有平台
* 迁移过程中最大风险是什么

## Q158

* role: devops
* category: scenario
* difficulty: hard
* tags: 制品管理, 可追溯, 回滚, 发布治理

### question

线上发现多个同名制品版本来源不清，难以确认该回滚哪一个，你会如何补强追溯能力

### answer_points

* 强制制品唯一命名和摘要校验
* 上传发布全过程保留元数据
* 环境部署只接受受控来源制品
* 回滚入口必须可见版本来源和差异

### follow_up

* 历史脏数据如何清理
* 为什么同名覆盖会严重影响应急

## Q159

* role: devops
* category: scenario
* difficulty: hard
* tags: 密钥管理, 平台治理, 安全治理, 自动化

### question

不同项目把密钥散落在脚本、环境变量和人工文档里，你会如何推进统一治理

### answer_points

* 先盘点高风险密钥和使用链路
* 建立统一密钥服务与注入方式
* 逐步替换脚本明文和长期凭证
* 配套审计轮换和权限模型

### follow_up

* 先从哪类密钥收口收益最大
* 如何避免迁移期间双套机制失控

## Q160

* role: devops
* category: scenario
* difficulty: hard
* tags: 审计, 合规, 发布平台, 变更管理

### question

审计要求你提供一次生产发布的完整证据链，你会如何设计平台数据沉淀

### answer_points

* 记录申请审批构建制品部署验证全链路
* 关键节点自动打时间戳和操作者
* 支持按发布单或版本快速检索
* 证据最好由平台自动沉淀而非人工拼接

### follow_up

* 哪些字段最容易遗漏
* 如何保证审计数据不可随意篡改

## Q161

* role: devops
* category: scenario
* difficulty: hard
* tags: 平台工程, 开发者体验, 规则治理, 例外管理

### question

业务团队抱怨平台规则太多，经常申请例外，你会如何判断是规则有问题还是接入体验有问题

### answer_points

* 先统计例外类型和真实原因
* 区分规则过重还是模板覆盖不足
* 高频合理例外应沉淀为标准能力
* 不合理例外要通过数据解释边界

### follow_up

* 如何避免所有人都走例外
* 平台如何收集真实体验反馈

## Q162

* role: devops
* category: scenario
* difficulty: hard
* tags: 自动扩缩容, 容量规划, 高峰保障, 稳定性

### question

大促流量上涨时自动扩容未及时触发，导致服务抖动，你会如何复盘并补强体系

### answer_points

* 复盘指标选择采样延迟和启动耗时
* 评估定时扩容与预测扩容补位
* 检查下游容量是否同步
* 把高峰预案和演练纳入固定流程

### follow_up

* 哪些业务不应只依赖 HPA
* 预扩容和实时扩容如何配合

## Q163

* role: devops
* category: scenario
* difficulty: hard
* tags: 跨团队协作, 故障响应, 职责边界, 平台治理

### question

跨团队事故中开发、平台、安全职责边界很模糊，协作效率很低，你会如何梳理

### answer_points

* 按事故阶段拆分发现决策执行沟通职责
* 明确单点负责人和升级路径
* 把职责写入 runbook 与演练
* 通过复盘持续修正边界

### follow_up

* 职责边界为什么总在事故里才暴露
* 如何避免文档写了没人用

## Q164

* role: devops
* category: scenario
* difficulty: hard
* tags: 平台工程, API 设计, 插件架构, 扩展性

### question

如果希望未来不同团队可以基于统一发布平台做二次扩展，你会如何设计 API-first 的扩展体系

### answer_points

* 核心域模型和事件要先稳定
* 开放能力围绕发布单环境制品等对象
* 鉴权限流审计必须内建
* 提供插件和 webhook 降低耦合

### follow_up

* 哪些接口最适合先开放
* 如何防止平台被二次扩展绑架
