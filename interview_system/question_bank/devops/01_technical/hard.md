## Q063

* role: devops
* category: technical
* difficulty: hard
* tags: 平台工程, 交付平台, 平台架构, DevOps

### question

如果要建设统一交付平台，你认为核心架构能力应该包括哪些模块

### answer_points

* 统一接入代码流水线和制品
* 编排环境发布审批与审计
* 沉淀模板权限配置和观测能力
* 对外提供标准 API 与插件扩展

### follow_up

* 哪些能力应该先做 MVP
* 平台和业务脚本的边界怎么划分

## Q064

* role: devops
* category: technical
* difficulty: hard
* tags: CI/CD, 多租户, 资源隔离, 平台治理

### question

多团队共用 CI 集群时，如何做资源隔离和稳定性保障

### answer_points

* 按租户或队列隔离构建资源
* 限制并发配额避免互相挤占
* 关键任务与普通任务分池
* 还要监控构建时延和失败率

### follow_up

* 你会如何处理大项目长期占满构建机
* 资源隔离和成本如何平衡

## Q065

* role: devops
* category: technical
* difficulty: hard
* tags: Kubernetes, 多集群, 发布平台, 架构设计

### question

如果一个业务需要跨多个 Kubernetes 集群发布，你会怎样设计发布控制面

### answer_points

* 统一描述版本和目标环境
* 控制面负责编排各集群状态
* 发布过程要可暂停回滚和观测
* 还要考虑网络与权限边界

### follow_up

* 多集群发布的最小可用能力是什么
* 如何避免部分集群成功部分失败失控

## Q066

* role: devops
* category: technical
* difficulty: hard
* tags: 发布策略, 金丝雀发布, 平台化, 稳定性

### question

渐进式发布平台除了支持金丝雀，还应具备哪些关键能力

### answer_points

* 支持按流量或实例比例分批放量
* 自动读取核心指标决定继续或回滚
* 保留审批与人工接管能力
* 完整记录每一步发布事件

### follow_up

* 指标判定为什么要做去噪
* 哪些业务不适合自动推进

## Q067

* role: devops
* category: technical
* difficulty: hard
* tags: 回滚, 稳定性, 发布治理, 可观测性

### question

自动回滚的判定条件为什么不能只看一个错误率指标

### answer_points

* 单一指标容易受噪声或流量结构影响
* 应结合延迟饱和度核心业务成功率
* 还要考虑观察窗口和对照组
* 避免误回滚和回滚震荡

### follow_up

* 你会如何设计回滚冷静期
* 哪些变更不适合自动回滚

## Q068

* role: devops
* category: technical
* difficulty: hard
* tags: 发布编排, 微服务, 依赖治理, 平台工程

### question

多服务存在强依赖关系时，发布编排应如何降低联动风险

### answer_points

* 梳理依赖顺序和兼容矩阵
* 优先保证接口向后兼容
* 支持分阶段验证与暂停
* 必要时提供整组回滚方案

### follow_up

* 如何识别隐藏的依赖链
* 跨服务联合发布为什么高风险

## Q069

* role: devops
* category: technical
* difficulty: hard
* tags: 发布治理, 数据库变更, 回滚策略, 稳定性

### question

涉及数据库变更的应用发布，DevOps 侧应重点控制哪些风险

### answer_points

* 应用与数据模式尽量向前向后兼容
* 脚本执行要可审计和可回退
* 发布前要验证耗时锁表与影响范围
* 应把数据变更纳入统一流程控制

### follow_up

* 什么情况下要采用双写或双读
* 为什么数据库回滚通常比应用回滚难

## Q070

* role: devops
* category: technical
* difficulty: hard
* tags: Kubernetes, 配置管理, 多环境, 平台治理

### question

大规模多环境下，Kubernetes 配置治理如何避免模板爆炸

### answer_points

* 抽象公共基线与少量差异项
* 采用模板或 overlay 统一管理
* 限制环境特例和手工补丁
* 建立配置评审与漂移检测

### follow_up

* 环境变量过多时怎么收敛
* 哪些配置应禁止业务自由覆盖

## Q071

* role: devops
* category: technical
* difficulty: hard
* tags: 密钥管理, 零信任, CI/CD, 安全治理

### question

在流水线里做密钥轮换和短期凭证发放，为什么更符合零信任思路

### answer_points

* 凭证按任务和时间最小化发放
* 减少长期静态密钥暴露面
* 便于审计和自动轮换
* 还能降低脚本散落密钥的问题

### follow_up

* 短期凭证失败时如何兜底
* 哪些系统最适合优先改造

## Q072

* role: devops
* category: technical
* difficulty: hard
* tags: 制品管理, 软件供应链, 审计, 发布治理

### question

你会如何设计镜像和制品的供应链可追溯体系

### answer_points

* 从源码提交关联到构建任务和制品摘要
* 记录扫描签名发布审批链
* 线上版本能反查构建输入
* 关键节点都要防篡改与留痕

### follow_up

* SBOM 在这里能发挥什么作用
* 如何处理第三方基础镜像更新

## Q073

* role: devops
* category: technical
* difficulty: hard
* tags: 可观测性, 监控治理, 日志规范, 平台工程

### question

如果要统一全公司的可观测性埋点规范，你会先定义哪些标准

### answer_points

* 先统一服务标识环境版本等基础标签
* 定义核心 RED 或 USE 指标口径
* 要求日志具备 TraceID 和级别规范
* 对链路采样和告警命名做约束

### follow_up

* 标准过多会如何影响接入
* 怎样推动旧系统逐步补齐

## Q074

* role: devops
* category: technical
* difficulty: hard
* tags: 告警治理, 可观测性, 稳定性, 机制建设

### question

告警噪声长期很高时，治理机制层面应从哪些方面入手

### answer_points

* 先区分可操作告警和观测性提醒
* 建立告警 owner 与定期复盘机制
* 把去重抑制升级路径规范化
* 用值班反馈持续淘汰低价值规则

### follow_up

* 如何衡量告警治理是否有效
* 谁应该为无效告警负责

## Q075

* role: devops
* category: technical
* difficulty: hard
* tags: 稳定性治理, SLI/SLO, 平台工程, 指标体系

### question

你会如何定义一个团队级稳定性评分卡

### answer_points

* 覆盖可用性变更失败率恢复时长等指标
* 同时看值班质量和问题闭环率
* 指标既要可比较也要可行动
* 评分卡应用于治理而非简单考核

### follow_up

* 哪些指标最容易被误用
* 评分卡如何避免刺激刷数据行为

## Q076

* role: devops
* category: technical
* difficulty: hard
* tags: 容量规划, Kubernetes, 资源管理, 稳定性

### question

面向容器平台做容量规划时，你通常如何建立评估方法

### answer_points

* 基于历史峰值增长率和业务活动预估
* 区分常态容量与突发缓冲
* 把 requests 利用率和扩容时延纳入模型
* 定期校准而不是一次性估算

### follow_up

* 大促前容量评估你会加哪些安全系数
* 资源碎片如何体现在规划里

## Q077

* role: devops
* category: technical
* difficulty: hard
* tags: 成本优化, Kubernetes, 容量规划, 平台治理

### question

当集群成本高但利用率低时，你会如何做资源优化

### answer_points

* 先识别空闲节点和高估 requests 工作负载
* 推动按业务画像调优资源规格
* 结合自动扩缩容与混部策略
* 优化要以稳定性红线为前提

### follow_up

* 如何避免为了省成本导致频繁抖动
* 成本指标该展示给谁看

## Q078

* role: devops
* category: technical
* difficulty: hard
* tags: 高可用, 容灾设计, 架构取舍, 平台工程

### question

异地双活和同城主备在平台层面分别适合什么场景

### answer_points

* 双活追求更高连续性但复杂度高
* 主备成本与一致性压力相对可控
* 要结合业务 RTO RPO 和一致性要求选型
* 平台层要支撑演练与切换流程

### follow_up

* 哪些业务不适合真双活
* 平台侧需要抽象哪些公共容灾能力

## Q079

* role: devops
* category: technical
* difficulty: hard
* tags: 备份恢复, 容灾, 稳定性治理, 运维治理

### question

为什么备份存在不等于可恢复，恢复演练要验证什么

### answer_points

* 要验证备份完整性和可读性
* 恢复耗时应满足 RTO 目标
* 恢复后应用联通和数据一致性都要检查
* 演练结果要反哺流程与工具

### follow_up

* 你会如何安排恢复演练频率
* 哪些系统最容易忽视恢复校验

## Q080

* role: devops
* category: technical
* difficulty: hard
* tags: 容灾设计, RTO/RPO, 高可用, 平台治理

### question

如何为一个核心平台服务设定合理的 RTO 和 RPO

### answer_points

* 先识别业务影响和依赖关系
* 根据恢复成本与损失做目标分级
* 不同组件可设不同目标
* 目标必须能被技术方案和演练支撑

### follow_up

* RTO 和 RPO 发生冲突时怎么取舍
* 这些目标该由谁共同确认

## Q081

* role: devops
* category: technical
* difficulty: hard
* tags: 稳定性治理, 混沌工程, 发布体系, 韧性

### question

混沌工程在发布和稳定性建设中应该如何正确使用

### answer_points

* 先从低风险可回收实验开始
* 围绕关键假设验证监控与自动化
* 实验必须有停止条件和保护范围
* 目的是发现薄弱点而非制造噱头

### follow_up

* 哪些实验适合先做
* 为什么没有观测体系时不应贸然做混沌实验

## Q082

* role: devops
* category: technical
* difficulty: hard
* tags: 故障应急, 发布事故, 指挥机制, 稳定性

### question

一次重大发布事故中，指挥协调机制为什么重要

### answer_points

* 需要统一信息口径和决策入口
* 明确止损回滚排查沟通分工
* 避免多人并行操作扩大影响
* 事后也便于完整复盘

### follow_up

* 谁适合担任事故指挥
* 技术负责人和指挥官职责有什么区别

## Q083

* role: devops
* category: technical
* difficulty: hard
* tags: 平台工程, API, 插件架构, 扩展性

### question

发布平台为什么更适合提供 API 和插件机制，而不是无限堆页面操作

### answer_points

* API 便于集成多工具和自动化调用
* 插件机制允许能力按需扩展
* 避免平台变成无法维护的大而全系统
* 还能保留标准化边界

### follow_up

* 什么能力必须内建
* 插件失控会带来哪些治理问题

## Q084

* role: devops
* category: technical
* difficulty: hard
* tags: 平台工程, 开发者体验, 自助服务, 治理

### question

如何理解开发者自助服务平台里的护栏设计

### answer_points

* 平台应降低使用门槛但保留风险控制
* 通过默认模板和策略减少误操作
* 高风险动作需要更强约束
* 好的护栏是让正确做法更容易

### follow_up

* 哪些护栏最容易被抱怨
* 如何判断护栏是否过重

## Q085

* role: devops
* category: technical
* difficulty: hard
* tags: 策略即代码, Kubernetes, 准入控制, 平台治理

### question

策略即代码在容器平台治理中能解决什么问题

### answer_points

* 把安全合规和资源规则自动化执行
* 减少人工审核不一致
* 变更规则可版本化和审计
* 能提前在发布前阻断明显风险

### follow_up

* 哪些规则适合做准入校验
* 规则过严会带来什么副作用

## Q086

* role: devops
* category: technical
* difficulty: hard
* tags: Kubernetes, 集群升级, 高可用, 变更治理

### question

Kubernetes 集群升级如何尽量做到对业务无感

### answer_points

* 提前评估版本兼容与 API 变更
* 分批升级节点并结合 PDB 控制影响
* 升级前后都要有观测与回退预案
* 关键业务可先做影子验证

### follow_up

* 升级前最该排查哪些隐患
* 为什么集群升级常暴露业务配置问题

## Q087

* role: devops
* category: technical
* difficulty: hard
* tags: 云平台, 混合云, 发布标准化, 平台工程

### question

混合云或多云交付时，如何保证交付标准一致

### answer_points

* 统一流水线制品和配置规范
* 屏蔽底层差异提供标准接口
* 关键能力如监控日志权限要成体系
* 例外场景必须显式管理

### follow_up

* 哪些能力最难标准化
* 如何处理云厂商特性差异

## Q088

* role: devops
* category: technical
* difficulty: hard
* tags: 审计, 变更管理, 发布平台, 合规

### question

变更审计要做到真正可用，记录链路至少应包含哪些信息

### answer_points

* 要能关联人时间环境制品审批和结果
* 关键操作应有前后状态记录
* 日志要支持检索和追责
* 审计链路应自动生成而非人工补录

### follow_up

* 如果审计只记录上线成功够不够
* 如何防止审计信息被绕过

## Q089

* role: devops
* category: technical
* difficulty: hard
* tags: 平台治理, 外部依赖, 发布风险, 稳定性

### question

当平台依赖外部 SaaS 服务时，如何治理其对发布链路的风险

### answer_points

* 识别关键依赖和降级替代路径
* 对外部故障设置熔断和手动接管方案
* 关键数据要保留本地缓存或备份
* 合同和 SLA 也属于风险管理一部分

### follow_up

* 哪些外部依赖最值得优先兜底
* 如何做依赖故障演练

## Q090

* role: devops
* category: technical
* difficulty: hard
* tags: 平台工程, 开发者体验, 指标体系, 效能

### question

你会用哪些指标衡量平台工程是否真的提升了开发者体验

### answer_points

* 看首次接入时长和标准流水线覆盖率
* 看平均构建时长发布成功率回滚时长
* 也要看例外工单数量和满意度
* 指标应用于持续改进而非宣传

### follow_up

* 哪些指标容易被表面优化
* 如何把体验指标和稳定性一起看
