## Q001

* role: frontend_development
* category: technical
* difficulty: easy
* tags: HTML, 语义化, 基础认知

### question

什么是 HTML 语义化？为什么前端项目里会强调语义化标签？

### answer_points

* 语义化是指使用更符合内容含义的标签来组织页面结构
* 它有助于提升可读性、可维护性和团队协作效率
* 对 SEO、无障碍访问和浏览器理解页面结构也有帮助
* 常见标签如 `header`、`main`、`article`、`nav`、`footer`

### follow_up

* 为什么用大量 `div` 不利于页面语义表达？
* 语义化和可访问性之间有什么关系？

## Q002

* role: frontend_development
* category: technical
* difficulty: easy
* tags: HTML, meta, viewport

### question

`meta viewport` 在移动端页面里通常起什么作用？

### answer_points

* 它用于控制页面在移动端的视口宽度和缩放方式
* 常见配置是让页面宽度贴合设备宽度
* 它会直接影响移动端布局和响应式表现
* 如果配置不当，页面可能出现缩放异常或布局错位

### follow_up

* 为什么很多移动端页面都会写 `width=device-width`？
* `initial-scale=1` 通常表达了什么含义？

## Q003

* role: frontend_development
* category: technical
* difficulty: easy
* tags: CSS, 盒模型, 布局基础

### question

CSS 盒模型包括哪些部分？标准盒模型和怪异盒模型有什么区别？

### answer_points

* 盒模型通常包括 content、padding、border、margin
* 标准盒模型里 `width` 和 `height` 只表示 content 尺寸
* 怪异盒模型里 `width` 和 `height` 包含 content、padding、border
* 常通过 `box-sizing: border-box` 使用更易控的盒模型

### follow_up

* 为什么很多项目会统一设置 `box-sizing: border-box`？
* padding 和 margin 在布局上最核心的区别是什么？

## Q004

* role: frontend_development
* category: technical
* difficulty: easy
* tags: CSS, BFC, 布局

### question

什么是 BFC？它通常能解决哪些常见布局问题？

### answer_points

* BFC 是块级格式化上下文，是页面布局中的一种独立渲染区域
* 它可以阻止内部元素影响外部布局
* 常用于解决外边距重叠、浮动包裹和文本环绕问题
* 常见触发方式包括 `overflow: hidden`、`display: flow-root` 等

### follow_up

* 为什么 BFC 能避免外边距重叠？
* BFC 和清除浮动之间有什么联系？

## Q005

* role: frontend_development
* category: technical
* difficulty: easy
* tags: CSS, 定位, 布局

### question

`static`、`relative`、`absolute`、`fixed`、`sticky` 这几种定位方式有什么区别？

### answer_points

* `static` 是默认定位，元素按正常文档流排列
* `relative` 保留原位置，同时允许相对自身偏移
* `absolute` 脱离文档流，相对最近的定位祖先定位
* `fixed` 相对视口定位，`sticky` 则在特定滚动条件下表现为吸附

### follow_up

* 为什么 `absolute` 元素常需要父元素配合 `position: relative`？
* `fixed` 和 `sticky` 的典型使用场景分别是什么？

## Q006

* role: frontend_development
* category: technical
* difficulty: easy
* tags: Flex, CSS布局, 响应式

### question

Flex 布局为什么在前端开发中非常常见？它适合解决哪些问题？

### answer_points

* Flex 非常适合一维布局，如横向或纵向排列元素
* 它能方便处理对齐、分布、伸缩和顺序调整问题
* 在中后台和组件化开发中常用于快速实现稳定布局
* 但复杂二维布局场景下不一定是最优选择

### follow_up

* `justify-content` 和 `align-items` 的核心区别是什么？
* 什么场景下你会考虑用 Grid 替代 Flex？

## Q007

* role: frontend_development
* category: technical
* difficulty: easy
* tags: Grid, CSS布局, 页面结构

### question

CSS Grid 和 Flex 的主要差别是什么？

### answer_points

* Flex 更偏一维布局，适合处理单行或单列元素排列
* Grid 更偏二维布局，适合同时控制行和列
* Grid 对复杂页面骨架和区域划分更有优势
* 两者并不是互斥关系，常常可以组合使用

### follow_up

* 什么类型的页面结构更适合使用 Grid？
* 为什么很多组件内部仍然更喜欢用 Flex？

## Q008

* role: frontend_development
* category: technical
* difficulty: easy
* tags: 响应式, CSS, 移动端

### question

响应式布局通常有哪些常见实现思路？

### answer_points

* 常见思路包括媒体查询、弹性布局和百分比布局
* 也会结合 `rem`、`vw/vh` 等单位实现适配
* 响应式不只是缩放页面，还要考虑内容层次和交互变化
* 设计时要兼顾多端体验，而不是只追求“看起来能显示”

### follow_up

* 为什么响应式布局不等于简单把宽度改成百分比？
* 移动端和 PC 端在信息层级上通常会有什么差异？

## Q009

* role: frontend_development
* category: technical
* difficulty: easy
* tags: 浏览器渲染, 重排, 重绘

### question

什么是重排和重绘？两者有什么区别？

### answer_points

* 重排是布局发生变化后重新计算元素几何信息
* 重绘是元素外观变化后重新绘制，但不一定改变布局
* 重排通常比重绘成本更高
* 某些 DOM 操作可能同时触发重排和重绘

### follow_up

* 为什么频繁读取和修改布局属性可能带来性能问题？
* 哪类 CSS 属性修改更可能只触发重绘？

## Q010

* role: frontend_development
* category: technical
* difficulty: easy
* tags: 浏览器, 渲染流程, 基础原理

### question

浏览器从拿到 HTML 到页面显示出来，大致会经历哪些阶段？

### answer_points

* 浏览器会先解析 HTML 构建 DOM
* 解析 CSS 并生成样式相关结构
* 合并后进行布局计算，确定元素位置和大小
* 最后经过绘制和合成，把内容呈现到屏幕上

### follow_up

* 为什么 CSS 加载会影响页面渲染？
* JavaScript 为什么有时会阻塞页面首屏展示？

## Q011

* role: frontend_development
* category: technical
* difficulty: easy
* tags: JavaScript, 作用域, 基础原理

### question

JavaScript 中什么是作用域？全局作用域、函数作用域和块级作用域有什么区别？

### answer_points

* 作用域表示变量可被访问的范围
* 全局作用域中的变量在整个脚本中通常都可访问
* 函数作用域是变量只在函数内部可见
* 块级作用域通常由 `let` 和 `const` 在代码块中形成

### follow_up

* 为什么 `var` 和 `let` 在作用域行为上不同？
* 块级作用域对减少变量污染有什么帮助？

## Q012

* role: frontend_development
* category: technical
* difficulty: easy
* tags: 闭包, JavaScript, 作用域链

### question

什么是闭包？前端开发中闭包常见的使用价值是什么？

### answer_points

* 闭包是函数能够访问其定义时外部作用域变量的能力
* 它可以用来保存状态或封装私有变量
* 在事件处理、函数工厂和模块封装中较常见
* 使用不当也可能导致内存无法及时释放

### follow_up

* 为什么闭包能“记住”外部变量？
* 闭包和内存泄漏之间有什么潜在联系？

## Q013

* role: frontend_development
* category: technical
* difficulty: easy
* tags: 原型链, JavaScript, 面向对象

### question

你如何理解 JavaScript 的原型链？

### answer_points

* JavaScript 对象可通过原型访问共享属性和方法
* 当对象本身找不到属性时，会沿着原型链继续向上查找
* 原型链是 JS 继承机制的重要基础
* 理解原型链有助于理解实例、构造函数和继承行为

### follow_up

* `__proto__`、`prototype` 和构造函数之间有什么关系？
* 为什么过长的原型链不利于理解和维护？

## Q014

* role: frontend_development
* category: technical
* difficulty: easy
* tags: this, JavaScript, 调用方式

### question

JavaScript 中 `this` 的指向通常由什么决定？

### answer_points

* `this` 的指向通常与函数的调用方式有关
* 普通函数调用、对象方法调用、构造函数调用行为不同
* 箭头函数没有自己的 `this`，会继承外层上下文
* `call`、`apply`、`bind` 可以显式改变普通函数的 `this`

### follow_up

* 为什么箭头函数常被用来避免 `this` 丢失问题？
* 事件回调里 `this` 指向为什么容易让人混淆？

## Q015

* role: frontend_development
* category: technical
* difficulty: easy
* tags: 拷贝, JavaScript, 对象处理

### question

浅拷贝和深拷贝有什么区别？

### answer_points

* 浅拷贝只复制第一层属性，引用类型内部仍共享同一地址
* 深拷贝会递归复制内部嵌套对象或数组
* 浅拷贝更轻量，但修改嵌套数据时容易互相影响
* 深拷贝更独立，但实现成本和性能开销更高

### follow_up

* 为什么很多数据结构不能直接用 JSON 方法做完整深拷贝？
* 在前端状态管理里为什么经常会碰到拷贝问题？

## Q016

* role: frontend_development
* category: technical
* difficulty: easy
* tags: 节流, 防抖, 性能优化

### question

什么是节流和防抖？它们分别适合什么场景？

### answer_points

* 防抖是事件停止触发一段时间后再执行
* 节流是在固定时间间隔内最多执行一次
* 防抖常用于输入搜索、窗口 resize 等场景
* 节流常用于滚动监听、拖拽、按钮频繁点击等场景

### follow_up

* 为什么滚动监听更常用节流而不是防抖？
* 表单搜索联想为什么更适合防抖？

## Q017

* role: frontend_development
* category: technical
* difficulty: easy
* tags: 事件循环, 宏任务, 微任务

### question

JavaScript 的事件循环大致是什么机制？宏任务和微任务有什么区别？

### answer_points

* 事件循环用于协调同步代码、异步任务和渲染执行顺序
* 宏任务通常包括定时器、I/O、整体脚本执行等
* 微任务通常包括 Promise 回调等，会在当前宏任务结束后优先执行
* 理解事件循环有助于解释异步代码的执行顺序

### follow_up

* 为什么 Promise 回调通常会比 `setTimeout` 更早执行？
* 事件循环为什么和页面渲染顺序有关？

## Q018

* role: frontend_development
* category: technical
* difficulty: easy
* tags: Promise, 异步编程, JavaScript

### question

Promise 主要解决了什么问题？相比传统回调它的优势是什么？

### answer_points

* Promise 用于更清晰地表示异步操作的状态和结果
* 它能减少回调嵌套，提升异步代码可读性
* Promise 支持链式调用和统一错误处理
* 它是现代前端异步编程的重要基础

### follow_up

* Promise 的三种状态分别是什么？
* 为什么统一错误处理在异步代码中很重要？

## Q019

* role: frontend_development
* category: technical
* difficulty: easy
* tags: async/await, 异步编程, Promise

### question

`async/await` 相比 Promise 链式调用带来了什么优势？

### answer_points

* 它让异步代码在写法上更接近同步代码
* 在复杂流程中通常更容易阅读和维护
* `await` 本质上仍是基于 Promise 的语法糖
* 使用时仍要注意错误处理和并发场景设计

### follow_up

* 为什么 `await` 过多串行使用可能影响性能？
* `try...catch` 在 `async/await` 里通常扮演什么角色？

## Q020

* role: frontend_development
* category: technical
* difficulty: easy
* tags: DOM, BOM, 浏览器API

### question

DOM 和 BOM 分别是什么？

### answer_points

* DOM 主要描述页面文档结构，提供节点操作能力
* BOM 更偏浏览器窗口相关能力，如 `window`、`location`、`history`
* DOM 让前端能读取和修改页面内容
* BOM 则帮助前端和浏览器环境交互

### follow_up

* 为什么说 `document` 更偏 DOM，而 `window` 更偏 BOM？
* 路由跳转通常更接近 DOM 还是 BOM 能力？

## Q021

* role: frontend_development
* category: technical
* difficulty: easy
* tags: 事件机制, 冒泡, 捕获

### question

浏览器事件的捕获和冒泡分别是什么？

### answer_points

* 事件捕获是事件从外层节点向目标节点传播的过程
* 事件冒泡是事件从目标节点再向外层节点回传的过程
* 前端可以选择在捕获阶段或冒泡阶段监听事件
* 理解传播顺序有助于处理复杂交互和事件冲突

### follow_up

* 事件委托通常依赖的是捕获还是冒泡？
* `stopPropagation` 会影响什么？

## Q022

* role: frontend_development
* category: technical
* difficulty: easy
* tags: 事件委托, DOM, 性能优化

### question

什么是事件委托？它为什么在前端开发中常被使用？

### answer_points

* 事件委托是把多个子元素的事件统一交给父元素处理
* 它依赖事件冒泡机制
* 这样可以减少大量重复绑定，提高性能和可维护性
* 对动态生成节点也更友好，不必逐个重新绑定事件

### follow_up

* 什么场景下事件委托特别适合使用？
* 事件委托时为什么要注意事件目标判断？

## Q023

* role: frontend_development
* category: technical
* difficulty: easy
* tags: Cookie, localStorage, sessionStorage

### question

Cookie、localStorage、sessionStorage 有什么基础区别？

### answer_points

* Cookie 会随请求自动发送到服务端，常用于会话相关场景
* localStorage 通常长期保存在浏览器本地，除非主动清除
* sessionStorage 通常在当前会话窗口有效，关闭页签后失效
* 三者在容量、生命周期和服务端参与方式上都有差异

### follow_up

* 为什么不建议把大量数据放进 Cookie？
* 什么场景更适合用 sessionStorage？

## Q024

* role: frontend_development
* category: technical
* difficulty: easy
* tags: HTTP缓存, 强缓存, 协商缓存

### question

强缓存和协商缓存有什么区别？

### answer_points

* 强缓存命中时，浏览器通常直接使用本地资源，不请求服务器主体内容
* 协商缓存会向服务器确认资源是否变化，再决定是否复用缓存
* 两者都是提升加载性能和减少带宽消耗的重要手段
* 实际项目中通常会组合使用

### follow_up

* 什么场景更适合给静态资源设置较强缓存？
* 版本号策略和缓存控制之间有什么关系？

## Q025

* role: frontend_development
* category: technical
* difficulty: easy
* tags: HTTP, 状态码, 基础网络

### question

常见的 200、301、302、304、400、401、403、404、500 状态码分别大致表示什么？

### answer_points

* 200 表示请求成功，304 常和缓存协商有关
* 301、302 表示重定向，但语义略有差异
* 400、401、403、404 常用于表示客户端请求或权限相关问题
* 500 表示服务端内部错误

### follow_up

* 401 和 403 在权限语义上通常怎么区分？
* 为什么前端需要理解 304 的缓存意义？

## Q026

* role: frontend_development
* category: technical
* difficulty: easy
* tags: 跨域, CORS, HTTP

### question

什么是跨域？为什么浏览器里会有同源策略？

### answer_points

* 跨域通常指协议、域名或端口中任一项不同的资源访问
* 同源策略是浏览器的一种安全限制，防止脚本随意访问其他源资源
* 它有助于保护用户数据和站点安全
* 跨域需求常通过 CORS、代理等方式处理

### follow_up

* 为什么服务器之间调用接口通常不受浏览器同源策略约束？
* 什么情况下前端常用代理方案处理跨域？

## Q027

* role: frontend_development
* category: technical
* difficulty: easy
* tags: HTTPS, TLS, 网络安全

### question

为什么现在很多前端项目都要求走 HTTPS？

### answer_points

* HTTPS 可以提升传输过程中的安全性和可信度
* 它能降低中间人攻击和内容篡改风险
* 很多现代浏览器能力和平台特性都更依赖 HTTPS 环境
* 对用户隐私、登录态和资源加载安全也更重要

### follow_up

* 为什么某些浏览器能力只在 HTTPS 下可用？
* HTTPS 对前端资源加载和接口调用有什么直接影响？

## Q028

* role: frontend_development
* category: technical
* difficulty: easy
* tags: XSS, 前端安全, 风险认知

### question

你如何理解 XSS？前端在日常开发中应具备哪些基本防护意识？

### answer_points

* XSS 本质是恶意脚本被注入并在页面中执行
* 风险常和不安全地渲染用户输入有关
* 前端应避免随意拼接不可信 HTML，并做好转义和安全渲染
* 还要配合后端和平台策略共同降低风险

### follow_up

* 为什么富文本场景更容易引入 XSS 风险？
* 前端“知道风险”为什么仍然不等于“风险就不会发生”？

## Q029

* role: frontend_development
* category: technical
* difficulty: easy
* tags: CSRF, 前端安全, 风险意识

### question

什么是 CSRF？前端需要具备哪些基本认知？

### answer_points

* CSRF 是利用用户已有登录状态发起非本人预期请求的风险
* 它常与 Cookie 会话机制和缺乏校验的接口有关
* 前端应理解其风险场景，并配合令牌、同源策略等方案
* 安全防护通常需要前后端共同配合完成

### follow_up

* 为什么“用户已登录”反而可能成为 CSRF 的前提？
* 前端在接口调用和页面设计上能做哪些配合？

## Q030

* role: frontend_development
* category: technical
* difficulty: easy
* tags: Vue, 生命周期, 基础框架

### question

Vue 组件生命周期通常有什么作用？

### answer_points

* 生命周期让开发者在组件不同阶段执行对应逻辑
* 可用于初始化请求、绑定事件或清理副作用
* 理解生命周期有助于写出更稳定的组件代码
* 不同版本 Vue 的生命周期命名和细节会有差异

### follow_up

* 为什么组件销毁时常需要做资源清理？
* 生命周期里发请求通常要注意哪些问题？

## Q031

* role: frontend_development
* category: technical
* difficulty: easy
* tags: React, Hooks, 组件基础

### question

React Hooks 出现后，给函数组件开发带来了什么变化？

### answer_points

* Hooks 让函数组件也能使用状态和副作用能力
* 它减少了类组件在很多场景下的必要性
* 代码组织通常更灵活，便于复用逻辑
* 但也要求开发者理解依赖数组和闭包等问题

### follow_up

* `useState` 和 `useEffect` 分别解决什么问题？
* 为什么 Hooks 使用时要遵守固定规则？

## Q032

* role: frontend_development
* category: technical
* difficulty: easy
* tags: TypeScript, 类型系统, 前端工程

### question

TypeScript 在前端项目里最核心的价值是什么？

### answer_points

* 它为 JavaScript 增加了类型约束和更好的开发期提示
* 有助于提升大型项目的可维护性和协作效率
* 能更早发现接口、参数和返回值不一致的问题
* 在组件开发、状态管理和工具函数中价值都很明显

### follow_up

* 为什么 TypeScript 对多人协作项目尤其有帮助？
* 引入 TypeScript 后是不是就不需要运行时校验了？
