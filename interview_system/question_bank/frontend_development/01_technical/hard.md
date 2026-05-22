## Q065

* role: frontend_development
* category: technical
* difficulty: hard
* tags: 前端架构, 状态管理, 大型应用

### question

在大型前端应用中，状态管理为什么常常会演变成架构问题，而不仅仅是“选哪个库”的问题？

### answer_points

* 状态管理会影响组件边界、数据流方向和渲染范围
* 大量共享状态如果组织不当，很容易带来耦合和难以追踪的问题
* 方案选择应结合业务复杂度、团队习惯和可维护性，而不是追新
* 真正难点通常在状态边界设计，而非工具本身

### follow_up

* 为什么状态放得过高会影响性能和维护性？
* 状态管理设计和组件拆分之间有什么关系？

## Q066

* role: frontend_development
* category: technical
* difficulty: hard
* tags: React, 渲染调度, Fiber

### question

从架构理解上看，React Fiber 的调度能力对复杂前端应用意味着什么？

### answer_points

* 它让渲染更新可以更细粒度地被拆分和调度
* 复杂页面里能更好地处理优先级和交互响应体验
* 它帮助 React 在大规模更新场景下更具可控性
* 理解这层机制有助于认识为什么某些渲染表现并非“同步立刻完成”

### follow_up

* 为什么交互优先级在复杂前端应用里很重要？
* 调度能力增强为什么不等于业务代码就一定高性能？

## Q067

* role: frontend_development
* category: technical
* difficulty: hard
* tags: Vue, 响应式系统, 性能边界

### question

在复杂 Vue 应用里，响应式系统本身可能带来哪些性能边界和设计取舍？

### answer_points

* 状态依赖过多时，更新传播范围可能扩大
* 深层嵌套对象和高频更新数据更容易暴露响应式成本
* 架构上需要关注状态拆分、只读边界和计算属性使用方式
* 响应式便利性和性能可控性之间通常需要平衡

### follow_up

* 为什么“所有数据都做成响应式”未必是最优策略？
* 你会如何判断某块状态是否不该继续放在响应式系统里？

## Q068

* role: frontend_development
* category: technical
* difficulty: hard
* tags: SSR, Hydration, 前后端协同

### question

SSR 带来的核心价值和复杂度分别是什么？为什么它不是所有项目的默认答案？

### answer_points

* SSR 可改善首屏直出体验和某些 SEO 场景
* 它也会引入服务端渲染、数据预取和 hydration 一致性问题
* 部署、缓存和故障排查复杂度通常比纯 CSR 更高
* 是否采用要结合内容形态、业务目标和团队能力评估

### follow_up

* Hydration 不一致通常会带来什么问题？
* 中后台系统为什么未必值得为 SSR 付出额外复杂度？

## Q069

* role: frontend_development
* category: technical
* difficulty: hard
* tags: SSG, 内容站点, 构建策略

### question

如果内容站点页面很多，但更新频率不一致，你会如何理解 SSG 与增量生成这类方案的取舍？

### answer_points

* SSG 适合在构建期生成稳定页面，获得较好的首屏和分发效率
* 页面量大或更新频繁时，全量重构建成本会上升
* 增量生成可缓解构建压力，但会引入更新一致性和缓存管理问题
* 方案选择要结合内容更新模式和平台发布能力

### follow_up

* 为什么“页面静态化”并不自动意味着运维更简单？
* 内容频繁更新时，哪类页面最适合优先保留静态化？

## Q070

* role: frontend_development
* category: technical
* difficulty: hard
* tags: 工程化, Monorepo, 依赖治理

### question

Monorepo 在大型前端团队里通常能解决哪些问题？它又会带来哪些新挑战？

### answer_points

* 它有助于统一依赖、共享代码和提升跨包协作效率
* 对组件库、工具链和多应用协同开发很有帮助
* 但也会带来构建速度、权限边界和发布管理复杂度
* 没有清晰分层和治理时，Monorepo 也可能演变成更大的单体

### follow_up

* 为什么 Monorepo 成功与否很大程度取决于治理而不是目录结构？
* 什么情况下多仓库反而更合适？

## Q071

* role: frontend_development
* category: technical
* difficulty: hard
* tags: 微前端, 组织协作, 架构取舍

### question

微前端架构在大型组织里最核心的价值和成本分别是什么？

### answer_points

* 价值在于帮助多团队按业务边界独立演进和发布
* 成本在于运行时集成、共享依赖、路由和样式隔离更复杂
* 还会带来平台治理、监控统一和用户体验一致性挑战
* 微前端更像组织协作问题的技术回应，而不是单纯技术升级

### follow_up

* 为什么微前端最常在组织复杂度上体现价值？
* 什么情况下微前端可能只是把问题从代码层转到治理层？

## Q072

* role: frontend_development
* category: technical
* difficulty: hard
* tags: 组件库, 设计系统, 工程平台

### question

设计一个企业级组件库时，为什么不能只关注“组件长什么样”？

### answer_points

* 组件库还要解决 API 设计、可扩展性和一致性问题
* 需要考虑主题化、可访问性、文档和测试体系
* 与设计系统、业务场景和版本管理也密切相关
* 真正难点常在长期维护和跨团队落地，而不只是初始开发

### follow_up

* 为什么组件库 API 设计不合理会长期拖累业务开发？
* 组件库和设计系统之间通常是什么关系？

## Q073

* role: frontend_development
* category: technical
* difficulty: hard
* tags: 包体积治理, 工程化, 资源优化

### question

在一个持续迭代的大型前端项目中，包体积治理为什么更像长期机制，而不是一次性优化？

### answer_points

* 包体积会随着功能增长和依赖引入持续膨胀
* 如果没有准入规则和分析机制，优化效果很容易被后续改动抵消
* 包体积治理需要和依赖治理、代码分割、构建分析一起推进
* 长期机制比单次压缩更能保证可持续收益

### follow_up

* 为什么很多项目“优化一次后很快又变大”？
* 包体积治理通常要配哪些日常观测能力？

## Q074

* role: frontend_development
* category: technical
* difficulty: hard
* tags: 性能指标, Web性能, 监控体系

### question

如果让你从产品视角解释 LCP、CLS、INP 这类指标的意义，你会怎么把它们和真实用户体验关联起来？

### answer_points

* LCP 更偏向用户感知的主要内容何时可见
* CLS 反映页面是否在加载过程中频繁跳动
* INP 更关注用户交互后的响应流畅度
* 这些指标能帮助把“前端性能”从抽象概念转成可观察的体验问题

### follow_up

* 为什么只看白屏时间并不足以代表页面体验？
* 指标好看但用户仍觉得慢，通常还可能是什么问题？

## Q075

* role: frontend_development
* category: technical
* difficulty: hard
* tags: 前端监控, 日志闭环, 稳定性治理

### question

前端监控系统为什么不能只做到“报错上报”？一个更完整的闭环通常还需要什么？

### answer_points

* 仅上报错误并不能自动帮助团队完成定位和修复
* 更完整的闭环还需要用户环境、页面上下文、版本信息和行为链路
* 还要有告警分级、归因分析和问题流转机制
* 监控最终目的是推动稳定性提升，而不是堆积日志

### follow_up

* 为什么前端错误监控常常会面临噪声很多的问题？
* 版本信息在问题定位里为什么很关键？

## Q076

* role: frontend_development
* category: technical
* difficulty: hard
* tags: 白屏监控, 稳定性, 线上故障

### question

白屏监控为什么在前端稳定性建设里很重要？它和普通错误上报有什么不同？

### answer_points

* 白屏问题不一定有明确 JS 异常，但会直接影响用户可用性
* 普通错误上报更多关注脚本层异常，白屏还要结合渲染结果判断
* 它要求更贴近用户真实页面状态，而不是只依赖日志
* 做好白屏监控能更早发现严重但隐蔽的线上故障

### follow_up

* 为什么有些白屏问题单看错误堆栈很难发现？
* 白屏监控常需要结合哪些前端信号？

## Q077

* role: frontend_development
* category: technical
* difficulty: hard
* tags: 低代码, Schema驱动, 前端架构

### question

Schema 驱动页面和低代码思想在前端项目里适合什么场景？它们的边界通常在哪里？

### answer_points

* 适合表单、配置页面、运营页面等结构相对稳定、模式明显的场景
* 可以提升复用效率和交付速度，减少重复页面开发
* 但复杂交互和高定制页面通常不适合完全抽象成统一 Schema
* 设计边界时要避免为了抽象而牺牲可维护性和可调试性

### follow_up

* 为什么低代码方案最怕抽象过度？
* 你会如何判断某类页面是否值得做 Schema 化？

## Q078

* role: frontend_development
* category: technical
* difficulty: hard
* tags: 权限系统, 路由菜单, 中后台架构

### question

中后台前端的权限系统为什么往往不只是“路由守卫 + 按钮权限”这么简单？

### answer_points

* 权限通常还会影响菜单结构、页面可配置项和数据可见范围
* 不同角色下页面行为、入口和交互路径都可能不同
* 前端需要和后端、产品定义共同建立统一权限模型
* 权限系统做不好会直接影响可维护性和用户体验

### follow_up

* 为什么动态路由和动态菜单常会一起设计？
* 权限系统最容易在哪些地方出现“看似能用但长期难维护”？

## Q079

* role: frontend_development
* category: technical
* difficulty: hard
* tags: 多端架构, 代码复用, 设计取舍

### question

如果一个团队同时要支持 PC、H5 和多端接入，你会如何理解“代码复用”和“体验差异化”之间的取舍？

### answer_points

* 多端复用能减少重复开发，但不能忽略端能力和交互习惯差异
* 适合抽象复用的往往是业务逻辑、状态和部分基础组件
* 具体视图层和交互细节有时需要保留端差异
* 设计时要兼顾长期维护成本和用户体验质量

### follow_up

* 为什么“一套代码跑所有端”并不一定是最优目标？
* 多端项目最适合优先抽象哪一层？

## Q080

* role: frontend_development
* category: technical
* difficulty: hard
* tags: 设计令牌, CSS架构, 主题系统

### question

设计令牌在大型前端系统中的价值是什么？它为什么不只是换个变量名？

### answer_points

* 设计令牌帮助把颜色、间距、字号等视觉决策做结构化沉淀
* 它能提升设计和代码之间的一致性
* 对主题切换、设计系统演进和跨端统一都有帮助
* 真正价值在于构建设计语言的可维护基础

### follow_up

* 为什么设计令牌常常和组件库一起推进？
* 设计令牌落地失败通常卡在哪些环节？

## Q081

* role: frontend_development
* category: technical
* difficulty: hard
* tags: 前端安全, CSP, 安全治理

### question

从前端工程角度看，为什么安全治理不应只停留在“开发时注意 XSS”？

### answer_points

* 真正的前端安全还涉及资源加载、第三方脚本、权限边界和发布链路
* CSP、依赖治理和安全配置也会影响风险面
* 安全问题很多时候不是单个组件代码能完全解决的
* 更有效的方式是把安全要求纳入工程和平台能力中

### follow_up

* 为什么第三方脚本是前端安全治理里的重要风险点？
* 安全治理和工程化平台之间通常怎么协作？

## Q082

* role: frontend_development
* category: technical
* difficulty: hard
* tags: Web Worker, 主线程, 性能治理

### question

Web Worker 在前端性能治理里通常解决什么问题？它的边界在哪里？

### answer_points

* Web Worker 可把部分耗时计算移出主线程，减少界面卡顿
* 它适合纯计算或数据处理场景，不适合直接操作 DOM
* Worker 之间通信也有成本，不是所有任务都值得迁移
* 使用时要权衡收益、复杂度和可维护性

### follow_up

* 为什么把所有计算都搬进 Worker 并不现实？
* 什么时候 Worker 带来的通信成本会抵消收益？

## Q083

* role: frontend_development
* category: technical
* difficulty: hard
* tags: 内存泄漏, SPA, 稳定性

### question

单页应用为什么更容易暴露内存泄漏问题？从前端角度通常要关注哪些来源？

### answer_points

* 单页应用运行时间长，页面切换不会完全刷新环境
* 未清理的事件监听、定时器、缓存引用和闭包都可能积累
* 大型状态树和第三方库也可能成为泄漏来源
* 内存问题往往会逐步放大成卡顿和崩溃，而不是立刻显现

### follow_up

* 为什么组件卸载时的清理逻辑特别关键？
* 内存泄漏和“偶发卡顿”之间可能有什么关系？

## Q084

* role: frontend_development
* category: technical
* difficulty: hard
* tags: CI/CD, 构建缓存, 工程效率

### question

大型前端项目的构建优化为什么不只是“换更快的工具”，还要关注缓存、依赖和流水线设计？

### answer_points

* 构建耗时往往由依赖规模、任务划分和无效重复工作共同决定
* 构建缓存能减少重复编译，但前提是依赖和输入边界清晰
* 流水线设计会影响并行度、失败反馈速度和资源利用率
* 构建优化最终目标是提升团队开发和发布效率，而不是单次跑分更快

### follow_up

* 为什么没有清晰模块边界时，构建缓存也很难真正高效？
* 构建优化应该关注哪些日常可观测指标？

## Q085

* role: frontend_development
* category: technical
* difficulty: hard
* tags: 兼容性, 降级策略, 前端架构

### question

在需要兼顾新旧浏览器的企业项目里，为什么兼容性策略应尽量前置，而不是出问题后再补？

### answer_points

* 兼容性问题常涉及语法、样式、API 和交互行为多个层面
* 如果前期不明确浏览器支持范围，后期补救成本会很高
* 工程配置、Polyfill 和测试策略都依赖兼容目标提前确定
* 兼容性本质上是产品范围和工程成本的共同约束

### follow_up

* 为什么兼容性目标不清会直接影响构建和测试策略？
* 什么场景下更适合明确放弃某些老旧环境支持？

## Q086

* role: frontend_development
* category: technical
* difficulty: hard
* tags: 可访问性, 设计系统, 企业产品

### question

如果要把可访问性真正纳入组件体系和设计系统，你觉得最关键的不是“补文档”，而是什么？

### answer_points

* 最关键的是把可访问性要求内建进组件 API 和默认行为中
* 仅靠使用方自觉很难长期保证一致性
* 还需要配套设计规范、测试和验收机制
* 这样可访问性才能成为系统能力，而不是临时修补项

### follow_up

* 为什么组件层做对了，比业务页面逐个补更有价值？
* 可访问性测试在组件库阶段通常能带来什么收益？

## Q087

* role: frontend_development
* category: technical
* difficulty: hard
* tags: BFF, 数据获取, 前后端协作

### question

从前端架构角度看，什么时候会开始需要 BFF 或中间聚合层，而不只是让前端直接调多个接口？

### answer_points

* 当页面需要聚合多个后端能力且编排复杂时，前端直接编排成本会升高
* 多端复用、权限处理和接口稳定性要求也会推动中间层出现
* BFF 有助于收敛接口形态，但也会增加服务端协作和治理成本
* 是否引入应基于复杂度和收益，而不是为架构而架构

### follow_up

* 为什么多端接入场景更容易推动 BFF 出现？
* 什么情况下前端直接组合接口仍然是更简单的选择？

## Q088

* role: frontend_development
* category: technical
* difficulty: hard
* tags: 运行时配置, 多环境, 前端部署

### question

大型前端项目为什么要区分“构建时配置”和“运行时配置”？这背后反映了什么工程问题？

### answer_points

* 构建时配置更适合参与打包和编译阶段的能力控制
* 运行时配置更适合部署后动态调整环境或业务参数
* 两者混用容易导致发布灵活性和可维护性下降
* 区分它们有助于提升多环境部署和灰度能力

### follow_up

* 为什么有些配置如果写死在构建阶段，会影响发布效率？
* 运行时配置通常要注意哪些安全边界？

## Q089

* role: frontend_development
* category: technical
* difficulty: hard
* tags: 数据获取, 缓存策略, 状态同步

### question

在大型前端应用里，远程数据获取为什么会成为架构问题，而不仅仅是“在哪里发请求”？

### answer_points

* 它会影响缓存策略、状态同步、错误处理和页面切换体验
* 同一份数据被多个页面复用时，重复请求和一致性问题会放大
* 数据获取设计还与 SSR、预取、权限和降级策略相关
* 需要从全局视角设计，而不是页面各自为战

### follow_up

* 为什么远程数据和本地 UI 状态通常不应该完全混为一体？
* 数据获取层设计不清晰时最容易出现什么问题？

## Q090

* role: frontend_development
* category: technical
* difficulty: hard
* tags: 灰度发布, 静态资源, 稳定性

### question

前端灰度发布为什么不只是“让一部分用户先看到新页面”，还会涉及静态资源、缓存和版本一致性问题？

### answer_points

* 前端页面和静态资源往往以版本组合形式工作
* 灰度阶段若 HTML、JS、接口约定或缓存版本错位，容易出现线上异常
* CDN 缓存、资源命名和回滚策略都会影响灰度稳定性
* 因此前端灰度设计必须从整条交付链路考虑

### follow_up

* 为什么前端灰度常常比后端灰度更受缓存影响？
* 回滚策略为什么要和静态资源版本设计一起考虑？

## Q091

* role: frontend_development
* category: technical
* difficulty: hard
* tags: 稳定性指标, 前端治理, 质量平台

### question

如果你要为前端团队建立一套长期稳定性指标体系，你会优先关注哪些维度？

### answer_points

* 会优先关注错误率、白屏率、核心页面性能和关键链路成功率
* 还应关注版本回退情况、告警噪声和问题修复时效
* 指标体系要能支撑治理优先级，而不是只做展示看板
* 设计时应和业务价值、用户体验及团队行动闭环关联

### follow_up

* 为什么稳定性指标不能只关注 JS 报错数量？
* 哪类指标最能帮助团队判断治理是否真正有效？

## Q092

* role: frontend_development
* category: technical
* difficulty: hard
* tags: 技术债, 架构治理, 长期演进

### question

你如何理解前端技术债？为什么技术债治理通常不只是“重构一下代码”？

### answer_points

* 技术债通常体现在架构边界混乱、重复逻辑、工具缺失和发布风险累积
* 它会拖慢迭代效率、放大线上问题和增加团队协作成本
* 治理通常需要结合规范、工具、监控和组织协作一起推进
* 单次重构只能解决局部问题，长期机制才决定技术债是否会再次累积

### follow_up

* 为什么技术债很容易在业务高速迭代中再次累积？
* 你会如何判断哪些技术债最值得优先处理？
