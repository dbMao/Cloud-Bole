## Q033

* role: frontend_development
* category: technical
* difficulty: medium
* tags: 浏览器渲染, 性能优化, 重绘重排

### question

如果要解释浏览器渲染流程中的布局、绘制、合成三个阶段，你会怎么说明它们的差别？

### answer_points

* 布局阶段主要计算元素几何信息，如位置和尺寸
* 绘制阶段把元素视觉内容转成可绘制指令
* 合成阶段把不同图层合成为最终屏幕结果
* 理解三者差异有助于分析动画和页面性能问题

### follow_up

* 为什么某些动画更推荐使用 `transform` 和 `opacity`？
* 图层提升通常会带来什么收益和代价？

## Q034

* role: frontend_development
* category: technical
* difficulty: medium
* tags: 事件循环, 微任务, 渲染时机

### question

事件循环和浏览器渲染时机之间有什么关系？为什么理解这一点对前端调试很重要？

### answer_points

* 任务执行、微任务清空和渲染通常存在固定时序关系
* 微任务过多可能推迟渲染，让页面出现卡顿感
* 一些看似简单的异步逻辑会因为事件循环顺序导致结果出乎预期
* 理解时序有助于排查“为什么页面没及时更新”这类问题

### follow_up

* 为什么连续触发大量微任务会影响页面流畅度？
* `requestAnimationFrame` 在这个时序里通常起什么作用？

## Q035

* role: frontend_development
* category: technical
* difficulty: medium
* tags: TypeScript, 类型系统, 泛型

### question

TypeScript 的泛型解决了什么问题？在组件或工具函数里为什么常见？

### answer_points

* 泛型让代码在保持类型安全的同时具备更好的复用性
* 它能让输入和输出之间的类型关系表达得更准确
* 在组件封装、请求方法和通用工具函数中应用很多
* 合理使用泛型能减少 `any` 带来的类型失真

### follow_up

* 为什么泛型比简单写成联合类型更灵活？
* 泛型使用过度会带来什么维护问题？

## Q036

* role: frontend_development
* category: technical
* difficulty: medium
* tags: TypeScript, any, unknown

### question

`any` 和 `unknown` 有什么区别？为什么很多团队会限制 `any` 的使用？

### answer_points

* `any` 基本会绕过类型检查，容易让类型系统失去价值
* `unknown` 表示未知类型，但使用前需要先做缩小或判断
* `unknown` 更安全，更能逼迫开发者处理边界情况
* 限制 `any` 有助于大型项目保持类型约束的有效性

### follow_up

* 为什么 `unknown` 更适合处理外部输入数据？
* 什么情况下 `any` 虽然存在，但仍要慎用？

## Q037

* role: frontend_development
* category: technical
* difficulty: medium
* tags: React, 渲染机制, 状态更新

### question

React 组件为什么会重新渲染？理解这一点对性能优化有什么意义？

### answer_points

* 组件状态变化、父组件渲染或上下文变化都可能触发重新渲染
* 重新渲染并不一定等于真实 DOM 大量更新
* 但不必要的重新渲染仍可能增加计算和协调成本
* 理解渲染触发源有助于做组件拆分和状态下沉优化

### follow_up

* 为什么“React 重新渲染”不等于“页面一定卡顿”？
* 组件拆分和状态位置为什么会影响渲染范围？

## Q038

* role: frontend_development
* category: technical
* difficulty: medium
* tags: React, Hooks, useEffect

### question

`useEffect` 的依赖数组为什么经常成为问题来源？你会如何理解它的作用？

### answer_points

* 依赖数组用于声明副作用应在什么条件变化时重新执行
* 漏掉依赖可能导致逻辑读取旧值，依赖过多又可能引发频繁执行
* 它和闭包特性密切相关，容易造成“看起来对，实际不对”
* 正确理解副作用边界比机械处理依赖更重要

### follow_up

* 为什么闭包会让 `useEffect` 问题更隐蔽？
* 什么时候副作用逻辑更适合拆成多个 `useEffect`？

## Q039

* role: frontend_development
* category: technical
* difficulty: medium
* tags: Vue, 响应式, 框架原理

### question

Vue 的响应式机制解决了什么问题？前端为什么关心这类原理？

### answer_points

* 响应式机制让数据变化后视图能自动更新
* 它降低了手动操作 DOM 的复杂度
* 理解响应式原理有助于排查更新不生效、重复更新等问题
* 也有助于更合理地组织状态和组件边界

### follow_up

* 为什么理解响应式原理能帮助定位性能问题？
* Vue2 和 Vue3 在响应式实现上为什么会有差异？

## Q040

* role: frontend_development
* category: technical
* difficulty: medium
* tags: Vue, 组件通信, 状态管理

### question

在 Vue 项目里，父子、跨层级和全局状态通常分别怎么管理更合理？

### answer_points

* 父子组件之间通常优先用 props 和事件通信
* 跨层级共享可考虑 provide/inject 或组件状态提升
* 全局共享且复杂的状态通常更适合状态管理方案
* 选择通信方式应结合状态范围和可维护性，而不是只图省事

### follow_up

* 为什么不是所有共享状态都值得放进全局 store？
* 组件通信方式选错最容易带来什么问题？

## Q041

* role: frontend_development
* category: technical
* difficulty: medium
* tags: React, 状态管理, 组件设计

### question

什么样的状态适合放在组件本地，什么样的状态更适合放到全局状态管理里？

### answer_points

* 仅服务于单个组件或局部交互的状态通常适合本地管理
* 跨页面、跨组件共享且需要统一维护的状态更适合全局管理
* 状态放得过高会扩大渲染范围，放得过低又可能造成同步困难
* 核心是根据共享范围、生命周期和修改频率做取舍

### follow_up

* 为什么“把所有状态都放全局”通常不是好做法？
* 状态位置选择为什么会影响性能和维护成本？

## Q042

* role: frontend_development
* category: technical
* difficulty: medium
* tags: 虚拟DOM, Diff, 前端框架

### question

什么是虚拟 DOM？它的价值主要体现在哪些方面？

### answer_points

* 虚拟 DOM 是对真实 DOM 结构的内存层抽象表示
* 它让框架能以声明式方式描述 UI 变化
* 通过比较新旧虚拟树，框架可以更有组织地更新真实 DOM
* 它的价值不仅在性能，也在开发模型和跨平台抽象能力

### follow_up

* 为什么虚拟 DOM 不应被简单理解成“永远更快”？
* 虚拟 DOM 和声明式编程有什么关系？

## Q043

* role: frontend_development
* category: technical
* difficulty: medium
* tags: React, Fiber, 调度机制

### question

React Fiber 的核心意义是什么？为什么前端工程师需要有基础认知？

### answer_points

* Fiber 是 React 为了更细粒度调度和可中断渲染引入的一套机制
* 它让框架更容易处理复杂更新和优先级问题
* 理解 Fiber 有助于理解 React 渲染和更新行为
* 对性能调优和理解某些渲染时序问题也有帮助

### follow_up

* 为什么“可中断渲染”对复杂页面有价值？
* Fiber 的引入为什么不只是单纯追求更快？

## Q044

* role: frontend_development
* category: technical
* difficulty: medium
* tags: 路由原理, SPA, 浏览器历史

### question

前端路由的核心原理是什么？history 模式和 hash 模式有什么基础差别？

### answer_points

* 前端路由本质是让 URL 变化和页面状态变化建立映射
* hash 模式依赖 URL 中的哈希部分变化
* history 模式依赖浏览器历史 API，使 URL 更自然
* 两种模式在服务端配置和兼容性上存在差异

### follow_up

* 为什么 history 模式通常需要服务端配合回退处理？
* hash 模式在老系统里为什么长期流行？

## Q045

* role: frontend_development
* category: technical
* difficulty: medium
* tags: SSR, CSR, SSG

### question

CSR、SSR、SSG 这三种渲染模式分别适合什么场景？

### answer_points

* CSR 适合交互丰富、客户端逻辑较重的应用
* SSR 更适合首屏体验和 SEO 要求较高的场景
* SSG 更适合内容相对稳定、构建时可提前生成页面的场景
* 实际项目中选择渲染模式要结合内容变化频率和系统复杂度

### follow_up

* 为什么 SSR 不一定适合所有中后台系统？
* SSG 在内容更新频繁时会遇到什么问题？

## Q046

* role: frontend_development
* category: technical
* difficulty: medium
* tags: Webpack, 构建流程, 工程化

### question

Webpack 在前端工程化里主要解决了哪些问题？

### answer_points

* 它能把模块、资源和依赖统一纳入构建流程
* 提供打包、代码分割、Loader、Plugin 等能力
* 帮助前端项目形成可配置的构建体系
* 也是很多老项目工程化的重要基础

### follow_up

* Loader 和 Plugin 在职责上大致有什么区别？
* 为什么 Webpack 配置复杂度常常随着项目变大而上升？

## Q047

* role: frontend_development
* category: technical
* difficulty: medium
* tags: Vite, 开发体验, 构建工具

### question

Vite 相比传统 Webpack 开发模式，为什么在很多项目里会更快？

### answer_points

* Vite 开发阶段更偏利用浏览器原生 ESM 按需加载模块
* 减少了传统全量打包带来的启动开销
* 热更新链路更短，通常提升本地开发体验
* 生产构建仍然需要结合打包能力，但开发体验通常更轻快

### follow_up

* 为什么 Vite 的快主要体现在开发阶段？
* 项目迁移到 Vite 时通常要关注哪些兼容问题？

## Q048

* role: frontend_development
* category: technical
* difficulty: medium
* tags: Babel, 编译, JavaScript

### question

Babel 在前端工程里主要承担什么角色？

### answer_points

* Babel 主要负责把较新的 JavaScript 语法转换为目标环境更可兼容的代码
* 它也支持插件化扩展，处理不同语法提案
* Babel 常和构建工具一起使用，属于工程链路中的编译环节
* 理解 Babel 有助于理解兼容性与源码转换的关系

### follow_up

* Babel 和 TypeScript 编译在前端工程里会如何配合？
* 为什么不是所有项目都需要把最新语法全部降级到很旧的版本？

## Q049

* role: frontend_development
* category: technical
* difficulty: medium
* tags: Tree Shaking, 模块化, 构建优化

### question

什么是 Tree Shaking？它依赖哪些前提条件才更容易生效？

### answer_points

* Tree Shaking 指在构建时移除未使用代码
* 它更依赖静态可分析的模块化结构
* ES Module 的静态导入导出更利于这类优化
* 但实际效果还会受代码写法和第三方库设计影响

### follow_up

* 为什么某些库即便按需引用，最终包体积仍然不小？
* CommonJS 为什么不如 ESM 适合做 Tree Shaking？

## Q050

* role: frontend_development
* category: technical
* difficulty: medium
* tags: 代码分割, 懒加载, 包体积优化

### question

代码分割的核心价值是什么？前端项目里通常在哪些场景使用懒加载？

### answer_points

* 代码分割可以减少首屏一次性加载的资源体积
* 懒加载适合低频页面、重型组件和非首屏功能模块
* 它能改善初始加载体验，但会带来后续加载时机管理问题
* 设计时要平衡首屏速度和切换时延迟

### follow_up

* 为什么不是所有模块都适合懒加载？
* 路由级懒加载和组件级懒加载分别适合什么场景？

## Q051

* role: frontend_development
* category: technical
* difficulty: medium
* tags: 首屏优化, 性能指标, Web性能

### question

前端首屏优化通常会从哪些角度入手，而不是只盯着“压缩图片”？

### answer_points

* 会从资源体积、请求链路、渲染阻塞和数据获取时机等多方面考虑
* 常见手段包括代码分割、关键资源优先加载和减少阻塞脚本
* 还会关注首屏是否需要全部交互能力一次到位
* 首屏优化通常需要前端、服务端和静态资源策略配合

### follow_up

* 为什么首屏优化不只是静态资源问题？
* 首屏指标和用户真实体感为什么不一定完全一致？

## Q052

* role: frontend_development
* category: technical
* difficulty: medium
* tags: 长列表, 虚拟列表, 性能优化

### question

长列表为什么容易让页面卡顿？虚拟列表通常解决了什么问题？

### answer_points

* 长列表会带来大量 DOM 节点和渲染、布局开销
* 滚动时还可能触发频繁重绘和事件处理
* 虚拟列表通过只渲染可视区域附近的数据降低开销
* 但它也会带来滚动定位、动态高度处理等实现复杂度

### follow_up

* 什么场景下即使用了虚拟列表仍可能卡顿？
* 动态高度列表为什么比固定高度更难处理？

## Q053

* role: frontend_development
* category: technical
* difficulty: medium
* tags: 图片优化, 资源加载, Web性能

### question

前端图片优化除了“压缩图片”之外，通常还会考虑哪些方向？

### answer_points

* 会考虑图片尺寸裁剪、格式选择和按需加载
* 也会考虑懒加载、CDN、响应式图片和缓存策略
* 对首屏关键图片还会关注加载优先级
* 图片优化要结合具体场景，不是统一一刀切

### follow_up

* 为什么不同图片格式适合的场景不同？
* 懒加载为什么有时也会带来体验副作用？

## Q054

* role: frontend_development
* category: technical
* difficulty: medium
* tags: 埋点, 前端监控, 数据准确性

### question

前端埋点为什么容易出现“数据不准”的问题？

### answer_points

* 事件触发时机、重复上报和漏上报都可能导致偏差
* 页面切换、异步逻辑和用户中断行为会影响埋点完整性
* 埋点定义不清也会造成业务口径混乱
* 埋点体系需要产品、前端、数据共同协作维护

### follow_up

* 为什么埋点问题往往不是前端单方面能彻底解决的？
* 什么样的事件最容易发生重复上报？

## Q055

* role: frontend_development
* category: technical
* difficulty: medium
* tags: 错误监控, 前端稳定性, 日志上报

### question

前端错误监控通常会覆盖哪些类型的问题？

### answer_points

* 常见包括 JS 运行时错误、资源加载失败和 Promise 异常
* 还会关注接口异常、白屏、页面性能和关键行为失败
* 监控价值不仅在上报错误，更在于定位和闭环修复
* 设计时要兼顾数据量、隐私和告警噪声控制

### follow_up

* 为什么只上报错误堆栈通常不够？
* 前端监控为什么要结合用户环境信息？

## Q056

* role: frontend_development
* category: technical
* difficulty: medium
* tags: 权限控制, 路由守卫, 中后台

### question

前端权限控制通常为什么不只是“按钮隐藏”这么简单？

### answer_points

* 权限控制还涉及路由访问、菜单展示和页面级能力限制
* 前端侧主要负责体验控制和减少误操作，不应替代后端鉴权
* 动态权限通常还需要和用户角色、路由配置、接口返回联动
* 设计不当会带来权限错乱和维护复杂度上升

### follow_up

* 为什么前端权限不能单独作为安全边界？
* 动态菜单和路由守卫通常怎么协作？

## Q057

* role: frontend_development
* category: technical
* difficulty: medium
* tags: 测试体系, 单元测试, E2E

### question

单元测试、组件测试、E2E 测试在前端项目里通常分别解决什么问题？

### answer_points

* 单元测试更关注函数或模块级逻辑正确性
* 组件测试更关注组件渲染、交互和状态变化
* E2E 测试更接近真实用户路径，验证系统级流程是否可用
* 三者并不是互相替代，而是覆盖不同层次风险

### follow_up

* 为什么前端测试不能只做 E2E？
* 组件测试在设计系统或组件库中为什么特别有价值？

## Q058

* role: frontend_development
* category: technical
* difficulty: medium
* tags: IndexedDB, 本地存储, 离线能力

### question

相比 localStorage，IndexedDB 更适合解决哪些前端场景？

### answer_points

* IndexedDB 更适合存储结构化、大体量或复杂本地数据
* 它支持更丰富的数据操作能力
* localStorage 更简单，但容量和能力都更有限
* 离线应用、缓存数据和复杂客户端数据管理更常使用 IndexedDB

### follow_up

* 为什么 localStorage 不适合承载大量复杂数据？
* 使用 IndexedDB 时为什么还要关注同步和一致性问题？

## Q059

* role: frontend_development
* category: technical
* difficulty: medium
* tags: Service Worker, 缓存, 离线

### question

Service Worker 在前端应用中通常能带来哪些能力？

### answer_points

* 它可拦截网络请求并配合缓存策略提升离线或弱网体验
* 可支持资源缓存、后台更新等能力
* 适合 PWA、离线优先或资源加速场景
* 但也会带来缓存更新、版本管理和调试复杂度

### follow_up

* 为什么 Service Worker 的缓存更新策略需要设计得很谨慎？
* 什么场景下不一定值得引入它？

## Q060

* role: frontend_development
* category: technical
* difficulty: medium
* tags: 国际化, i18n, 前端工程

### question

前端国际化通常不只是“文本翻译”，还要考虑哪些问题？

### answer_points

* 要考虑日期、数字、货币和时区格式化差异
* 还要考虑文案长度变化对布局的影响
* 某些语言方向、文化习惯和排序规则也可能不同
* 国际化通常需要产品、设计和研发共同配合

### follow_up

* 为什么国际化经常会影响组件布局设计？
* 动态语言切换在工程上通常要注意什么？

## Q061

* role: frontend_development
* category: technical
* difficulty: medium
* tags: 可访问性, a11y, Web标准

### question

前端可访问性为什么值得在企业项目中重视？

### answer_points

* 可访问性有助于更多用户顺利使用产品，包括辅助技术用户
* 它也往往能促进更规范的语义化结构和交互设计
* 某些行业和地区还可能存在合规要求
* 可访问性不是“额外加分项”，很多时候是产品质量的一部分

### follow_up

* 为什么键盘可操作性是常见的可访问性检查点？
* 可访问性和语义化标签有什么关系？

## Q062

* role: frontend_development
* category: technical
* difficulty: medium
* tags: 微前端, 架构认知, 工程化

### question

你如何理解微前端？它试图解决什么问题？

### answer_points

* 微前端试图让大型前端系统在团队和应用层面更易拆分协作
* 它希望降低单体前端在组织扩张时的协作瓶颈
* 但它也会带来运行时整合、依赖共享和治理复杂度
* 是否采用应结合团队规模、业务边界和现有痛点评估

### follow_up

* 为什么不是所有项目都值得上微前端？
* 微前端最容易增加哪些治理成本？

## Q063

* role: frontend_development
* category: technical
* difficulty: medium
* tags: Node.js, 前端工程, 工具链

### question

Node.js 在前端工程里通常扮演什么角色？

### answer_points

* 它常作为前端构建、脚本、开发服务和工具链运行环境
* 很多包管理、构建工具和本地开发流程都依赖 Node.js
* 它也可用于 SSR、BFF 或本地工程脚本场景
* 前端工程化能力往往离不开对 Node 生态的基础理解

### follow_up

* 为什么前端工程师不一定写很多 Node 服务代码，也仍需要理解 Node？
* Node 在工具链里和浏览器运行环境有哪些本质区别？

## Q064

* role: frontend_development
* category: technical
* difficulty: medium
* tags: 工程化, 模块化, Monorepo

### question

大型前端项目为什么会关注模块化边界和代码组织方式？

### answer_points

* 清晰边界有助于团队协作、代码复用和依赖管理
* 模块化不当会导致耦合加深、改动影响面扩大
* 在组件库、业务模块和工具层之间更需要清楚职责划分
* 工程组织方式会直接影响后续构建效率和治理成本

### follow_up

* 为什么项目越大，越不能随意跨层引用代码？
* Monorepo 在这类问题上通常能带来什么帮助？
