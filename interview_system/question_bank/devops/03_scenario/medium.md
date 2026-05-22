## Q111

* role: devops
* category: scenario
* difficulty: medium
* tags: CI/CD, 流水线治理, 测试稳定性, 发布效率

### question

某项目的自动化测试经常偶发失败，导致流水线可信度很低，你会如何治理

### answer_points

* 先量化 flaky case 和失败分布
* 区分用例问题环境问题和并发污染
* 建立隔离重试与缺陷归档机制
* 把长期不稳定用例纳入专项治理

### follow_up

* 如何防止大家只靠重试过流水线
* 什么指标能衡量治理效果

## Q112

* role: devops
* category: scenario
* difficulty: medium
* tags: Docker, 镜像优化, 发布效率, 制品治理

### question

某服务镜像体积过大，构建和发布都很慢，你会如何系统优化

### answer_points

* 分析大层来源和运行时真实依赖
* 用多阶段构建和更精简基础镜像
* 清理无用工具与缓存
* 建立镜像体积门禁和持续巡检

### follow_up

* 镜像体积和启动速度一定强相关吗
* 如何兼顾排障工具需求

## Q113

* role: devops
* category: scenario
* difficulty: medium
* tags: Kubernetes, 发布排查, 部分失败, 稳定性

### question

Kubernetes 发布后只有部分 Pod 启动失败，你会如何分层定位

### answer_points

* 先看失败实例是否集中在特定节点
* 区分镜像配置探针依赖问题
* 对比成功与失败实例差异
* 必要时按节点和版本双维度排查

### follow_up

* 为什么部分失败比全部失败更难查
* 你会优先看哪些事件

## Q114

* role: devops
* category: scenario
* difficulty: medium
* tags: 金丝雀发布, 可观测性, 发布策略, 风险控制

### question

做金丝雀发布时，哪些指标能支持你决定继续放量还是停止

### answer_points

* 至少看错误率延迟和核心业务成功率
* 对比基线版本而不是只看绝对值
* 设定观察窗口和样本量门槛
* 出现异常要能快速暂停或回滚

### follow_up

* 如果新版本流量太小指标不稳定怎么办
* 谁来定义金丝雀成功标准

## Q115

* role: devops
* category: scenario
* difficulty: medium
* tags: 灰度发布, 用户反馈, 发布决策, 稳定性

### question

灰度期间用户投诉增多，但系统整体指标变化不明显，你会怎么判断是否继续

### answer_points

* 先确认投诉集中人群和功能路径
* 补看更细粒度业务指标和日志
* 必要时扩大对照分析或暂停灰度
* 不能只因总体指标平稳就忽视真实体验

### follow_up

* 哪些业务更依赖主观反馈
* 如何避免被少量噪声误导

## Q116

* role: devops
* category: scenario
* difficulty: medium
* tags: 告警治理, 可观测性, 稳定性治理, 值班

### question

告警很多但真正需要处理的很少，你会如何推进告警治理

### answer_points

* 先按可操作性和噪声来源分类
* 清理无 owner 和无动作规则
* 优化分组抑制升级策略
* 建立值班反馈到规则迭代闭环

### follow_up

* 谁应该主导这项治理
* 如何处理团队不愿意改告警的问题

## Q117

* role: devops
* category: scenario
* difficulty: medium
* tags: 容量规划, 高峰保障, 自动扩容, 稳定性

### question

大促前业务要求你做容量评估和扩容预案，你会怎么推进

### answer_points

* 收集历史峰值活动预期和依赖链
* 评估应用数据库缓存和入口容量
* 准备扩容阈值和回退预案
* 通过压测或演练验证关键假设

### follow_up

* 容量评估最容易漏掉哪一层
* 为什么只看 CPU 不够

## Q118

* role: devops
* category: scenario
* difficulty: medium
* tags: Kubernetes, 多租户, 资源配额, 平台治理

### question

单集群里命名空间很多但资源配额混乱，经常互相抢占，你会怎么治理

### answer_points

* 先梳理租户边界和资源画像
* 按团队或业务设置 quota 和 limitrange
* 建立默认模板和申请流程
* 配合监控看是否出现资源挤兑

### follow_up

* 资源配额过严会带来什么问题
* 如何处理临时活动的资源诉求

## Q119

* role: devops
* category: scenario
* difficulty: medium
* tags: 配置管理, 环境一致性, 自动化治理, 发布

### question

同一应用在多个环境有很多配置文件，频繁出错，你会如何做一致性治理

### answer_points

* 抽象公共配置和环境差异项
* 统一配置来源并纳入版本控制
* 增加渲染校验和差异检查
* 把配置发布纳入标准流水线

### follow_up

* 哪些配置最适合参数化
* 如何防止各团队私自复制模板

## Q120

* role: devops
* category: scenario
* difficulty: medium
* tags: 微服务, 联合发布, 发布编排, 风险控制

### question

多个微服务要联合发布，但彼此接口存在依赖，你会如何安排顺序和验证

### answer_points

* 先确认接口兼容性与依赖拓扑
* 优先发布向后兼容方
* 为关键链路准备联调和回滚点
* 必要时分批灰度降低联动风险

### follow_up

* 如何处理必须同时生效的变更
* 联合发布为什么需要统一指挥

## Q121

* role: devops
* category: scenario
* difficulty: medium
* tags: 应急发布, CI/CD, 风险控制, 变更管理

### question

紧急修复必须尽快上线，但不想完全绕过流水线，你会怎么设计应急通道

### answer_points

* 保留最小必要的构建测试和审批
* 限制适用场景与权限范围
* 上线后强制补齐常规验证与审计
* 确保应急通道不会成为常态捷径

### follow_up

* 哪些检查绝不能跳过
* 如何衡量应急通道是否被滥用

## Q122

* role: devops
* category: scenario
* difficulty: medium
* tags: Terraform, IaC, 漂移治理, 云资源

### question

Terraform apply 结果与预期不一致，怀疑存在资源漂移，你会怎么处理

### answer_points

* 先 plan 对比实际变更范围
* 确认是否有手工改动或状态异常
* 必要时导入修正状态再治理源头
* 建立漂移检测和变更入口统一

### follow_up

* 什么时候不应直接 apply
* 资源漂移为什么会越积越多

## Q123

* role: devops
* category: scenario
* difficulty: medium
* tags: 密钥管理, CI/CD, 日志泄露, 安全治理

### question

流水线日志里意外打印出了敏感信息，你会如何处置和补救

### answer_points

* 先止损删除暴露日志并轮换相关凭证
* 确认泄露范围和访问记录
* 修复脚本避免明文输出
* 补充日志脱敏和敏感变量策略

### follow_up

* 哪些凭证需要立刻轮换
* 如何避免排障时再次打印敏感信息

## Q124

* role: devops
* category: scenario
* difficulty: medium
* tags: Git, 分支策略, 发布治理, 团队协作

### question

团队分支策略混乱，合并和回滚都很痛苦，你会如何收敛

### answer_points

* 先梳理当前发布节奏和痛点
* 设计少而清晰的分支模型
* 配合保护规则和模板流程落地
* 通过培训和回顾逐步消除例外

### follow_up

* 统一策略时最常见阻力是什么
* 你会先改规则还是先改流程

## Q125

* role: devops
* category: scenario
* difficulty: medium
* tags: 发布治理, 灰度发布, 回滚, 风险控制

### question

业务的发布时间窗口非常短，你会如何设计更安全的发布流程

### answer_points

* 提前完成大部分自动校验和预热
* 采用小流量放量和自动观测
* 明确一键回滚与决策人
* 把变更拆小避免窗口内做复杂操作

### follow_up

* 哪些准备应在窗口前完成
* 为什么短窗口更需要标准化

## Q126

* role: devops
* category: scenario
* difficulty: medium
* tags: CI/CD, 构建资源, 调度优化, 平台治理

### question

自建构建节点资源竞争严重，导致高峰期排队很久，你会如何优化

### answer_points

* 分析排队来源和任务画像
* 对构建池做分层和弹性扩缩
* 优化缓存与长任务拆分
* 为关键发布留保底资源

### follow_up

* 什么任务适合独占资源池
* 如何避免扩容后成本失控

## Q127

* role: devops
* category: scenario
* difficulty: medium
* tags: 发布治理, 数据库变更, 协同, 回滚

### question

应用发布包含数据库变更，你会如何与开发一起降低上线风险

### answer_points

* 推动兼容性优先的变更方式
* 把脚本执行纳入演练和审计
* 应用与数据步骤分阶段验证
* 对不可逆操作设置更强审批

### follow_up

* 什么变更必须单独演练
* 数据库变更失败时谁来拍板

## Q128

* role: devops
* category: scenario
* difficulty: medium
* tags: 日志系统, 成本优化, 平台治理, 可观测性

### question

日志平台成本很高，但业务检索体验仍然不好，你会怎么优化

### answer_points

* 先区分高价值与低价值日志
* 优化保留周期索引和冷热分层
* 推动结构化日志与标准字段
* 为常见排障场景设计固定查询模板

### follow_up

* 哪些日志适合降采样
* 如何平衡成本和审计要求

## Q129

* role: devops
* category: scenario
* difficulty: medium
* tags: 可观测性, 链路追踪, 发布排障, 平台治理

### question

发布问题难定位，发现关键链路缺少 Trace，你会如何补齐

### answer_points

* 先锁定关键业务路径和边界服务
* 统一 TraceID 透传和采样策略
* 把追踪接入做成 SDK 或模板
* 通过发布演练验证链路完整性

### follow_up

* 为什么不能要求所有链路全量采样
* Trace 和日志如何关联才更有用

## Q130

* role: devops
* category: scenario
* difficulty: medium
* tags: DNS, 流量切换, 多地域, 发布治理

### question

跨地域 DNS 切流时，如果部分地区仍命中旧站点，你会如何处理

### answer_points

* 先确认各地区解析与缓存差异
* 保留新旧站点兼容和观测能力
* 必要时延长双活或降流切换
* 事后优化 TTL 和切流预案

### follow_up

* 为什么跨地域切换更难控
* 如何准备地区维度监控

## Q131

* role: devops
* category: scenario
* difficulty: medium
* tags: Kubernetes, 节点升级, 稳定性, 变更排查

### question

集群节点升级后业务出现抖动，你会如何判断是平台问题还是业务问题

### answer_points

* 先比对异常是否集中在升级节点
* 检查驱逐重建探针与资源变化
* 结合系统日志和业务指标定位
* 必要时暂停升级并回看变更记录

### follow_up

* 节点升级最容易影响哪些类型应用
* 如何在升级前暴露潜在风险

## Q132

* role: devops
* category: scenario
* difficulty: medium
* tags: 备份恢复, 容灾演练, 数据一致性, 治理

### question

备份恢复演练时，恢复出来的数据版本不一致，你会如何推进整改

### answer_points

* 先确认备份点和恢复步骤差异
* 定位是备份策略还是演练流程问题
* 修正 RPO 设计与校验方法
* 将恢复验证纳入固定演练清单

### follow_up

* 恢复演练结果应通知哪些角色
* 哪些系统需要更细的校验

## Q133

* role: devops
* category: scenario
* difficulty: medium
* tags: 制品管理, 外部依赖, CI/CD, 稳定性

### question

外部制品仓库不稳定，导致流水线偶发失败，你会如何治理

### answer_points

* 先加重试缓存和镜像代理降低抖动
* 识别哪些依赖需本地镜像
* 关键链路准备降级方案
* 与供应方明确 SLA 和事件机制

### follow_up

* 什么时候值得自建代理仓库
* 如何判断失败来自外部仓库还是内部网络

## Q134

* role: devops
* category: scenario
* difficulty: medium
* tags: 平台工程, 自动化, 自助服务, 迁移规划

### question

一个团队长期依赖人工执行发布，现在希望逐步改造成自助化，你会如何规划路径

### answer_points

* 先标准化最常见发布路径
* 沉淀模板和默认护栏
* 从低风险业务先试点推广
* 逐步把权限审批观测纳入平台

### follow_up

* 试点对象应该怎么选
* 哪些人工步骤最值得最先替换
