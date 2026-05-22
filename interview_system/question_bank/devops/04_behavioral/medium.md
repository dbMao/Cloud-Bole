## Q175

* role: devops
* category: behavioral
* difficulty: medium
* tags: 流程推动, CI/CD, 跨团队协作, 平台治理

### question

如果你要推动多个团队采用统一 CI/CD 标准，但大家习惯差异很大，你会怎么推进

### answer_points

* 先识别共性流程和高频痛点
* 从少数试点团队验证价值
* 用模板和平台降低迁移成本
* 通过数据和案例扩大影响而非强推

### follow_up

* 试点团队该怎么选
* 统一标准时最容易踩什么坑

## Q176

* role: devops
* category: behavioral
* difficulty: medium
* tags: 变更管理, 审批流, 风险控制, 协作

### question

开发团队觉得审批拖慢速度，而你认为关键环境必须保留控制，你会如何平衡

### answer_points

* 先按风险等级拆分不同审批要求
* 能自动化判断的尽量前置
* 关键变更保留人工把关
* 用事故数据和效率数据共同讨论

### follow_up

* 如何定义低风险变更
* 审批优化后你会看哪些指标

## Q177

* role: devops
* category: behavioral
* difficulty: medium
* tags: 可观测性, 推动落地, 协作, 平台工程

### question

业务研发不愿意补监控和埋点，你会如何争取他们配合

### answer_points

* 先用真实发布问题说明缺失成本
* 把接入改造成低门槛模板
* 和业务一起定义最小必需指标
* 在重要项目中建立示范案例

### follow_up

* 如果业务还是认为收益不明显怎么办
* 平台能提供哪些默认能力降低阻力

## Q178

* role: devops
* category: behavioral
* difficulty: medium
* tags: 事故复盘, 跨团队协作, 沟通协调, 稳定性

### question

一次事故涉及开发、测试、平台多个团队，你会怎样主持复盘

### answer_points

* 先聚焦事实时间线而非追责
* 区分直接原因和系统性问题
* 把行动项落实到负责人和截止时间
* 跟踪整改直到验证完成

### follow_up

* 如何让复盘讨论不跑偏
* 什么情况下需要升级到管理层跟进

## Q179

* role: devops
* category: behavioral
* difficulty: medium
* tags: 优先级管理, 平台工程, 沟通, 需求治理

### question

平台团队人手有限，但需求很多，你会如何管理外部预期

### answer_points

* 公开透明说明优先级原则
* 把通用能力优先于单点定制
* 给出分阶段计划与时间预期
* 必要时引导业务用临时方案过渡

### follow_up

* 哪些信息需要定期同步给外部团队
* 如何拒绝需求而不伤合作关系

## Q180

* role: devops
* category: behavioral
* difficulty: medium
* tags: 应急变更, 流程治理, 风险控制, 协作

### question

某业务总想走人工 hotfix，不愿意进入标准流程，你会如何处理

### answer_points

* 先理解其频繁 hotfix 的业务原因
* 用数据说明人工通道的风险成本
* 提供更快但受控的应急流程
* 事后推动根因治理减少同类诉求

### follow_up

* 如何区分合理应急和流程绕行
* 如果对方级别很高你怎么沟通

## Q181

* role: devops
* category: behavioral
* difficulty: medium
* tags: 沟通协作, 流水线治理, 支持方式, 开发者体验

### question

业务同学看不懂流水线报错，只会说平台坏了，你会怎么帮助他们

### answer_points

* 先用业务能理解的语言解释报错层次
* 帮助区分代码问题环境问题平台问题
* 沉淀常见问题自助文档
* 推动错误信息更可读

### follow_up

* 你如何避免平台团队被纯咨询淹没
* 什么问题适合做成模板化帮助

## Q182

* role: devops
* category: behavioral
* difficulty: medium
* tags: 安全合规, 发布治理, 跨团队协作, 推动落地

### question

安全或合规团队提出新增发布要求，业务方强烈反对时，你会怎么协调

### answer_points

* 先把新要求翻译成业务影响与风险收益
* 能平台化自动化的尽量自动化
* 分阶段落地避免一次性冲击太大
* 让各方对例外和边界达成一致

### follow_up

* 如何处理合规要求本身不够清晰的情况
* 哪些要求最适合先做试点

## Q183

* role: devops
* category: behavioral
* difficulty: medium
* tags: 发布决策, 风险控制, 沟通协调, 原则性

### question

当你认为某次发布风险过高需要叫停，但项目负责人意见相反时，你会怎么处理

### answer_points

* 用客观数据和门禁规则表达判断
* 说明继续推进的具体风险与后果
* 如有必要升级到约定决策机制
* 保持对事不对人并给替代方案

### follow_up

* 怎样建立提前约定的叫停标准
* 你如何避免被认为只会保守

## Q184

* role: devops
* category: behavioral
* difficulty: medium
* tags: 职责边界, 事故响应, 协作治理, 平台工程

### question

跨团队事故里职责边界很模糊，你会如何推动明确 owner

### answer_points

* 从流程节点倒推谁负责输入和决策
* 把 owner 写进 runbook 和值班制度
* 通过演练检验边界是否可执行
* 发现空白责任及时补齐

### follow_up

* 哪些职责最容易被遗漏
* 边界冲突时谁来拍板更合适

## Q185

* role: devops
* category: behavioral
* difficulty: medium
* tags: 培训赋能, 开发者体验, 平台工程, 规范建设

### question

新人接入平台经常踩同样的坑，你会如何改进 onboarding

### answer_points

* 先收集高频问题和失败点
* 提供最小可运行模板和接入清单
* 把易错项做成默认配置或校验
* 通过 office hour 或文档降低学习成本

### follow_up

* 如何衡量 onboarding 是否变好了
* 文档和平台护栏哪个更先做

## Q186

* role: devops
* category: behavioral
* difficulty: medium
* tags: 优先级管理, 平台治理, 团队协作, 持续改进

### question

平台团队总在救火，长期治理做不下去，你会如何调整工作方式

### answer_points

* 先区分可避免救火和必须响应事件
* 为治理工作预留稳定投入比例
* 把高频问题产品化而不是重复人工处理
* 定期复盘投入产出向上沟通

### follow_up

* 如何争取治理时间不被挤掉
* 哪些救火最适合转成平台能力
