## Q175

* role: frontend_development
* category: behavioral
* difficulty: medium
* tags: 规范推动, 工程治理, 团队协作

### question

团队长期缺少统一前端规范，导致代码风格、目录结构和组件写法差异很大，你会如何推动规范真正落地？

### answer_points

* 先从高频问题和明显痛点入手，避免规范过大过空
* 用工具和流程把规范落进日常开发，而不是只发文档
* 对新增代码优先收紧要求，存量部分分阶段治理
* 通过案例说明规范能减少返工和协作成本

### follow_up

* 为什么规范最怕“大家都同意，但没人真正执行”？
* 你会如何平衡规范约束和开发效率？

## Q176

* role: frontend_development
* category: behavioral
* difficulty: medium
* tags: 联调冲突, 后端协作, 问题推进

### question

联调阶段后端接口经常变化，研发双方都觉得是对方拖慢了进度，你会如何帮助问题回到“合作解决”而不是相互指责？

### answer_points

* 先把变更点、影响范围和责任边界整理成清晰事实
* 区分是文档问题、实现问题还是环境问题
* 推动建立接口变更通知、联调样例和统一验收方式
* 在解决当前问题的同时，让后续协作有机制可依

### follow_up

* 为什么联调问题如果没有事实清单很容易变成情绪对抗？
* 你会如何让双方都感受到流程改进的收益？

## Q177

* role: frontend_development
* category: behavioral
* difficulty: medium
* tags: 需求冲突, 技术方案, 沟通表达

### question

产品希望页面快速上线，但你认为当前方案在可维护性和后续扩展上问题很大，你会如何沟通？

### answer_points

* 先用业务能理解的语言说明当前方案的长期代价
* 给出可落地的折中方案，而不是只否定需求
* 区分必须现在解决的问题和可以后续补上的部分
* 让取舍建立在信息充分基础上，而不是个人好恶

### follow_up

* 为什么只说“这样写不优雅”通常说服不了产品？
* 折中方案设计时最需要注意什么？

## Q178

* role: frontend_development
* category: behavioral
* difficulty: medium
* tags: 组件库推广, 平台落地, 组织推动

### question

你们已经做了组件库，但很多业务团队仍然喜欢自己写一套，你会如何推动组件库真正被使用？

### answer_points

* 先找出他们不愿意接入的真实原因，是体验差、能力不够还是接入成本高
* 优先补齐高频场景和文档示例，让组件库更贴近业务需要
* 对新需求和通用场景逐步建立使用约束
* 用真实收益证明价值，而不是单靠行政要求

### follow_up

* 为什么组件库落地最怕“维护者觉得好，业务觉得不好用”？
* 什么情况下强制推广反而会适得其反？

## Q179

* role: frontend_development
* category: behavioral
* difficulty: medium
* tags: 测试协作, 质量提升, 发布稳定性

### question

如果测试同学总觉得前端改动“问题很多、很难测”，你会如何改进协作方式？

### answer_points

* 提前同步改动范围、风险点和重点验证路径
* 给复杂交互提供明确的复现方式和使用说明
* 对高频问题沉淀用例和自动化能力，而不是每次都手工重复
* 让测试参与前期风险识别，而不是只在提 bug 阶段介入

### follow_up

* 为什么测试介入越晚，很多问题越容易在后期集中暴露？
* 你会如何判断哪些路径最值得自动化覆盖？

## Q180

* role: frontend_development
* category: behavioral
* difficulty: medium
* tags: 技术债, 重构推进, 业务平衡

### question

你发现历史前端代码已经严重影响新需求开发效率，但业务又希望“先把功能做完”，你会如何推动适度重构？

### answer_points

* 先量化技术债对交付速度和问题率的实际影响
* 把重构切成小块，结合当前需求窗口逐步推进
* 选择对后续收益明显的区域优先处理
* 通过阶段性成果让业务和团队看到投入的价值

### follow_up

* 为什么技术债治理最怕“想一次改完”？
* 你会如何向业务方解释局部重构的必要性？

## Q181

* role: frontend_development
* category: behavioral
* difficulty: medium
* tags: 方案解释, 非前端沟通, 复杂抽象

### question

如果你设计了一个前端工程方案，但产品、测试和后端都觉得“听不懂”，你会如何重新组织表达？

### answer_points

* 先从问题和收益讲起，而不是从框架名词讲起
* 把复杂方案拆成角色能理解的影响点和行动项
* 用真实场景、样例和对比说明方案边界
* 确保沟通目标是建立共识，而不是证明自己技术更强

### follow_up

* 为什么技术沟通经常失败在“讲太多实现细节”？
* 怎么判断对方是真的理解了，而不是礼貌点头？

## Q182

* role: frontend_development
* category: behavioral
* difficulty: medium
* tags: 任务拆分, 多人协作, 项目推进

### question

多人并行开发一个复杂页面时，你会如何拆分任务，减少互相等待和代码冲突？

### answer_points

* 先按清晰边界拆成数据层、组件层、页面层或功能模块
* 对公共依赖和共享组件提前约定接口和完成顺序
* 保持任务粒度适中，既能并行也便于联调合并
* 在开发中持续同步进度，避免到最后才发现边界冲突

### follow_up

* 为什么复杂页面如果拆分不好，很容易最后“大家都做完了但合不起来”？
* 公共组件和业务页面的任务顺序通常怎么安排更稳妥？

## Q183

* role: frontend_development
* category: behavioral
* difficulty: medium
* tags: 灰度发布, 问题止损, 沟通管理

### question

灰度发布后用户反馈有问题，但短时间还不清楚根因，你会如何和产品、运营一起处理？

### answer_points

* 先确认影响范围和受影响用户特征，决定是否扩大或缩小灰度
* 及时同步当前信息和不确定部分，避免误传
* 在止损优先的前提下组织定位，不因追求立刻解释而拖慢处理
* 事后再补充完整原因和改进动作

### follow_up

* 为什么灰度问题处理时“是否继续放量”是关键决策点？
* 面对不确定根因时，沟通上最忌讳什么？

## Q184

* role: frontend_development
* category: behavioral
* difficulty: medium
* tags: 埋点推进, 跨团队协作, 规范建设

### question

埋点需求很多，但产品、数据和前端经常对不上口径，你会如何推动埋点协作流程更稳定？

### answer_points

* 先统一事件定义、字段含义和验收方式
* 把埋点设计前置到需求阶段，而不是上线前临时补
* 通过模板、文档和联调校验减少理解偏差
* 对高频问题做复盘，让流程持续优化

### follow_up

* 为什么埋点口径问题常常不是技术本身，而是协作机制问题？
* 你会如何判断埋点流程是否真的变稳了？

## Q185

* role: frontend_development
* category: behavioral
* difficulty: medium
* tags: Code Review, 团队规范, 质量文化

### question

如果团队 Code Review 常常流于形式，你会如何提升 Review 的有效性？

### answer_points

* 先明确 Review 重点，避免大家只盯格式问题
* 对高风险改动、公共模块和复杂逻辑加强重点审查
* 让 Review 意见更具体，帮助作者理解问题背景
* 通过示例和复盘形成更一致的 Review 标准

### follow_up

* 为什么 Review 只看代码风格很难真正提升质量？
* 什么类型的代码最值得优先投入更多 Review 精力？

## Q186

* role: frontend_development
* category: behavioral
* difficulty: medium
* tags: 优先级, 多任务并行, 团队协作

### question

当你同时有业务需求、线上问题、技术债和组件维护任务时，你会如何排序并和团队达成一致？

### answer_points

* 先按业务影响、稳定性风险和时间敏感度排序
* 对重要但不紧急的治理项预留明确时间，避免永远被挤掉
* 通过可见的排期和同步让团队理解取舍原因
* 动态调整时也要记录原因，避免优先级混乱

### follow_up

* 为什么很多团队的问题不是“不忙”，而是“忙但没有清晰优先级”？
* 你会如何让技术债任务在排期中更有存在感？
