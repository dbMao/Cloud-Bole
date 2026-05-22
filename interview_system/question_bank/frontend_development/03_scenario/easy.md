## Q093

* role: frontend_development
* category: scenario
* difficulty: easy
* tags: 首屏优化, 性能排查, 基础定位

### question

某页面首屏加载明显变慢了，你会如何做第一轮排查？

### answer_points

* 先确认是资源加载慢、接口慢还是渲染阻塞导致
* 查看网络请求瀑布图，识别最耗时资源和关键接口
* 检查首屏是否加载了过多非必要资源或大体积脚本
* 结合监控和最近发布记录判断是否为版本回归

### follow_up

* 为什么首屏慢不能只看某一个接口？
* 什么信息最有助于区分是网络问题还是渲染问题？

## Q094

* role: frontend_development
* category: scenario
* difficulty: easy
* tags: 白屏, 线上故障, 快速定位

### question

线上某版本发布后用户反馈白屏，你会如何做基础排查？

### answer_points

* 先确认白屏范围、浏览器环境和是否集中在某个版本
* 检查静态资源加载是否成功，以及入口脚本是否报错
* 结合监控和控制台信息判断是运行时异常还是资源路径问题
* 如影响面较大，优先考虑回滚或灰度关闭新版本

### follow_up

* 为什么前端白屏问题通常要先判断“资源失败”还是“运行时报错”？
* 什么情况下应优先止损而不是继续线上排查？

## Q095

* role: frontend_development
* category: scenario
* difficulty: easy
* tags: 接口变更, 联调问题, 前后端协作

### question

后端接口返回字段改了，但没有提前通知前端，导致页面展示异常，你会如何处理？

### answer_points

* 先确认影响范围并快速修复当前页面可用性
* 核对接口变更点和前端依赖字段，避免只修表面问题
* 与后端同步接口契约变更流程，减少再次发生
* 对关键接口增加类型约束、兜底逻辑或联调校验能力

### follow_up

* 为什么接口字段问题经常会在联调后期才暴露？
* 前端能做哪些准备来降低这类问题的影响？

## Q096

* role: frontend_development
* category: scenario
* difficulty: easy
* tags: 低端机卡顿, 交互性能, 基础优化

### question

某活动页在低端机上明显卡顿，你会先从哪些方面做初步判断？

### answer_points

* 先看是否存在大图、复杂动画或大量同步计算
* 检查首屏和滚动区域是否渲染了过多 DOM
* 判断是否有频繁触发的滚动、resize 或手势监听逻辑
* 基于真实设备或性能面板复现，避免只在高配机器上分析

### follow_up

* 为什么低端机问题不能只在开发电脑上推测？
* 哪类动画最容易导致卡顿？

## Q097

* role: frontend_development
* category: scenario
* difficulty: easy
* tags: 表格性能, 中后台, 大数据量

### question

中后台页面里一个大表格打开后明显卡顿，你会如何做基础排查？

### answer_points

* 先确认是数据请求慢还是渲染列表本身慢
* 检查表格是否一次渲染了过多行列和复杂单元格内容
* 判断是否存在频繁计算、重复渲染或不必要的联动更新
* 必要时先做分页、分段渲染或虚拟滚动评估

### follow_up

* 为什么大表格问题往往既有数据层也有视图层因素？
* 什么情况下分页就足够解决问题？

## Q098

* role: frontend_development
* category: scenario
* difficulty: easy
* tags: 包体积, 构建产物, 性能治理

### question

某项目每次构建后的主包都越来越大，你会如何做第一步分析？

### answer_points

* 先对比历史版本，确认包体积增长是否集中在某次迭代后
* 通过构建分析工具查看主要体积来源
* 判断是第三方依赖增加、业务代码膨胀还是重复打包问题
* 再决定是拆包、按需加载还是依赖治理

### follow_up

* 为什么包体积问题通常不是单纯“代码写多了”这么简单？
* 主包过大会首先影响哪些用户体验？

## Q099

* role: frontend_development
* category: scenario
* difficulty: easy
* tags: 缓存, 静态资源, 版本问题

### question

用户反馈页面已经发版了，但自己看到的还是旧页面，你会优先怀疑什么？

### answer_points

* 先怀疑浏览器缓存、CDN 缓存或静态资源版本策略问题
* 检查入口 HTML 和 JS 资源是否存在版本不一致
* 判断是否只有部分地区、部分用户或特定网络环境受影响
* 必要时先做缓存刷新或版本回退处理

### follow_up

* 为什么前端发版问题经常和缓存策略有关？
* HTML 和 JS 版本错位通常会导致什么现象？

## Q100

* role: frontend_development
* category: scenario
* difficulty: easy
* tags: 登录态, 权限路由, 页面跳转

### question

某用户登录后总是被重定向回登录页，你会从前端侧先检查哪些环节？

### answer_points

* 先检查登录态存储是否成功，以及读取逻辑是否正常
* 查看路由守卫和权限判断条件是否有误
* 判断是否存在接口返回 401、Token 失效或刷新逻辑异常
* 再结合浏览器环境和最近改动确认是否为兼容性或逻辑回归

### follow_up

* 为什么登录问题常常涉及“状态存储 + 路由判断 + 接口返回”三层？
* 什么情况下会出现“实际上已登录，但前端判断未登录”？

## Q101

* role: frontend_development
* category: scenario
* difficulty: easy
* tags: 跨域, 本地开发, 代理配置

### question

本地开发时前端请求接口突然报跨域错误，你会如何判断问题是前端配置、后端响应还是环境变更引起的？

### answer_points

* 先看请求地址和响应头，确认是否真的走到了预期服务
* 检查本地代理配置、环境变量和网关地址是否变更
* 判断是预检请求失败还是主请求被浏览器拦截
* 与后端确认 CORS 配置和最近环境调整情况

### follow_up

* 为什么本地代理能绕开部分浏览器跨域限制？
* 预检请求失败通常说明了什么？

## Q102

* role: frontend_development
* category: scenario
* difficulty: easy
* tags: 表单校验, 交互体验, 组件重用

### question

一个复杂表单提交体验很差，用户总被各种报错打断，你会如何做基础优化？

### answer_points

* 先梳理校验规则是否合理，区分实时校验和提交时校验
* 关注错误提示是否清晰、位置是否容易理解
* 减少重复弹错和过度打断，优化表单交互节奏
* 对高频输入项考虑组件化和统一校验逻辑

### follow_up

* 为什么“校验很多”不等于“体验好”？
* 什么场景下更适合延后校验提示？

## Q103

* role: frontend_development
* category: scenario
* difficulty: easy
* tags: 重复请求, 接口联调, 状态管理

### question

你发现页面里同一个接口被重复请求了很多次，你会如何做基础定位？

### answer_points

* 先确认是组件重复挂载、依赖变化还是用户操作导致
* 检查请求发起位置是否分散在多个组件或副作用里
* 判断是否缺少缓存、请求去重或初始化时机控制
* 修复时既要减少重复请求，也要防止影响正确刷新逻辑

### follow_up

* 为什么请求重复问题常和组件生命周期或依赖设置有关？
* 什么场景下重复请求反而是合理的？

## Q104

* role: frontend_development
* category: scenario
* difficulty: easy
* tags: 路由切换, 内存上涨, SPA排查

### question

单页应用里页面切换几次后内存越来越高，你会先怀疑哪些常见来源？

### answer_points

* 先怀疑未清理的事件监听、定时器和全局订阅
* 检查缓存数据和组件实例是否持续被引用
* 判断第三方库或图表实例是否在卸载时正确销毁
* 通过复现和内存工具确认是否为真实泄漏而不是短时波动

### follow_up

* 为什么单页应用特别容易积累这类问题？
* 什么情况下看起来“内存高”但不一定是真正泄漏？

## Q105

* role: frontend_development
* category: scenario
* difficulty: easy
* tags: 埋点, 数据不准, 排查思路

### question

业务说前端埋点数据不准，你会如何做第一轮排查？

### answer_points

* 先确认具体是哪类事件不准，是少了、重复了还是口径不一致
* 检查事件触发位置、触发时机和页面生命周期
* 对照埋点文档和业务定义，确认是否存在理解偏差
* 再结合网络请求和日志判断上报链路是否稳定

### follow_up

* 为什么埋点问题既可能是代码问题，也可能是口径问题？
* 你会优先让业务提供什么样的样例？

## Q106

* role: frontend_development
* category: scenario
* difficulty: easy
* tags: 接口慢, 用户体验, 降级处理

### question

某个核心接口响应变慢导致页面交互体验很差，前端侧有哪些基础缓解思路？

### answer_points

* 可以通过骨架屏、加载状态或局部占位降低用户焦虑
* 对非关键数据可考虑延后加载或拆分请求
* 对可缓存的数据可优先使用本地缓存或旧数据兜底
* 同时要和后端一起确认接口变慢的根因

### follow_up

* 为什么前端优化不能替代后端接口本身的性能治理？
* 什么场景下适合先展示旧数据再异步刷新？

## Q107

* role: frontend_development
* category: scenario
* difficulty: easy
* tags: 设计稿还原, CSS问题, 协作排查

### question

设计同学反馈页面还原度不够，你会如何快速定位是布局问题、样式问题还是资源问题？

### answer_points

* 先对照设计稿确认差异集中在结构、间距、字体还是图片资源
* 检查响应式适配、浏览器缩放和设计标注理解是否一致
* 判断是否是样式覆盖、默认样式或组件基础样式问题
* 修复时优先保障核心视觉层级，再处理细节一致性

### follow_up

* 为什么前端还原问题有时是“认知差异”而不是代码错误？
* 什么情况下应推动设计稿规范化而不是逐页人工对齐？

## Q108

* role: frontend_development
* category: scenario
* difficulty: easy
* tags: 资源加载失败, CDN, 白屏风险

### question

某些用户反馈页面图标和样式丢失，但 JS 逻辑还能跑，你会如何初步判断？

### answer_points

* 先检查 CSS、字体和静态资源是否加载失败
* 判断是否和 CDN、路径配置或缓存版本有关
* 区分是局部资源失败还是整条静态资源链路异常
* 根据影响面决定是回滚资源、刷新缓存还是修复路径

### follow_up

* 为什么样式资源失败会让页面看起来像“功能坏了”？
* 资源路径问题为什么容易在多环境发布时暴露？

## Q109

* role: frontend_development
* category: scenario
* difficulty: easy
* tags: H5适配, 移动端, 样式问题

### question

某个 H5 页面在部分机型上样式错位，你会如何做基础排查？

### answer_points

* 先确认机型、浏览器内核和系统版本是否有共性
* 检查视口配置、单位适配和 CSS 兼容性写法
* 判断是否和字体缩放、刘海屏安全区或图片尺寸有关
* 通过真机或远程调试复现，再针对性修复

### follow_up

* 为什么移动端样式问题经常和浏览器环境强相关？
* 单纯在浏览器模拟器里看正常是否足够？

## Q110

* role: frontend_development
* category: scenario
* difficulty: easy
* tags: 组件复用, 重复代码, 重构意识

### question

你发现多个页面里有很多相似但又不完全一样的小组件，你会如何判断是否值得抽成公共组件？

### answer_points

* 先看复用频率和差异是否可通过合理参数抽象
* 评估抽象后是否真的降低维护成本，而不是增加复杂度
* 优先抽公共模式清晰、变体边界稳定的部分
* 避免为了“看起来统一”而过度封装

### follow_up

* 为什么过早抽象组件也可能成为负担？
* 什么情况下更适合先保留业务内实现？

## Q111

* role: frontend_development
* category: scenario
* difficulty: easy
* tags: 路由权限, 菜单显示, 中后台

### question

某个用户明明有权限，却看不到对应菜单入口，你会如何从前端侧排查？

### answer_points

* 先核对用户角色和权限数据是否正确下发
* 检查菜单过滤逻辑、路由配置和权限映射关系
* 判断是否有缓存旧权限、初始化顺序或异步时序问题
* 修复后要验证菜单显示和实际路由访问是否一致

### follow_up

* 为什么菜单显示和路由访问权限常常需要分开验证？
* 初始化顺序问题通常会怎么影响权限页面？

## Q112

* role: frontend_development
* category: scenario
* difficulty: easy
* tags: 浏览器兼容, polyfill, 前端排查

### question

某个功能在现代浏览器正常，但在公司某些老环境里报错，你会如何做基础兼容性排查？

### answer_points

* 先确认具体浏览器版本、报错信息和失败功能范围
* 检查是否使用了未降级的新语法或新 API
* 判断是构建配置、Polyfill 缺失还是 CSS 兼容写法问题
* 修复后要在目标环境里做真实验证，而不是只看本地开发环境

### follow_up

* 为什么兼容性问题通常不能只在最新 Chrome 里验证？
* Polyfill 和语法转译分别解决什么问题？
