## Q113

* role: frontend_development
* category: scenario
* difficulty: medium
* tags: 重复渲染, React性能, 排查思路

### question

某个 React 页面交互后明显卡顿，你怀疑组件重复渲染过多，会如何系统性定位？

### answer_points

* 先确认卡顿发生在何种交互路径和哪些组件区域
* 利用开发工具观察组件渲染次数和渲染链路
* 判断是状态放置位置不合理、props 变化过多还是上下文更新过大
* 再结合组件拆分、记忆化和状态收敛做针对性优化

### follow_up

* 为什么重复渲染问题常常和状态边界设计相关？
* 记忆化是不是一定值得加？

## Q114

* role: frontend_development
* category: scenario
* difficulty: medium
* tags: Vue性能, 响应式更新, 页面卡顿

### question

一个 Vue 页面在筛选条件变化时会整体卡顿，你会如何判断是响应式更新范围过大还是 DOM 渲染本身太重？

### answer_points

* 先区分卡顿发生在数据处理、响应式计算还是视图更新阶段
* 看是否有大型列表、复杂计算属性或深层依赖同时被触发
* 判断筛选条件变化是否导致整个页面状态树大范围联动
* 根据结果决定做状态拆分、计算缓存或渲染层优化

### follow_up

* 为什么筛选条件更新常常会放大页面响应式链路问题？
* 计算属性过重时通常会带来什么体验问题？

## Q115

* role: frontend_development
* category: scenario
* difficulty: medium
* tags: 首屏优化, 资源治理, 性能排查

### question

首屏性能长期不达标，你准备做系统性优化，第一轮会怎样拆解问题而不是直接列一堆优化手段？

### answer_points

* 先区分是网络传输、资源体积、脚本执行还是渲染阻塞问题
* 结合性能指标和请求瀑布确定主要瓶颈阶段
* 按页面类型、用户网络和设备环境区分问题优先级
* 再围绕主要瓶颈设计有收益验证的优化动作

### follow_up

* 为什么首屏优化必须先分阶段定位？
* 不同页面类型的首屏优化重点为什么可能不同？

## Q116

* role: frontend_development
* category: scenario
* difficulty: medium
* tags: 包体积膨胀, 构建分析, 依赖治理

### question

项目包体积持续膨胀，但团队每个人都觉得“我没加多少东西”，你会如何推动一次有效的体积治理？

### answer_points

* 先建立构建产物分析基线，明确增量主要来自哪里
* 区分第三方依赖、重复打包、业务代码和资源体积问题
* 对高价值优化点制定规则，如按需加载、依赖准入和共享复用
* 用持续观察和阈值机制防止体积问题反复回潮

### follow_up

* 为什么包体积问题很容易变成“每个人都觉得不是自己的锅”？
* 体积治理为什么需要机制而不是一次性清理？

## Q117

* role: frontend_development
* category: scenario
* difficulty: medium
* tags: 接口不稳定, 联调效率, 前后端协作

### question

后端接口字段频繁变更，导致联调效率很差，你会如何从前端工程和协作流程两个方面改进？

### answer_points

* 在工程上可引入类型约束、接口 mock 和统一数据适配层
* 在流程上推动接口文档、变更通知和联调验收机制
* 让接口变化先收敛在边界层，而不是影响所有页面
* 通过问题样例复盘推动双方形成更稳定的协作方式

### follow_up

* 为什么适配层能帮助减少接口波动影响面？
* 只靠文档而没有流程约束，为什么联调问题仍会反复出现？

## Q118

* role: frontend_development
* category: scenario
* difficulty: medium
* tags: 复杂表单, 重构, 组件设计

### question

某个复杂表单既有很多联动规则，又频繁改需求，导致维护成本越来越高，你会如何重构？

### answer_points

* 先梳理字段、联动规则和校验规则，把隐性逻辑显性化
* 拆分通用表单项、规则层和业务层，减少逻辑混杂
* 对高频可复用部分做配置化或组件化封装
* 重构目标应是提升可维护性，而不是追求一次性彻底推翻

### follow_up

* 为什么复杂表单问题常常是“状态、规则、视图”缠在一起？
* 什么情况下适合引入 Schema 化表单方案？

## Q119

* role: frontend_development
* category: scenario
* difficulty: medium
* tags: 内存泄漏, SPA, 性能排查

### question

单页应用在长时间使用后越来越卡，你怀疑是内存泄漏，会如何系统性定位？

### answer_points

* 先确定问题是否可稳定复现，并记录复现路径
* 使用性能与内存工具观察对象增长、事件监听和组件实例残留
* 判断泄漏来源是业务代码、缓存管理还是第三方库
* 修复后还要反复验证是否真的能稳定回收

### follow_up

* 为什么内存问题通常需要和具体用户路径一起分析？
* 第三方图表或编辑器为什么常是泄漏高发区？

## Q120

* role: frontend_development
* category: scenario
* difficulty: medium
* tags: Vite迁移, 工程升级, 风险控制

### question

如果要把一个老项目从 Webpack 迁到 Vite，你会如何评估迁移收益与风险？

### answer_points

* 先确认迁移目标是开发体验、构建速度还是工程简化
* 梳理现有插件、环境变量、路径别名和构建定制点
* 评估第三方依赖和历史代码对 ESM、构建行为的兼容风险
* 优先考虑渐进式迁移和试点，而不是一次性全量切换

### follow_up

* 为什么迁移前先明确目标很重要？
* 哪类老项目最容易在迁移时踩坑？

## Q121

* role: frontend_development
* category: scenario
* difficulty: medium
* tags: Vue升级, 框架迁移, 风险管理

### question

团队想把一个长期运行的 Vue2 项目升级到 Vue3，你会如何规划升级节奏？

### answer_points

* 先盘点核心依赖、历史插件和高风险页面
* 评估兼容方案、迁移辅助工具和是否需要分模块推进
* 为关键业务路径准备回归测试和灰度验证方案
* 升级目标不仅是“跑起来”，还要避免把旧问题带进新框架

### follow_up

* 为什么框架升级常常不是语法迁移这么简单？
* 什么情况下更适合先做局部试点？

## Q122

* role: frontend_development
* category: scenario
* difficulty: medium
* tags: 埋点治理, 数据口径, 协作机制

### question

埋点数据长期存在漏数和重复上报问题，你会如何做一次比较完整的治理？

### answer_points

* 先明确埋点事件定义、上报时机和链路边界
* 找出问题集中在哪类页面、事件或交互模式
* 在前端实现里梳理统一埋点触发和去重策略
* 同时推动产品、数据和前端统一埋点文档与验收流程

### follow_up

* 为什么埋点治理不能只改前端代码？
* 事件定义不清晰会如何影响后续分析结论？

## Q123

* role: frontend_development
* category: scenario
* difficulty: medium
* tags: 灰度发布, 线上异常, 止损方案

### question

某次灰度发布后，部分用户反馈页面异常，但监控报错并不明显，你会如何做止损和定位？

### answer_points

* 先确认异常是否集中在某版本、某地区或某端环境
* 快速对比灰度版本与稳定版本的差异，必要时缩小灰度范围
* 从用户反馈、埋点和资源版本链路多维交叉验证问题位置
* 先确保影响不继续扩大，再逐步定位根因

### follow_up

* 为什么灰度问题有时监控不明显，但用户感知很强？
* 什么情况下应直接回滚而不是继续观察？

## Q124

* role: frontend_development
* category: scenario
* difficulty: medium
* tags: 大表格, 虚拟滚动, 中后台优化

### question

中后台页面里一个包含复杂单元格渲染和多列冻结的大表格卡顿严重，你会如何设计优化方案？

### answer_points

* 先拆分问题是数据量、渲染复杂度还是滚动联动计算导致
* 评估分页、虚拟滚动和列懒渲染等不同优化手段的适用性
* 对复杂单元格内容做组件边界和渲染次数优化
* 优化方案要兼顾交互需求，而不是只为了跑分牺牲可用性

### follow_up

* 为什么复杂表格优化常常不能只靠虚拟滚动？
* 冻结列和复杂交互为什么会让性能问题更棘手？

## Q125

* role: frontend_development
* category: scenario
* difficulty: medium
* tags: 权限系统, 路由菜单, 中后台设计

### question

如果你要设计一个动态权限系统，让菜单、路由和页面按钮都能随角色变化，你会如何组织前端层的结构？

### answer_points

* 先明确权限模型来源和前后端职责边界
* 将菜单配置、路由配置和按钮级权限能力做统一映射
* 保证页面渲染逻辑、导航能力和实际访问限制保持一致
* 结构设计应易于扩展和调试，避免后续角色一多就失控

### follow_up

* 为什么菜单和路由权限经常会出现不一致问题？
* 动态权限系统里最容易演变成技术债的部分是什么？

## Q126

* role: frontend_development
* category: scenario
* difficulty: medium
* tags: 组件库, 业务抽象, 重复建设

### question

团队多个项目都在重复造基础组件，但各自样式和 API 都不统一，你会如何推动组件库建设更落地？

### answer_points

* 先选高频、边界清晰的组件做试点，而不是一开始全量收编
* 通过设计系统、API 规范和示例文档统一使用方式
* 把组件库和业务需求反馈联动，避免做成脱离场景的“展示库”
* 还要规划版本管理、兼容策略和接入成本

### follow_up

* 为什么组件库建设最怕“只做组件，不做治理”？
* 什么情况下业务团队会抗拒接入组件库？

## Q127

* role: frontend_development
* category: scenario
* difficulty: medium
* tags: 多端复用, 架构抽象, 组件设计

### question

一个业务同时要做 PC 和 H5，团队希望尽量复用代码，你会如何决定哪些内容值得复用，哪些应分开实现？

### answer_points

* 优先复用业务逻辑、数据处理和部分基础能力
* 对交互差异明显、布局差异大的视图层保持适度独立
* 通过设计边界清晰的基础组件和适配层提升复用率
* 复用目标应服务维护效率，而不是机械追求代码共用率

### follow_up

* 为什么视图层往往比业务逻辑层更不适合强复用？
* 复用过度通常会带来哪些代价？

## Q128

* role: frontend_development
* category: scenario
* difficulty: medium
* tags: 测试体系, 回归保障, 发布质量

### question

项目经常在联调通过后上线又出问题，你会如何补强前端测试与发布前验证机制？

### answer_points

* 先梳理问题是高频回归点、核心流程缺测试还是环境差异导致
* 对关键页面和关键交互补充更稳定的自动化覆盖
* 在发布前增加类型检查、构建校验和关键路径验收
* 机制设计要聚焦高价值路径，而不是盲目追求覆盖率数字

### follow_up

* 为什么前端测试体系不能只靠手工回归？
* 自动化测试覆盖什么层级通常最划算？

## Q129

* role: frontend_development
* category: scenario
* difficulty: medium
* tags: 首屏加载, 代码分割, 请求链路

### question

某页面首屏不仅包体积大，而且初始化还依赖多个接口，你会如何综合设计优化方案？

### answer_points

* 先拆解静态资源加载和数据获取各自的瓶颈
* 把非关键模块和非首屏数据延后处理，降低首屏负担
* 对接口做并行、缓存或聚合优化，减少关键路径等待
* 优化方案应围绕用户最先感知的内容，而不是机械压缩所有东西

### follow_up

* 为什么首屏问题常常是“静态资源 + 接口链路”共同造成的？
* 哪些内容更适合延后加载而不影响用户感知？

## Q130

* role: frontend_development
* category: scenario
* difficulty: medium
* tags: 内存泄漏, 路由切换, 第三方库

### question

你发现 SPA 在某个图表页面来回切换几次后会明显变卡，你会如何判断是图表实例、事件订阅还是状态缓存导致的问题？

### answer_points

* 先缩小复现路径，确认问题是否集中在该页面和图表组件
* 观察页面切换后实例、事件监听和缓存对象是否持续增长
* 对第三方图表销毁逻辑和页面卸载逻辑做重点核查
* 修复时要验证切换多次后资源是否能稳定释放

### follow_up

* 为什么第三方图表和编辑器最容易成为内存问题来源？
* 仅仅“页面看起来被销毁”为什么不代表资源一定释放了？

## Q131

* role: frontend_development
* category: scenario
* difficulty: medium
* tags: 资源加载, CDN, 回滚策略

### question

静态资源 CDN 在部分地区缓存异常，导致用户加载混乱版本页面，你会如何处理并优化发布链路？

### answer_points

* 先确认异常地区、缓存节点和受影响资源类型
* 通过版本对比判断是否出现 HTML 与 JS 资源错配
* 根据影响面选择刷新缓存、切换资源或快速回滚
* 后续优化要关注文件指纹、缓存策略和发布顺序设计

### follow_up

* 为什么 HTML 和静态资源版本错位特别容易引发线上异常？
* CDN 缓存问题为什么常常表现为“部分用户异常”？

## Q132

* role: frontend_development
* category: scenario
* difficulty: medium
* tags: 微前端, 子应用接入, 工程治理

### question

如果团队准备引入微前端来整合多个老系统，你会如何评估这个方向是否真的值得做？

### answer_points

* 先确认当前痛点是团队协作、发布耦合还是技术栈混乱
* 评估微前端能否真正解决这些问题，而不是引入更复杂运行时
* 重点分析共享依赖、路由整合、样式隔离和监控统一难度
* 更适合先做小范围试点，再决定是否扩大

### follow_up

* 为什么微前端经常被拿来解决其实并非微前端的问题？
* 试点阶段最值得优先验证哪些点？

## Q133

* role: frontend_development
* category: scenario
* difficulty: medium
* tags: SEO, SSR, 技术选型

### question

某业务希望既提升首屏速度又改善搜索引擎收录，你会如何判断是否应引入 SSR，而不是继续纯 CSR？

### answer_points

* 先确认页面内容对 SEO 的真实依赖程度和首屏痛点来源
* 评估 SSR 带来的收益是否大于服务端复杂度增加
* 区分哪些页面适合 SSR，哪些页面保持 CSR 更简单
* 技术选型要结合业务类型和团队维护能力，而不是只看行业趋势

### follow_up

* 为什么不是所有页面都值得 SSR？
* 如果业务内容更新频繁，SSR 和 SSG 哪种更需谨慎评估？

## Q134

* role: frontend_development
* category: scenario
* difficulty: medium
* tags: 监控告警, 噪声治理, 稳定性

### question

前端错误告警很多，但团队已经开始忽视告警，你会如何优化监控和告警策略？

### answer_points

* 先区分高影响告警和低价值噪声，建立优先级体系
* 对重复性高、无行动价值的告警做聚合或降噪
* 让告警更贴近业务影响，而不是只看错误数量
* 用处理闭环和复盘机制提升告警系统的可信度

### follow_up

* 为什么告警系统最怕“量很多，但没人真的看”？
* 如何判断一条告警是否值得长期保留？

## Q135

* role: frontend_development
* category: scenario
* difficulty: medium
* tags: 复杂页面, 状态爆炸, 架构重构

### question

一个复杂页面经过多轮迭代后状态和逻辑都变得非常混乱，你会如何决定是局部修补还是做结构性重构？

### answer_points

* 先评估问题是否已经持续影响迭代效率和线上稳定性
* 判断混乱点集中在局部组件还是整体数据流和页面结构
* 如果重构收益明显，要拆成可分阶段落地的计划，而不是一次性大改
* 决策时应同时考虑业务窗口和团队当前承载能力

### follow_up

* 为什么“继续打补丁”有时会让问题越来越难解？
* 怎样的页面最适合先做局部重构试点？

## Q136

* role: frontend_development
* category: scenario
* difficulty: medium
* tags: 设计系统, 规范统一, 组件平台

### question

团队计划建设统一设计系统，但现有业务页面风格差异很大，你会如何规划前端侧落地节奏？

### answer_points

* 先统一基础视觉 token、通用组件和关键交互规范
* 对历史页面不强求一次性完全改造，而是结合迭代逐步替换
* 让设计系统先服务高频新需求，建立真实使用场景
* 配合文档、组件库和评审流程共同推动，而不是只出视觉稿

### follow_up

* 为什么设计系统落地往往比设计系统定义更难？
* 历史页面改造最容易卡在哪些地方？
