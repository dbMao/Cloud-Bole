## Q163

* role: frontend_development
* category: behavioral
* difficulty: easy
* tags: 需求沟通, 产品协作, 执行力

### question

当产品需求频繁变动时，你通常会如何和产品沟通，避免自己反复返工却说不清原因？

### answer_points

* 先确认变动是核心需求变化还是细节调整
* 及时说明变更对排期、实现和测试的影响
* 将确认结果沉淀成明确的需求结论，减少口头反复
* 保持合作姿态，但要让对方理解变更成本

### follow_up

* 为什么需求变更问题经常不是“谁态度不好”，而是信息没对齐？
* 你会如何确认本轮需求已经真正稳定？

## Q164

* role: frontend_development
* category: behavioral
* difficulty: easy
* tags: 联调协作, 后端沟通, 问题处理

### question

后端接口经常不稳定时，你会如何和后端同学配合，而不是让联调一直卡住？

### answer_points

* 先收集清晰样例，说明请求条件、响应差异和影响范围
* 区分是接口错误、字段变更还是环境问题
* 在联调期间尽量准备 mock 或适配方案减少阻塞
* 事后推动双方建立更稳定的接口协作方式

### follow_up

* 为什么联调问题最怕只说“接口不对”而没有样例？
* 什么情况下前端适合先做临时适配，什么情况下不适合？

## Q165

* role: frontend_development
* category: behavioral
* difficulty: easy
* tags: 设计沟通, 还原度, 协作习惯

### question

设计同学对页面还原要求很高，你会如何保证沟通顺畅而不是来回拉扯？

### answer_points

* 在开发前先对关键交互、尺寸和边界情况做确认
* 对有歧义的地方主动用样例或原型快速对齐
* 在实现过程中尽早同步中间结果，减少最后集中返工
* 对确实存在技术限制的地方及时说明，不等到上线前才提

### follow_up

* 为什么前端和设计的很多分歧本质上是“预期不一致”？
* 什么时候应推动设计稿规范本身改进？

## Q166

* role: frontend_development
* category: behavioral
* difficulty: easy
* tags: 测试协作, 交付质量, 问题闭环

### question

你会如何和测试同学协作，帮助前端交付质量更稳定？

### answer_points

* 提前同步改动范围、风险点和重点回归路径
* 对复杂交互或隐性逻辑给出必要说明和复现方式
* 遇到问题时快速定位是前端逻辑、接口还是环境因素
* 修复完成后及时闭环，避免问题长时间挂起

### follow_up

* 为什么测试协作不是等提了 bug 再沟通？
* 前端给测试提供什么信息最能提升效率？

## Q167

* role: frontend_development
* category: behavioral
* difficulty: easy
* tags: 时间压力, 代码质量, 取舍意识

### question

在排期很紧的情况下，你会如何平衡“尽快上线”和“保证代码质量”？

### answer_points

* 先区分必须守住的底线和可以后续补强的部分
* 对高风险点优先做必要校验和保护
* 把取舍透明地同步给相关方，而不是自己硬扛
* 上线后及时补齐技术债，而不是永久搁置

### follow_up

* 什么问题你会坚持不能为了赶时间而放过？
* 为什么很多技术债都是在“先上线再说”中积累起来的？

## Q168

* role: frontend_development
* category: behavioral
* difficulty: easy
* tags: 线上问题, 责任意识, 应急处理

### question

如果线上出现一个你负责页面的问题，你会如何处理？

### answer_points

* 第一时间确认影响范围并尝试止损
* 主动同步相关同学，而不是等别人来找
* 明确说明当前状态、原因判断和下一步动作
* 事后补充复盘，避免同类问题再次发生

### follow_up

* 为什么出现问题后第一反应不应是“先别告诉别人”？
* 你会如何判断是否需要立刻回滚？

## Q169

* role: frontend_development
* category: behavioral
* difficulty: easy
* tags: 任务拆分, 多人协作, 工程规范

### question

在多人协作的前端项目里，你会如何让自己的任务拆分和提交方式更利于团队合作？

### answer_points

* 尽量按清晰功能边界拆分任务，减少彼此冲突
* 保持提交粒度合理，方便 review 和回溯
* 及时同步公共模块改动，避免他人踩坑
* 遵守团队约定的代码规范和目录边界

### follow_up

* 为什么任务拆分方式会直接影响协作成本？
* 什么样的提交方式最容易让 review 变得困难？

## Q170

* role: frontend_development
* category: behavioral
* difficulty: easy
* tags: 文档沉淀, 组件说明, 团队协作

### question

你平时会如何沉淀组件使用说明、接口约定和页面开发注意事项？

### answer_points

* 在开发过程中同步记录，而不是等项目结束后再补
* 优先沉淀高频复用内容和容易误用的边界
* 让文档结构统一，便于别人快速查找
* 把文档作为协作工具，而不是形式任务

### follow_up

* 为什么很多团队有文档却还是总问重复问题？
* 什么样的文档最容易真正被团队使用？

## Q171

* role: frontend_development
* category: behavioral
* difficulty: easy
* tags: 学习能力, 新技术, 项目适应

### question

如果项目突然引入了你不熟悉的框架或工具，你通常会如何快速跟上？

### answer_points

* 先抓住项目里最相关的核心概念和使用场景
* 通过真实代码和小范围修改快速建立理解
* 主动向熟悉的同学请教关键边界和常见坑
* 学习过程中优先关注“如何在项目里正确使用”，而不是只看概念

### follow_up

* 为什么只看教程但不结合项目代码往往学得很慢？
* 你会如何判断自己是否已经能独立使用这个能力？

## Q172

* role: frontend_development
* category: behavioral
* difficulty: easy
* tags: 临时需求, 优先级管理, 沟通

### question

当业务方频繁插入临时需求时，你会如何安排优先级并和团队对齐？

### answer_points

* 先判断临时需求的真实紧急程度和影响范围
* 把当前排期和被打断的成本说明清楚
* 和负责人确认优先级变化，而不是自己单独决定
* 对临时需求做记录，避免长期吞噬正常节奏

### follow_up

* 为什么“谁催得最急就先做谁”通常不是最优策略？
* 临时需求长期过多说明了什么问题？

## Q173

* role: frontend_development
* category: behavioral
* difficulty: easy
* tags: Code Review, 团队协作, 质量意识

### question

面对别人的 Code Review 意见，你通常会如何处理？

### answer_points

* 先理解对方关注的是逻辑、规范还是可维护性问题
* 对合理意见及时修改，对有分歧的地方用事实和场景沟通
* 把 Review 当成提升代码质量和团队认知一致性的过程
* 避免把 Review 变成情绪对抗

### follow_up

* 为什么高质量 Review 不只是“挑错”？
* 遇到分歧时怎样沟通更容易收敛？

## Q174

* role: frontend_development
* category: behavioral
* difficulty: easy
* tags: 复盘意识, 问题总结, 成长习惯

### question

做完一个复杂需求或处理完一次线上问题后，你会如何进行简单复盘？

### answer_points

* 回顾哪些地方判断正确，哪些地方本可以更早发现问题
* 总结可以复用的经验和需要沉淀的规则
* 把结论反馈到文档、组件或流程中
* 让复盘服务于下次做得更稳，而不是停留在感想层面

### follow_up

* 为什么复盘如果不落到行动项上，价值会很有限？
* 你会优先沉淀哪类可复用经验？
