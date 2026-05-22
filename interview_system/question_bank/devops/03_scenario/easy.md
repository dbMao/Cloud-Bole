## Q091

* role: devops
* category: scenario
* difficulty: easy
* tags: 发布事故, 回滚, 监控告警, 应急

### question

某次发布后 5 分钟内错误率明显上升，你会如何第一时间止损

### answer_points

* 先确认影响范围和关键业务指标
* 立即暂停继续发布并评估回滚
* 同步相关方统一操作入口
* 保留现场信息便于后续复盘

### follow_up

* 你会优先看哪些监控图
* 什么情况下不建议立刻回滚

## Q092

* role: devops
* category: scenario
* difficulty: easy
* tags: CI/CD, 流水线排查, 测试失败, 发布治理

### question

CI 流水线突然在单元测试阶段频繁失败，你会怎么初步定位

### answer_points

* 先看失败是否集中在同一用例
* 区分代码问题还是环境波动
* 比对最近变更与依赖更新
* 必要时重试并保留日志证据

### follow_up

* 怎样判断是 flaky test
* 如果多个分支都失败说明什么

## Q093

* role: devops
* category: scenario
* difficulty: easy
* tags: Kubernetes, 镜像拉取, 发布排查, 容器

### question

Kubernetes 发布后出现 ImagePullBackOff，你会检查哪些点

### answer_points

* 先看镜像地址标签是否正确
* 检查仓库权限和拉取密钥
* 确认节点网络与仓库可达性
* 核对制品是否真正推送成功

### follow_up

* 如何快速判断是仓库问题还是 YAML 问题
* 私有仓库最常见的坑是什么

## Q094

* role: devops
* category: scenario
* difficulty: easy
* tags: 配置管理, 发布问题, 环境配置, 治理

### question

应用启动失败，最后发现是配置项写错了，你会如何处理这类问题

### answer_points

* 先修正配置并验证启动恢复
* 确认错误配置来源和影响范围
* 补充配置校验与模板约束
* 避免手工修改绕过流程

### follow_up

* 发布前能加什么检查
* 配置错误为什么容易跨环境重复出现

## Q095

* role: devops
* category: scenario
* difficulty: easy
* tags: CI/CD, 流水线优化, 缓存, 构建效率

### question

最近流水线明显变慢，你发现依赖每次都重新下载，该怎么优化

### answer_points

* 确认缓存是否命中和失效原因
* 按依赖文件设计缓存 key
* 区分共享缓存与工作空间缓存
* 评估优化后对稳定性的影响

### follow_up

* 缓存污染时怎么处理
* 哪些依赖不适合长期缓存

## Q096

* role: devops
* category: scenario
* difficulty: easy
* tags: 健康检查, 回滚, 发布治理, 应急

### question

新版本健康检查一直失败，你会如何决定是否回滚

### answer_points

* 先确认失败是否持续且影响接流量
* 区分应用启动慢还是真实故障
* 结合发布窗口与影响面决策
* 回滚后继续保留排查信息

### follow_up

* 如果只有少量实例失败怎么办
* 什么情况下可以先暂停不回滚

## Q097

* role: devops
* category: scenario
* difficulty: easy
* tags: Linux, 日志系统, 容量问题, 故障处理

### question

节点磁盘被日志打满导致服务异常，你会怎么应对

### answer_points

* 先止损释放空间恢复关键服务
* 定位异常日志来源和增长原因
* 短期可做清理和限额
* 长期要治理日志级别与采集策略

### follow_up

* 如何避免直接删错关键文件
* 容器场景下还要检查什么位置

## Q098

* role: devops
* category: scenario
* difficulty: easy
* tags: DNS, 发布切换, 网络基础, 回滚

### question

业务切换 DNS 后仍有用户访问旧地址，你会如何解释和处理

### answer_points

* 先确认 TTL 和缓存生效情况
* 区分本地缓存递归缓存和浏览器缓存
* 关键窗口内可配合双写或兼容方案
* 必要时监控新旧入口流量

### follow_up

* TTL 应提前多久调整
* 为什么不能把 DNS 切换当成瞬时动作

## Q099

* role: devops
* category: scenario
* difficulty: easy
* tags: HTTPS, 证书管理, 应急处理, 入口网关

### question

入口服务因证书过期无法访问，你会如何恢复并补救

### answer_points

* 先更换有效证书恢复访问
* 确认影响域名和链路范围
* 补充到期告警与自动续期
* 复盘责任边界和演练缺口

### follow_up

* 证书更新后为什么还可能报错
* 多环境证书如何统一管理

## Q100

* role: devops
* category: scenario
* difficulty: easy
* tags: 告警治理, 监控告警, 发布观测, 降噪

### question

发布后告警突然暴增，但很多是重复告警，你会先怎么处理

### answer_points

* 先识别是否为同源问题引发风暴
* 对重复告警做临时分组抑制
* 保留关键告警继续值守
* 后续优化规则和聚合策略

### follow_up

* 什么情况下可以静默
* 为什么不能把所有告警都先关掉

## Q101

* role: devops
* category: scenario
* difficulty: easy
* tags: Kubernetes, 调度失败, 资源不足, 发布排查

### question

Deployment 一直处于 Pending，你会怎么排查

### answer_points

* 查看事件判断调度器报错
* 检查节点资源和污点容忍
* 确认 requests 是否过大
* 必要时调整资源或扩容节点

### follow_up

* Pending 和 ContainerCreating 有何区别
* 如何提前减少此类问题

## Q102

* role: devops
* category: scenario
* difficulty: easy
* tags: 自动化, 发布治理, 流程优化, 风险控制

### question

某个发布步骤高度依赖人工执行，最近连续两次漏做，你会怎么推进改进

### answer_points

* 先把遗漏步骤风险显性化
* 尽快脚本化并纳入流水线
* 无法自动化前至少做清单校验
* 明确责任人和执行证据

### follow_up

* 哪些步骤最值得优先自动化
* 如何防止新流程只写文档不落地

## Q103

* role: devops
* category: scenario
* difficulty: easy
* tags: Git, 分支保护, 紧急变更, 流程治理

### question

开发同学说分支保护挡住了紧急合并，你会怎么处理

### answer_points

* 先确认是否真为紧急故障修复
* 走例外流程但保留审批与审计
* 事后补齐测试和回合并
* 避免因一次例外破坏长期规则

### follow_up

* 例外流程应包含哪些控制
* 如何防止紧急通道被滥用

## Q104

* role: devops
* category: scenario
* difficulty: easy
* tags: 制品管理, 流水线排查, 构建发布, 可追溯

### question

流水线显示构建成功，但制品库里没有对应包，你会怎么查

### answer_points

* 核对上传步骤日志和返回码
* 检查制品库权限路径与覆盖策略
* 确认是否被后续清理或同名覆盖
* 把上传结果纳入流水线显式校验

### follow_up

* 如何避免成功日志掩盖上传失败
* 版本冲突怎么治理

## Q105

* role: devops
* category: scenario
* difficulty: easy
* tags: Prometheus, 服务发现, 监控配置, 变更问题

### question

服务改名后 Prometheus target 大量 down，你会如何排查

### answer_points

* 先看抓取配置是否仍指向旧目标
* 核对 Service 标签和端口名
* 确认新实例暴露了指标接口
* 必要时补同步发布与监控模板

### follow_up

* 为什么监控配置变更容易漏掉
* 怎样让监控接入更自动化

## Q106

* role: devops
* category: scenario
* difficulty: easy
* tags: HPA, Kubernetes, 自动扩缩容, 指标排查

### question

QPS 明显上涨，但 HPA 没有扩容，你会怎么查

### answer_points

* 先确认 HPA 绑定对象和指标源正常
* 检查 requests 与指标采集是否合理
* 看是否达到最小扩容窗口
* 同时评估应用是否真的受该指标驱动

### follow_up

* CPU 不高但响应慢时怎么办
* HPA 日志和事件能提供什么信息

## Q107

* role: devops
* category: scenario
* difficulty: easy
* tags: Nginx, 发布故障, 502, 反向代理

### question

发布后入口层出现大量 502，你的排查顺序是什么

### answer_points

* 先确认后端实例是否健康可达
* 检查服务发现和 upstream 配置
* 看超时重置与连接错误日志
* 结合发布时间定位配置或版本差异

### follow_up

* 502 和 504 的排查重点有何不同
* 为什么入口问题不一定在入口层

## Q108

* role: devops
* category: scenario
* difficulty: easy
* tags: 日志系统, 可观测性, 排障效率, 发布治理

### question

日志里没有请求链路标识，导致发布问题难定位，你会先做什么

### answer_points

* 先借助时间窗口和实例维度缩小范围
* 补充网关或应用层 trace id 透传
* 建立统一日志字段规范
* 把关键字段校验纳入上线要求

### follow_up

* 最基础的日志规范应包含哪些字段
* 如何推动业务配合改造

## Q109

* role: devops
* category: scenario
* difficulty: easy
* tags: 环境一致性, 配置管理, 发布失败, 排查

### question

测试环境通过但生产发布失败，怀疑环境不一致，你会怎么验证

### answer_points

* 先比对镜像版本与配置来源
* 检查依赖服务网络权限和资源规格
* 识别是否有人为手工改动
* 沉淀环境清单和自动比对机制

### follow_up

* 哪些差异常被忽略
* 如何降低手工改配置的概率

## Q110

* role: devops
* category: scenario
* difficulty: easy
* tags: 变更管理, 配置管理, 审计, 发布治理

### question

团队经常直接在线上手工改配置且没有记录，你会怎么治理

### answer_points

* 先把线上手改风险和案例说清楚
* 建立统一配置入口和审批留痕
* 限制直接登录改配置权限
* 通过审计和比对发现绕过行为

### follow_up

* 完全禁止手工变更现实吗
* 紧急场景下如何留出受控通道
