【面试复习系列文章】

[2024前端高频面试题-- html篇](https://juejin.cn/post/7316349850855211046 "https://juejin.cn/post/7316349850855211046")

[2024前端高频面试题-- CSS篇](https://juejin.cn/post/6844904013620592654 "https://juejin.cn/post/6844904013620592654")

[2024前端高频面试题-- JS篇](https://juejin.cn/post/7330065707358208010 "https://juejin.cn/post/7330065707358208010")

[2024前端高频面试题-- react篇](https://juejin.cn/post/7349971654590857216 "https://juejin.cn/post/7349971654590857216")

[2024前端高频面试题-- 前端工程化篇](https://juejin.cn/post/7350535815132659749 "https://juejin.cn/post/7350535815132659749")

[2024前端高频面试题-- HTTP和浏览器篇](https://juejin.cn/post/7351301328206331939 "https://juejin.cn/post/7351301328206331939")

[2024前端高频面试题-- 手写代码篇](https://juejin.cn/post/7353456468094599205 "https://juejin.cn/post/7353456468094599205")

[2024前端高频面试题-- 数据结构与算法篇](https://juejin.cn/post/7356060104565997605 "https://juejin.cn/post/7356060104565997605")

【导读】本文总结了前端面试中经常问到的vue高频面试题，仅供参考。

下图为思维导图： ![Vue.jpg](https://p1-juejin.byteimg.com/tos-cn-i-k3u1fbpfcp/19a1dc801ab94811acd840414b4f4710~tplv-k3u1fbpfcp-jj-mark:3024:0:0:0:q75.awebp#?w=1292&h=3958&s=737612&e=jpg&b=313131)

### 1.vue的生命周期有哪些及每个生命周期做了什么？

`beforeCreate`是new Vue()之后触发的第一个钩子，在当前阶段data、methods、computed以及watch上的数据和方法都不能被访问。

`created`在实例创建完成后发生，当前阶段已经完成了数据观测，也就是可以使用数据，更改数据，在这里更改数据不会触发updated函数。可以做一些初始数据的获取，在当前阶段无法与Dom进行交互，如果非要想，可以通过vm.$nextTick来访问Dom。

`beforeMount`发生在挂载之前，在这之前template模板已导入渲染函数编译。而当前阶段虚拟Dom已经创建完成，即将开始渲染。在此时也可以对数据进行更改，不会触发updated。

`mounted`在挂载完成后发生，在当前阶段，真实的Dom挂载完毕，数据完成双向绑定，可以访问到Dom节点，使用$refs属性对Dom进行操作。

`beforeUpdate`发生在更新之前，也就是响应式数据发生更新，虚拟dom重新渲染之前被触发，你可以在当前阶段进行更改数据，不会造成重渲染。

`updated`发生在更新完成之后，当前阶段组件Dom已完成更新。要注意的是避免在此期间更改数据，因为这可能会导致无限循环的更新。

`beforeDestroy`发生在实例销毁之前，在当前阶段实例完全可以被使用，我们可以在这时进行善后收尾工作，比如清除计时器。

`destroyed`发生在实例销毁之后，这个时候只剩下了dom空壳。组件已被拆解，数据绑定被卸除，监听被移出，子实例也统统被销毁。

### 2.vue响应式原理是什么？vue3的响应式有何不同

Vue在初始化数据时，会使用`Object.defineProperty`重新定义data中的所有属性，当页面使用对应属性时，首先会进行依赖收集(收集当前组件的`watcher`)如果属性发生变化会通知相关依赖进行更新操作(`发布订阅`)。

Vue3.x改用`Proxy`替代Object.defineProperty。因为Proxy可以直接监听对象和数组的变化，并且有多达13种拦截方法。并且作为新标准将受到浏览器厂商重点持续的性能优化。

> ❝
> 
> Proxy只会代理对象的第一层，那么Vue3又是怎样处理这个问题的呢？
> 
> ❞

（很简单啊）

判断当前Reflect.get的返回值是否为Object，如果是则再通过`reactive`方法做代理， 这样就实现了深度观测。

> ❝
> 
> 监测数组的时候可能触发多次get/set，那么如何防止触发多次呢？
> 
> ❞

我们可以判断key是否为当前被代理对象target自身属性，也可以判断旧值与新值是否相等，只有满足以上两个条件之一时，才有可能执行trigger。

### 3.vue3和vue2的区别

-   源码组织方式变化：使用 TS 重写
-   支持 Composition API：基于函数的API，更加灵活组织组件逻辑（vue2用的是options api）
-   响应式系统提升：Vue3中响应式数据原理改成proxy，可监听动态新增删除属性，以及数组变化
-   编译优化：vue2通过标记静态根节点优化diff，Vue3 标记和提升所有静态根节点，diff的时候只需要对比动态节点内容
-   打包体积优化：移除了一些不常用的api（inline-template、filter）
-   生命周期的变化：使用setup代替了之前的beforeCreate和created
-   Vue3 的 template 模板支持多个根标签
-   Vuex状态管理：创建实例的方式改变,Vue2为new Store , Vue3为createStore
-   Route 获取页面实例与路由信息：vue2通过this获取router实例，vue3通过使用 getCurrentInstance/ userRoute和userRouter方法获取当前组件实例
-   Props 的使用变化：vue2 通过 this 获取 props 里面的内容，vue3 直接通过 props
-   父子组件传值：vue3 在向父组件传回数据时，如使用的自定义名称，如 backData，则需要在 emits 中定义一下

### 4.谈一谈对 MVVM 的理解？

MVVM是`Model-View-ViewModel`缩写，也就是把`MVC`中的`Controller`演变成`ViewModel`。Model层代表数据模型，View代表UI组件，ViewModel是View和Model层的桥梁，数据会绑定到viewModel层并自动将数据渲染到页面中，视图变化的时候会通知viewModel层更新数据。

### 5.在 Vue2.x 中如何检测数组的变化？

使用了函数劫持的方式，重写了数组的方法，Vue将data中的数组进行了原型链重写，指向了自己定义的数组原型方法。这样当调用数组api时，可以通知依赖更新。如果数组中包含着引用类型，会对数组中的引用类型再次递归遍历进行监控。这样就实现了监测数组变化。

### 6.v-model 双向绑定的原理是什么？

`v-model`本质就是一个语法糖，可以看成是`value + input`方法的语法糖。 可以通过model属性的`prop`和`event`属性来进行自定义。原生的v-model，会根据标签的不同生成不同的事件和属性 。

### 7.vue2.x 和 vuex3.x 渲染器的 diff 算法分别说一下？

简单来说，diff算法有以下过程

-   同级比较，再比较子节点
-   先判断一方有子节点一方没有子节点的情况(如果新的children没有子节点，将旧的子节点移除)
-   比较都有子节点的情况(核心diff)
-   递归比较子节点

正常Diff两个树的时间复杂度是`O(n^3)`，但实际情况下我们很少会进行`跨层级的移动DOM`，所以Vue将Diff进行了优化，从`O(n^3) -> O(n)`，只有当新旧children都为多个子节点时才需要用核心的Diff算法进行同层级比较。

Vue2的核心Diff算法采用了`双端比较`的算法，同时从新旧children的两端开始进行比较，借助key值找到可复用的节点，再进行相关操作。相比React的Diff算法，同样情况下可以减少移动节点次数，减少不必要的性能损耗，更加的优雅。

Vue3.x借鉴了 [ivi](https://link.juejin.cn/?target=https%3A%2F%2Fgithub.com%2Flocalvoid%2Fivi "https://link.juejin.cn?target=https%3A%2F%2Fgithub.com%2Flocalvoid%2Fivi")算法和 [inferno](https://link.juejin.cn/?target=https%3A%2F%2Fgithub.com%2Finfernojs%2Finferno "https://link.juejin.cn?target=https%3A%2F%2Fgithub.com%2Finfernojs%2Finferno")算法

在创建VNode时就确定其类型，以及在`mount/patch`的过程中采用`位运算`来判断一个VNode的类型，在这个基础之上再配合核心的Diff算法，使得性能上较Vue2.x有了提升。(实际的实现可以结合Vue3.x源码看。)

该算法中还运用了`动态规划`的思想求解最长递归子序列。

### 8.vue组件通信方式有哪些及原理

父子组件通信

父->子`props`，子->父 `$on、$emit`

获取父子组件实例 `$parent、$children`

`Ref` 获取实例的方式调用组件的属性或者方法

`Provide、inject` 官方不推荐使用，但是写组件库时很常用

兄弟组件通信

```javascript
Event Bus` 实现跨组件通信 `Vue.prototype.$bus = new Vue
Vuex
```

跨级组件通信

```bash
Vuex
$attrs、$listeners
```

### 9\. Vue的路由实现, hash路由和history路由实现原理说一下

```go
`location.hash`的值实际就是URL中`#`后面的东西。
```

history实际采用了HTML5中提供的API来实现，主要有`history.pushState()`和`history.replaceState()`。

### 10\. 说一下 v-if 与 v-show 的区别

当条件不成立时，`v-if`不会渲染DOM元素，`v-show`操作的是样式(display)，切换当前DOM的显示和隐藏。

### 11\. keep-alive的常用属性有哪些及实现原理

`keep-alive`可以实现组件缓存，当组件切换时不会对当前组件进行卸载。

常用的两个属性`include/exclude`，允许组件有条件的进行缓存。

两个生命周期`activated/deactivated`，用来得知当前组件是否处于活跃状态。

keep-alive的中还运用了`LRU(Least Recently Used)`算法。

### 12\. nextTick 的作用是什么？他的实现原理是什么？

在下次 DOM 更新循环结束之后执行延迟回调。nextTick主要使用了宏任务和微任务。根据执行环境分别尝试采用

-   Promise
-   MutationObserver
-   setImmediate
-   如果以上都不行则采用setTimeout

定义了一个异步方法，多次调用nextTick会将方法存入队列中，通过这个异步方法清空当前队列。

### 13.说一下 Vue SSR 的实现原理

SSR也就是服务端渲染，`也就是将Vue在客户端把标签渲染成HTML的工作放在服务端完成，然后再把html直接返回给客户端`。

SSR有着更好的SEO、并且首屏加载速度更快等优点。不过它也有一些缺点，比如我们的开发条件会受到限制，服务器端渲染只支持`beforeCreate`和`created`两个钩子，当我们需要一些外部扩展库时需要特殊处理，服务端渲染应用程序也需要处于Node.js的运行环境。还有就是服务器会有更大的负载需求。

### 14.Vue 组件的 data 为什么必须是函数

一个组件被复用多次的话，也就会创建多个实例。本质上，`这些实例用的都是同一个构造函数`。如果data是对象的话，对象属于引用类型，会影响到所有的实例。所以为了保证组件不同的实例之间data不冲突，data必须是一个函数。

### 15.说一下 Vue 的 computed 的实现原理

当组件实例触发生命周期函数 beforeCreate 后，它会做一系列事情，其中就包括对 computed 的处理。

它会遍历 computed 配置中的所有属性，为每一个属性创建一个 Watcher 对象，并传入一个函数，该函数的本质其实就是 computed 配置中的 getter，这样一来，getter 运行过程中就会收集依赖

但是和渲染函数不同，为计算属性创建的 Watcher 不会立即执行，因为要考虑到该计算属性是否会被渲染函数使用，如果没有使用，就不会得到执行。因此，在创建 Watcher 的时候，它使用了 lazy 配置，lazy 配置可以让 Watcher 不会立即执行。

收到 lazy 的影响，Watcher 内部会保存两个关键属性来实现缓存，一个是 value，一个是 dirty

value 属性用于保存 Watcher 运行的结果，受 lazy 的影响，该值在最开始是 undefined

dirty 属性用于指示当前的 value 是否已经过时了，即是否为脏值，受 lazy 的影响，该值在最开始是 true

Watcher 创建好后，vue 会使用代理模式，将计算属性挂载到组件实例中

当读取计算属性时，vue 检查其对应的 Watcher 是否是脏值，如果是，则运行函数，计算依赖，并得到对应的值，保存在 Watcher 的 value 中，然后设置 dirty 为 false，然后返回。

如果 dirty 为 false，则直接返回 watcher 的 value

巧妙的是，在依赖收集时，被依赖的数据不仅会收集到计算属性的 Watcher，还会收集到组件的 Watcher

当计算属性的依赖变化时，会先触发计算属性的 Watcher 执行，此时，它只需设置 dirty 为 true 即可，不做任何处理。

由于依赖同时会收集到组件的 Watcher，因此组件会重新渲染，而重新渲染时又读取到了计算属性，由于计算属性目前已为 dirty，因此会重新运行 getter 进行运算

而对于计算属性的 setter，则极其简单，当设置计算属性时，直接运行 setter 即可。

### 16.说一下 Vue complier 的实现原理是什么样的？

在使用 vue 的时候，我们有两种方式来创建我们的 HTML 页面，第一种情况，也是大多情况下，我们会使用模板 template 的方式，因为这更易读易懂也是官方推荐的方法；第二种情况是使用 render 函数来生成 HTML，它比 template 更接近最终结果。

complier 的主要作用是解析模板，生成渲染模板的 render， 而 render 的作用主要是为了生成 VNode

complier 主要分为 3 大块：

-   parse：接受 template 原始模板，按着模板的节点和数据生成对应的 ast
-   optimize：遍历 ast 的每一个节点，标记静态节点，这样就知道哪部分不会变化，于是在页面需要更新时，通过 diff 减少去对比这部分DOM，提升性能
-   generate 把前两步生成完善的 ast，组成 render 字符串，然后将 render 字符串通过 new Function 的方式转换成渲染函数

### 17.Vue 与 Angular 以及 React 的区别是什么？

[React](https://link.juejin.cn/?target=https%3A%2F%2Fv2.cn.vuejs.org%2Fv2%2Fguide%2Fcomparison.html%23React "https://v2.cn.vuejs.org/v2/guide/comparison.html#React")

React 和 Vue 有许多相似之处，它们都有：

-   使用 Virtual DOM
-   提供了响应式 (Reactive) 和组件化 (Composable) 的视图组件。
-   将注意力集中保持在核心库，而将其他功能如路由和全局状态管理交给相关的库。

由于有着众多的相似处，我们会用更多的时间在这一块进行比较。这里我们不只保证技术内容的准确性，同时也兼顾了平衡的考量。我们需要承认 React 比 Vue 更好的地方，比如更丰富的生态系统。

[AngularJS (Angular 1)](https://link.juejin.cn/?target=https%3A%2F%2Fv2.cn.vuejs.org%2Fv2%2Fguide%2Fcomparison.html%23AngularJS-Angular-1 "https://v2.cn.vuejs.org/v2/guide/comparison.html#AngularJS-Angular-1")

Vue 的一些语法和 AngularJS 的很相似 (例如 `v-if` vs `ng-if`)。因为 AngularJS 是 Vue 早期开发的灵感来源。然而，AngularJS 中存在的许多问题，在 Vue 中已经得到解决。

详细可以参阅：[cn.vuejs.org/v2/guide/co…](https://link.juejin.cn/?target=https%3A%2F%2Fcn.vuejs.org%2Fv2%2Fguide%2Fcomparison.html "https://link.juejin.cn/?target=https%3A%2F%2Fcn.vuejs.org%2Fv2%2Fguide%2Fcomparison.html")

建议面试前通读一遍该篇文档，然后进行适当的总结。

### 18.说一下 watch 与 computed 的区别是什么？以及他们的使用场景分别是什么？

区别：

-   都是观察数据变化的（相同）
-   计算属性将会混入到 vue 的实例中，所以需要监听自定义变量；watch 监听 data 、props 里面数据的变化；
-   computed 有缓存，它依赖的值变了才会重新计算，watch 没有；
-   watch 支持异步，computed 不支持；
-   watch 是一对多（监听某一个值变化，执行对应操作）；computed 是多对一（监听属性依赖于其他属性）
-   watch 监听函数接收两个参数，第一个是最新值，第二个是输入之前的值；
-   computed 属性是函数时，都有 get 和 set 方法，默认走 get 方法，get 必须有返回值（return）

watch 的 参数：

-   deep：深度监听
-   immediate ：组件加载立即触发回调函数执行

computed 缓存原理：

conputed本质是一个惰性的观察者；当计算数据存在于 data 或者 props里时会被警告；

vue 初次运行会对 computed 属性做初始化处理（initComputed），初始化的时候会对每一个 computed 属性用 watcher 包装起来 ，这里面会生成一个 dirty 属性值为 true；然后执行 defineComputed 函数来计算，计算之后会将 dirty 值变为 false，这里会根据 dirty 值来判断是否需要重新计算；如果属性依赖的数据发生变化，computed 的 watcher 会把 dirty 变为 true，这样就会重新计算 computed 属性的值。

### 19.说一下你知道的 vue 修饰符都有哪些？

在 _vue_ 中修饰符可以分为 _3_ 类：

-   事件修饰符
-   按键修饰符
-   表单修饰符

**事件修饰符**

在事件处理程序中调用 _event.preventDefault_ 或 _event.stopPropagation_ 方法是非常常见的需求。尽管可以在 _methods_ 中轻松实现这点，但更好的方式是：_methods_ 只有纯粹的数据逻辑，而不是去处理 _DOM_ 事件细节。

为了解决这个问题，_vue_ 为 _v-on_ 提供了事件修饰符。通过由点 _._ 表示的指令后缀来调用修饰符。

常见的事件修饰符如下：

-   _.stop_：阻止冒泡。
-   _.prevent_：阻止默认事件。
-   _.capture_：使用事件捕获模式。
-   _.self_：只在当前元素本身触发。
-   _.once_：只触发一次。
-   _.passive_：默认行为将会立即触发。

**按键修饰符**

除了事件修饰符以外，在 _vue_ 中还提供了有鼠标修饰符，键值修饰符，系统修饰符等功能。

-   ._left_：左键
-   ._right_：右键
-   ._middle_：滚轮
-   ._enter_：回车
-   ._tab_：制表键
-   ._delete_：捕获 “删除” 和 “退格” 键
-   ._esc_：返回
-   ._space_：空格
-   ._up_：上
-   ._down_：下
-   ._left_：左
-   ._right_：右
-   ._ctrl_：_ctrl_ 键
-   ._alt_：_alt_ 键
-   ._shift_：_shift_ 键
-   ._meta_：_meta_ 键

**表单修饰符**

_vue_ 同样也为表单控件也提供了修饰符，常见的有 _.lazy_、 _.number_ 和 _.trim_。

-   ._lazy_：在文本框失去焦点时才会渲染
-   ._number_：将文本框中所输入的内容转换为number类型
-   ._trim_：可以自动过滤输入首尾的空格

### 20.如何实现 vue 项目中的性能优化？

**编码阶段**

-   尽量减少 _data_ 中的数据，_data_ 中的数据都会增加 _getter_ 和 _setter_，会收集对应的 _watcher_
-   _v-if_ 和 _v-for_ 不能连用
-   如果需要使用 _v-for_ 给每项元素绑定事件时使用事件代理
-   _SPA_ 页面采用 _keep-alive_ 缓存组件
-   在更多的情况下，使用 _v-if_ 替代 _v-show_
-   _key_ 保证唯一
-   使用路由懒加载、异步组件
-   防抖、节流
-   第三方模块按需导入
-   长列表滚动到可视区域动态加载
-   图片懒加载

**_SEO_ 优化**

-   预渲染
-   服务端渲染 _SSR_

**打包优化**

-   压缩代码
-   _Tree Shaking/Scope Hoisting_
-   使用 _cdn_ 加载第三方模块
-   多线程打包 _happypack_
-   _splitChunks_ 抽离公共文件
-   _sourceMap_ 优化

**用户体验**

-   骨架屏
-   _PWA_

还可以使用缓存(客户端缓存、服务端缓存)优化、服务端开启 _gzip_ 压缩等。

### 21.vue 中的 spa 应用如何优化首屏加载速度?

优化首屏加载可以从这几个方面开始：

-   请求优化：CDN 将第三方的类库放到 CDN 上，能够大幅度减少生产环境中的项目体积，另外 CDN 能够实时地根据网络流量和各节点的连接、负载状况以及到用户的距离和响应时间等综合信息将用户的请求重新导向离用户最近的服务节点上。
-   缓存：将长时间不会改变的第三方类库或者静态资源设置为强缓存，将 max-age 设置为一个非常长的时间，再将访问路径加上哈希达到哈希值变了以后保证获取到最新资源，好的缓存策略有助于减轻服务器的压力，并且显著的提升用户的体验
-   gzip：开启 gzip 压缩，通常开启 gzip 压缩能够有效的缩小传输资源的大小。
-   http2：如果系统首屏同一时间需要加载的静态资源非常多，但是浏览器对同域名的 tcp 连接数量是有限制的(chrome 为 6 个)超过规定数量的 tcp 连接，则必须要等到之前的请求收到响应后才能继续发送，而 http2 则可以在多个 tcp 连接中并发多个请求没有限制，在一些网络较差的环境开启 http2 性能提升尤为明显。
-   懒加载：当 url 匹配到相应的路径时，通过 import 动态加载页面组件，这样首屏的代码量会大幅减少，webpack 会把动态加载的页面组件分离成单独的一个 chunk.js 文件
-   预渲染：由于浏览器在渲染出页面之前，需要先加载和解析相应的 html、css 和 js 文件，为此会有一段白屏的时间，可以添加loading，或者骨架屏幕尽可能的减少白屏对用户的影响体积优化
-   合理使用第三方库：对于一些第三方 ui 框架、类库，尽量使用按需加载，减少打包体积
-   使用可视化工具分析打包后的模块体积：webpack-bundle- analyzer 这个插件在每次打包后能够更加直观的分析打包后模块的体积，再对其中比较大的模块进行优化
-   提高代码使用率：利用代码分割，将脚本中无需立即调用的代码在代码构建时转变为异步加载的过程
-   封装：构建良好的项目架构，按照项目需求就行全局组件，插件，过滤器，指令，utils 等做一 些公共封装，可以有效减少我们的代码量，而且更容易维护资源优化
-   图片懒加载：使用图片懒加载可以优化同一时间减少 http 请求开销，避免显示图片导致的画面抖动，提高用户体验
-   使用 svg 图标：相对于用一张图片来表示图标，svg 拥有更好的图片质量，体积更小，并且不需要开启额外的 http 请求
-   压缩图片：可以使用 image-webpack-loader，在用户肉眼分辨不清的情况下一定程度上压缩图片

### 22.Vue 中的 Key 的作用是什么？

**_key_ 的作用主要是为了高效的更新虚拟 _DOM_** 。另外 _vue_ 中在使用相同标签名元素的过渡切换时，也会使用到 _key_ 属性，其目的也是为了让 _vue_ 可以区分它们，否则 _vue_ 只会替换其内部属性而不会触发过渡效果。

其实不只是 _vue_，_react_ 中在执行列表渲染时也会要求给每个组件添加上 _key_ 这个属性。

要解释 _key_ 的作用，不得不先介绍一下虚拟 _DOM_ 的 _Diff_ 算法了。

我们知道，_vue_ 和 _react_ 都实现了一套虚拟 _DOM_，使我们可以不直接操作 _DOM_ 元素，只操作数据便可以重新渲染页面。而隐藏在背后的原理便是其高效的 _Diff_ 算法。

_vue_ 和 _react_ 的虚拟 _DOM_ 的 _Diff_ 算法大致相同，其核心有以下两点：

-   两个相同的组件产生类似的 _DOM_ 结构，不同的组件产生不同的 _DOM_ 结构。
-   同一层级的一组节点，他们可以通过唯一的 _id_ 进行区分。

基于以上这两点，使得虚拟 _DOM_ 的 _Diff_ 算法的复杂度从 _O(n^3)_ 降到了 _O(n)_ 。

![image-20210821142057777](https://p3-juejin.byteimg.com/tos-cn-i-k3u1fbpfcp/3f7a791600264ef7b71c322ca1a70245~tplv-k3u1fbpfcp-jj-mark:3024:0:0:0:q75.awebp#?w=838&h=442&s=20166&e=webp&b=fefdfd)

当页面的数据发生变化时，_Diff_ 算法只会比较同一层级的节点：

-   如果节点类型不同，直接干掉前面的节点，再创建并插入新的节点，不会再比较这个节点以后的子节点了。
-   如果节点类型相同，则会重新设置该节点的属性，从而实现节点的更新。

当某一层有很多相同的节点时，也就是列表节点时，_Diff_ 算法的更新过程默认情况下也是遵循以上原则。

比如一下这个情况：

![img](https://p3-juejin.byteimg.com/tos-cn-i-k3u1fbpfcp/d795dacc50f94f8bbe213246061607da~tplv-k3u1fbpfcp-jj-mark:3024:0:0:0:q75.awebp#?w=477&h=191&s=4074&e=webp&b=fefefe)

我们希望可以在 _B_ 和 _C_ 之间加一个 _F_，_Diff_ 算法默认执行起来是这样的：

![img](https://p3-juejin.byteimg.com/tos-cn-i-k3u1fbpfcp/f82060bef8d34625aaf00f00be7b902e~tplv-k3u1fbpfcp-jj-mark:3024:0:0:0:q75.awebp#?w=572&h=215&s=7854&e=webp&b=fefefe)

即把 _C_ 更新成 _F_，_D_ 更新成 _C_，_E_ 更新成 _D_，最后再插入 _E_

是不是很没有效率？

所以我们需要使用 _key_ 来给每个节点做一个唯一标识，_Diff_ 算法就可以正确的识别此节点，找到正确的位置区插入新的节点。

![img](https://p3-juejin.byteimg.com/tos-cn-i-k3u1fbpfcp/5a881df19c394606b2204041ac380667~tplv-k3u1fbpfcp-jj-mark:3024:0:0:0:q75.awebp#?w=452&h=130&s=7512&e=webp&b=fdfdfd)

### 23.组件中写 name 选项有哪些好处

-   可以通过名字找到对应的组件（ 递归组件：组件自身调用自身 ）
-   可以通过 _name_ 属性实现缓存功能（_keep-alive_）
-   可以通过 _name_ 来识别组件（跨级组件通信时非常重要）
-   使用 _vue-devtools_ 调试工具里显示的组见名称是由 _vue_ 中组件 _name_ 决定的

### 24.说一下 ref 的作用是什么？

_ref_ 的作用是被用来给元素或子组件注册引用信息。引用信息将会注册在父组件的 _$refs_ 对象上。其特点是：

-   如果在普通的 _DOM_ 元素上使用，引用指向的就是 _DOM_ 元素
-   如果用在子组件上，引用就指向组件实例

所以常见的使用场景有：

1.  基本用法，本页面获取 _DOM_ 元素
2.  获取子组件中的 _data_
3.  调用子组件中的方法

### 25.你的接口请求一般放在哪个生命周期中？为什么要这样做？

接口请求可以放在钩子函数 _created、beforeMount、mounted_ 中进行调用，因为在这三个钩子函数中，_data_ 已经创建，可以将服务端端返回的数据进行赋值。

但是推荐在 _created_ 钩子函数中调用异步请求，因为在 _created_ 钩子函数中调用异步请求有以下优点：

-   能更快获取到服务端数据，减少页面 _loading_ 时间
-   _SSR_ 不支持 _beforeMount 、mounted_ 钩子函数，所以放在 _created_ 中有助于代码的一致性
-   _created_ 是在模板渲染成 _html_ 前调用，即通常初始化某些属性值，然后再渲染成视图。如果在 _mounted_ 钩子函数中请求数据可能导致页面闪屏问题

PS.未完待续，文中答案有误也欢迎评论指出！

**另外作者也在找工作，欢迎公司有HC的同学内推，base地：深圳、广州或长沙。**

---

2023-10-19 735 发布于广东

版权

举报

版权声明：

本文内容由阿里云实名注册用户自发贡献，版权归原作者所有，阿里云开发者社区不拥有其著作权，亦不承担相应法律责任。具体规则请查看《 [阿里云开发者社区用户服务协议](https://developer.aliyun.com/article/768092)》和 《[阿里云开发者社区知识产权保护指引](https://developer.aliyun.com/article/768093)》。如果您发现本社区中有涉嫌抄袭的内容，填写 [侵权投诉表单](https://yida.alibaba-inc.com/o/right)进行举报，一经查实，本社区将立刻删除涉嫌侵权内容。

_等风来，不如追风去。 —— 一禅小和尚_

## 一、Vue生命周期

### **1\. 1有哪些生命周期**

> 系统自带：
> 
>  beforeCreate
> 
>  created
> 
>  beforeMount
> 
>  mounted
> 
>  beforeUpdate
> 
>  updated
> 
>  beforeDestroy
> 
>  destroyed

### **1.2 一旦进入到页面或者组件，会执行哪些生命周期，顺序。**

> beforeCreate
> 
> created
> 
> beforeMount
> 
> mounted

### **1.3 在哪个阶段有$el，在哪个阶段有$data**

>    beforeCreate 啥也没有
> 
>    created  有data没有el
> 
>    beforeMount 有data没有el
> 
>    mounted 都有

### **1.4 如果加入了keep-alive会多哪两个生命周期**

>  activated、deactivated

### **1.5 如果加入了keep-alive，第一次进入组件会执行哪些生命周期？**

> beforeCreate
> 
> created
> 
> beforeMount
> 
> mounted
> 
> activated

### **6\. 如果加入了keep-alive，第二次或者第N次进入组件会执行哪些生命周期？**

> 只执行一个生命周期：activated

## 二、v-show和v-if是干什么？有什么区别？

### 2.1 v-show

显示和隐藏 : display:none进行隐藏 、display:block进行显示    

### 2.2 v-if

创建和删除：remove、append    

### 2.3 区别

显示和隐藏用：v-show

创建和删除用：v-if

频繁切换用：v-show

不频繁切换用：v-if

首次加载：用v-if，不用v-show

为什么：

            如果用v-if可以没有这个盒子，然后再通过v-if进行创建（但是第一次进入页面是没有这个盒子，是不加载的）。

            如果用v-show这个盒子不管是显示还是隐藏，该盒子都是在的（节点都是存在）

### 2.4 使用场景

v-show ： 加入购物车、分享、蒙层这种都基本上用v-show

v-if : 首页栏目切换的时候v-if

## 三、v-if和v-for 优先级

> v-for的优先级要比v-if的优先级高
> 
> 证明这个事情，是在vue.js源码种10997行

```
if (el.staticRoot && !el.staticProcessed) {
   return genStatic(el, state)
 } else if (el.once && !el.onceProcessed) {
   return genOnce(el, state)
 } else if (el.for && !el.forProcessed) {
   return genFor(el, state)
 } else if (el.if && !el.ifProcessed) {
   return genIf(el, state)
 } else if (el.tag === 'template' && !el.slotTarget && !state.pre) {
   return genChildren(el, state) || 'void 0'
 } else if (el.tag === 'slot') {
   return genSlot(el, state)
 } else {
```

AI 代码解读

> 注：v-if和v-for不要写在同一个节点上，这个性能很差。（v-if要写在父节点上）

## 四、ref

> 4.1 是什么？
> 
> 获取dom
> 
> 4.2 场景？
> 
> 如果项目中使用插件，并且插件是要获取dom的，那么就可以使用ref了。

## 五、keep-alive

> 5.1 是什么？
> 
> 缓存组件
> 
> 5.2 一旦使用keep-alive会多倆个生命周期
> 
> activated  deactivated
> 
> 5.3 功能
> 
> 提升性能的

## 六、nextTick

> 6.1 是什么？
> 
> 当dom更新完毕执行内部代码
> 
> 6.2 场景
> 
> 使用插件的时候会用到。例如new Swiper这个插件可能会获取当前元素的宽度或者高度，等dom都加载完毕再去获取宽度和高度就不会有任何问题了。

## 七、computed、methods、watch区别

> computed：计算属性
> 
> 可以监听某些数据的变化，并且有缓存。
> 
> 如果一进入页面调用，就会触发
> 
> methods ： 可以放入函数
> 
> 没有缓存
> 
> 如果一进入页面调用，就会触发
> 
> watch ：监听（路由和数据）
> 
> 当数据发生改变时，才会触发
> 
> 可以得到现在的值和过去的值

## 八、Vue组件的通信（组件的传值）

### 8.1 父传子

父：

```
<HelloWorld :msg="str" />
 <HelloWorld :msg="str" ></HelloWorld>
```

AI 代码解读

子：

```
props:['msg']
 props: {
     msg: String,
 },
```

AI 代码解读

### 8.2 子传父

子：

```
<button @click="changeParentName">改变父组件的name</button>
 export default {
     methods: {
         //子组件的事件
         changeParentName: function() {
             this.$emit('handleChange', 'Jack') // 触发父组件中handleChange事件并传参Jack
             // 注：此处事件名称与父组件中绑定的事件名称要一致
         }
     }
 }
```

AI 代码解读

父：

```
<child @handleChange="changeName"></child>
 methods: {
     changeName(name) {  // name形参是子组件中传入的值Jack
         this.name = name
     }
 }
```

AI 代码解读

### 8.3 兄弟组件传值

> 创建bus作为中转

import Vue from "vue";

export default new Vue;

A组件：

```
<button @click='btn'>HelloWorld按钮</button>
 data () {
     return {
       hlStr:"这是helloWorld组件的数据"
     }
 },
 methods:{
     btn(){
       bus.$emit('selectItem',this.hlStr);
     }
 }
```

AI 代码解读

B组件：

```
created(){
         bus.$on('selectItem',(val)=>{
             console.log( val , 1111);
         })
 }
```

AI 代码解读

## 九、slot插槽

> 使用场景：组件中有些地方的布局可能大多一致，但是细微有些小小变化

## 十、Vue路由的高频面试题

### 10.1 SPA单页面应用和传统页面跳转有什么区别？

SPA跳转是一个页面进行切换

传统页面跳转就是跳转不同的html了

SPA对于seo部分不是特别好，只能收录一个

传统的页面对于seo比较好，多个html文件收录

### 10.2 路径传值

> 显示：

传：

```
this.$router.push({
         path:'/about',
         query:{
           key:'你好'
         }
 })
```

AI 代码解读

接：

this.$route.query

> 隐示：

传：

```
this.$router.push({
         name:'About',
         params:{
           key:'你好'
         }
 })
```

AI 代码解读

接：

this.$route.params

### 10.3 路由的模式

mode: "history"   http://localhost:8080/about

mode:"hash"       http://localhost:8080/#/about

### 10.4 路由导航守卫（拦截、路由钩子函数）

> 全局

beforeEach

beforeResolve

afterEach

> 路由独享

beforeEnter

> 组件内

beforeRouteEnter

beforeRouteUpdate (2.2 新增)

beforeRouteLeave

> 场景：要去拦截，判断用户是否是登录状态。功能：进入地址管理，用户如果没有登录是进入不了地址管理（在进入之前判断拦截），需要先登录。

### 10.5 子路由、动态路由

子路由：children

动态路由：path: '/user/:id'

## 十一、Vuex

### 11.1 Vuex有哪些部分构成

> state、getters、mutations、actions、modules

### 11.2 什么场景用Vuex

> 共享、方便管理、方便维护、组件传值......
> 
> 项目：购物车数据，订单数据，用户的登录信息....

### 11.3 mutations和actions的区别

本质区别：

mutations   必须是同步函数

actions     “可以包含”任意异步操作

使用区别：mutations中可以放入函数，actions也可以放入函数，但是一般我们在mutations中放入函数而actions是提交mutations

## 十二、双向绑定原理

> 通过Object.defineProperty劫持数据发生的改变，如果数据发生改变了（在set中进行赋值的），触发update方法进行更新节点内容（{{ str }}），从而实现了数据双向绑定的原理。

## 十三、diff算法

功能：提升性能

虚拟dom ===》其实就是数据（ 把dom数据化 ）

主流：snabbdom、virtual-dom

snabbdom：[snabbdom - npm](https://www.npmjs.com/package/snabbdom)

### 13.1 搭建环境

> npm init -y
> 
> cnpm install webpack@5 webpack-cli@3 webpack-dev-server@3 -S
> 
> cnpm install snabbdom -S
> 
> 新建webpack.config.js
> 
> 配置webpack.config.js

### 13.2 虚拟节点 和 真实节点

> 虚拟节点：

```
{
   children: undefined
   data: {}
   elm: h1
   key: undefined
   sel: "h1"
   text: "你好h1"
 }
```

AI 代码解读

> 真实节点：

## 你好

### 13.3 新老节点替换的规则

> 1、如果新老节点不是同一个节点名称，那么就暴力删除旧的节点，创建插入新的节点。
> 
> 2、只能同级比较，不能跨层比较。如果跨层那么就暴力删除旧的节点，创建插入新的节点。
> 
> 3、如果是相同节点，又分为很多情况

3.1 新节点有没有children

        如果新的节点没有children，那就证明新节点是文本，那直接把旧的替换成新的文本

3.2 新节点有children

        新的有children，旧的也有children ===》就是diff算法的核心了【3.3】

        新的有children，旧的没有 ===》创建元素添加（把旧的内容删除清空掉，增加新的）

3.3 diff算法的核心（最复杂的情况）

1、 旧前 和 新前

        匹配：旧前的指针++ 、 新前的指针++

2、 旧后 和 新后

        匹配：旧后的指针-- 、 新后的指针--

3、 旧前 和 新后

        匹配：旧前的指针++ 、 新后的指针--

4、 旧后 和 新前

        匹配：旧后的指针-- 、 新前的指针++

5、 以上都不满足条件 ===》查找

        新的指针++，新的添加到页面上并且新在旧的种有，要给旧的复制成undefined

6、 创建或者删除

> \*\*\*注意：如果要提升性能，一定要加入key，key是唯一标示，在更改前后，确认是不是同一个节点。

## 十四、谈一下MVVM框架

> **web1.0时代**
> 
> 文件全在一起，也就是前端和后端的代码全在一起
> 
> 问题：
> 
> 1、前端和后端都是一个人开发。（技术没有侧重点或者责任不够细分）
> 
> 2、项目不好维护。
> 
> 3、html、css、js页面的静态内容没有，后端是没办法工作的（没办法套数据）。
> 
> mvc....都是后端先出的
> 
> **web2.0时代**
> 
> ajax出现了，就可以：前端和后端数据分离了。
> 
> 解决问题：后端不用等前端页面弄完没，后端做后端的事情（写接口）、前端布局、特效、发送请求。
> 
> 问题：
> 
> 1、html、css、js都在一个页面中，单个页面可能内容也是比较多的（也会出现不好维护的情况）。
> 
> **出现了前端的框架MVC、MVVM**
> 
> 解决问题：可以把一个“特别大”页面，进行拆分（组件化），单个组件进行维护
> 
> **什么是MVVM**
> 
> Model-View-的简写
> 
> view : 视图【dom==》在页面中展示的内容】
> 
> model：模型【数据层：vue中的data数据】
> 
> viewModel：视图模型层【就是vue源码】

---

好的！我将为你整理 100 道 Vue 面试题，覆盖 Vue2 和 Vue3 的核心知识点，并为每道题提供完整的代码块示例。题目将涵盖以下几个模块：

___

### 🧱 分类结构预览：

1.  **Vue 基础与模板语法**
    
2.  **响应式系统**
    
3.  **组件系统与通信**
    
4.  **生命周期与钩子**
    
5.  **Composition API（Vue3）**
    
6.  **指令与条件渲染**
    
7.  **事件处理与表单绑定**
    
8.  **插槽与动态组件**
    
9.  **状态管理（Vuex & Pinia）**
    
10.  **Vue Router 与路由守卫**
    
11.  **性能优化与技巧**
    
12.  **TypeScript 与 Vue3**
    
13.  **项目实践与部署**
    
14.  **SSR 与 Nuxt**
    
15.  **测试、调试与工具链**
    

___

我们将按模块依次输出 100 道 Vue 面试题，每题包含：

-   ✅ 面试题目
    
-   🔍 解析说明
    
-   📘 Vue2 示例
    
-   📘 Vue3 示例
    

___

## ✅ 模块一：Vue 基础与模板语法（1–10）

___

### **1\. Vue 中如何实现数据的双向绑定？**

🔍 **解析：**

Vue2 使用 `v-model` 实现 `value` 和 `@input` 的组合；Vue3 改为 `modelValue` + `update:modelValue`。

📘 **Vue2 示例：**

```vue
<template>
  <input v-model="msg" />
</template>

<script>
export default {
  data() {
    return {
      msg: ''
    };
  }
}
</script>
```

📘 **Vue3 示例：**

```vue
<!-- 父组件 -->
<MyInput v-model="msg" />

<!-- 子组件 -->
<template>
  <input :value="modelValue" @input="$emit('update:modelValue', $event.target.value)" />
</template>

<script setup>
defineProps(['modelValue']);
defineEmits(['update:modelValue']);
</script>
```

___

### **2\. Vue 的指令有哪些？**

🔍 **解析：**

常用指令有：

-   `v-bind`：绑定属性
    
-   `v-model`：双向绑定
    
-   `v-if/v-else/v-else-if`：条件渲染
    
-   `v-for`：列表渲染
    
-   `v-on`：事件绑定
    
-   `v-show`：切换显示状态
    
-   `v-html`：插入 HTML
    

📘 **示例：**

```vue
<template>
  <div v-if="isShow">Hello</div>
  <button @click="isShow = !isShow">Toggle</button>
</template>

<script>
export default {
  data() {
    return { isShow: true };
  }
}
</script>
```

___

### **3\. v-if 和 v-show 有什么区别？**

🔍 **解析：**

-   `v-if` 是真正的条件渲染（DOM 创建与销毁）
    
-   `v-show` 是 display 的切换（性能更优）
    

📘 **示例：**

```vue
<template>
  <div>
    <p v-if="visible">使用 v-if</p>
    <p v-show="visible">使用 v-show</p>
    <button @click="visible = !visible">切换</button>
  </div>
</template>

<script>
export default {
  data() {
    return { visible: true };
  }
}
</script>
```

___

### **4\. Vue 如何绑定 HTML 属性？**

🔍 **解析：**

使用 `v-bind` 或简写 `:`。如 `:src="url"`，`:[attr]="value"` 动态绑定属性名。

📘 **示例：**

```vue
<template>
  <img :src="imgUrl" />
</template>

<script>
export default {
  data() {
    return {
      imgUrl: 'https://example.com/logo.png'
    };
  }
}
</script>
```

___

### **5\. v-for 的 key 为什么重要？**

🔍 **解析：**

key 有助于 Vue 精确追踪节点，提升渲染效率，避免错误复用组件状态。

📘 **示例：**

```vue
<template>
  <ul>
    <li v-for="item in list" :key="item.id">{{ item.name }}</li>
  </ul>
</template>

<script>
export default {
  data() {
    return {
      list: [{ id: 1, name: 'A' }, { id: 2, name: 'B' }]
    };
  }
}
</script>
```

___

### **6\. Vue 如何监听用户输入事件？**

🔍 **解析：**

使用 `v-on` 或 `@`，监听事件如 `@click`、`@input` 等。

📘 **示例：**

```vue
<template>
  <input @input="onInput" />
</template>

<script>
export default {
  methods: {
    onInput(e) {
      console.log(e.target.value);
    }
  }
}
</script>
```

___

### **7\. v-model 和 prop + emit 的区别？**

🔍 **解析：**

-   `v-model` 是语法糖（简洁）
    
-   `prop + emit` 是底层机制，更灵活
    

📘 **Vue3 子组件使用：**

```vue
<template>
  <input :value="modelValue" @input="$emit('update:modelValue', $event.target.value)" />
</template>

<script setup>
defineProps(['modelValue']);
defineEmits(['update:modelValue']);
</script>
```

___

### **8\. Vue 模板中如何使用三元表达式？**

🔍 **解析：**

模板插值支持 JavaScript 表达式（不能有语句）。

📘 **示例：**

```vue
<template>
  <p>{{ isAdmin ? '管理员' : '用户' }}</p>
</template>

<script>
export default {
  data() {
    return { isAdmin: true };
  }
}
</script>
```

___

### **9\. Vue 中的 computed 有什么作用？**

🔍 **解析：**

-   计算属性，基于依赖缓存结果
    
-   适合纯函数型逻辑处理
    

📘 **示例：**

```vue
<template>
  <p>总价：{{ total }}</p>
</template>

<script>
export default {
  data() {
    return { price: 100, count: 2 };
  },
  computed: {
    total() {
      return this.price * this.count;
    }
  }
}
</script>
```

___

### **10\. Vue 中的 methods 和 computed 有什么区别？**

🔍 **解析：**

-   `computed` 有缓存，适合依赖数据变化的值
    
-   `methods` 每次调用都重新计算
    

📘 **对比示例：**

```vue
<template>
  <div>
    <p>Computed: {{ doubleCount }}</p>
    <p>Method: {{ getDoubleCount() }}</p>
  </div>
</template>

<script>
export default {
  data() {
    return { count: 5 };
  },
  computed: {
    doubleCount() {
      console.log('computed');
      return this.count * 2;
    }
  },
  methods: {
    getDoubleCount() {
      console.log('method');
      return this.count * 2;
    }
  }
}
</script>
```

___

## ✅ 模块二：响应式系统（11–20）

___

### **11\. Vue 的响应式原理是什么？**

🔍 **解析：**

-   **Vue2** 使用 `Object.defineProperty()` 劫持 data 属性；
    
-   **Vue3** 使用 `Proxy` 实现响应式系统，更强大、可嵌套、支持数组等结构。
    

📘 **Vue2 简化示例：**

```js
let data = {};
Object.defineProperty(data, 'msg', {
  get() {
    console.log('读取 msg');
    return 'hello';
  },
  set(newVal) {
    console.log('设置 msg', newVal);
  }
});
data.msg = 'hi';
```

📘 **Vue3 示例：**

```js
import { reactive, effect } from 'vue';

const state = reactive({ count: 0 });

effect(() => {
  console.log('count 是：', state.count);
});

state.count++; // 触发依赖收集与响应
```

___

### **12\. Vue3 中 reactive 和 ref 的区别？**

🔍 **解析：**

|对比|`reactive`|`ref`|
|---|---|---|
|类型|对象响应式|基本类型响应式（也可包对象）|
|返回|响应式对象|包装对象（`.value`）|
|使用场景|多属性对象|单值、布尔值、字符串等|

📘 **示例：**

```js
import { reactive, ref } from 'vue';

const obj = reactive({ a: 1 });
const num = ref(10);

console.log(obj.a);     // 1
console.log(num.value); // 10
```

___

### **13\. Vue 中 watch 与 computed 的区别？**

🔍 **解析：**

-   `computed` 是依赖值的衍生属性（有缓存）
    
-   `watch` 是监听副作用（执行回调）
    

📘 **示例：**

```js
import { ref, watch, computed } from 'vue';

const count = ref(0);
const double = computed(() => count.value * 2);

watch(count, (newVal, oldVal) => {
  console.log(`count 从 ${oldVal} 变为 ${newVal}`);
});
```

___

### **14\. Vue2 如何实现响应式数组监听？**

🔍 **解析：**

Vue2 中重写了数组的变更方法（如 push、splice、shift、pop 等），来实现响应式，但直接用 `arr[0] = val` 是不会响应的。

📘 **示例：**

```js
let vm = new Vue({
  data() {
    return {
      list: [1, 2, 3]
    };
  }
});
vm.list.push(4); // 可响应
vm.list[0] = 100; // 不可响应，需使用 $set
```

___

### **15\. 如何深度监听对象变化？**

🔍 **解析：**

使用 `watch` 的 `deep: true` 选项。

📘 **示例：**

```js
watch(
  () => state.obj,
  (newVal) => {
    console.log('对象发生变化', newVal);
  },
  { deep: true }
);
```

___

### **16\. 为什么 Vue2 不能监听对象新增属性？**

🔍 **解析：**

Vue2 的响应式依赖 `Object.defineProperty`，只能劫持已存在属性，新增属性不会自动变成响应式。

📘 **示例：**

```js
vm.obj.newKey = 123; // 无效
vm.$set(vm.obj, 'newKey', 123); // 有效
```

___

### **17\. Vue3 是如何解决 Vue2 的响应式缺陷的？**

🔍 **解析：**

Vue3 使用 `Proxy` 重构响应式系统，可代理整个对象，支持深层嵌套和属性动态添加。

📘 **示例：**

```js
const state = reactive({});
state.a = 1; // 直接添加新属性也是响应式
```

___

### **18\. ref 包装对象和 reactive 的区别？**

🔍 **解析：**

-   `ref({})` 返回的是对象的响应式包装（取值需 `.value`）
    
-   `reactive({})` 直接返回响应式对象
    

📘 **示例：**

```js
const obj1 = ref({ a: 1 });
const obj2 = reactive({ a: 1 });

console.log(obj1.value.a); // ref
console.log(obj2.a);       // reactive
```

___

### **19\. readonly 有什么作用？**

🔍 **解析：**

`readonly()` 可创建只读响应式对象，适用于防止外部修改。

📘 **示例：**

```js
import { reactive, readonly } from 'vue';

const state = reactive({ count: 0 });
const roState = readonly(state);

roState.count = 100; // 会提示警告
```

___

### **20\. shallowReactive 和 shallowRef 有什么区别？**

🔍 **解析：**

|API|说明|
|---|---|
|`shallowReactive`|只处理一层响应式|
|`shallowRef`|ref，只追踪顶层 `.value`|

📘 **示例：**

```js
import { shallowReactive, shallowRef } from 'vue';

const obj = shallowReactive({ nested: { num: 1 } });
const num = shallowRef(0);

obj.nested.num = 2; // 不响应
num.value = 10;     // 响应
```

___

✅ 模块三：组件系统与通信（21–30）

___

### **21\. 父组件如何向子组件传值？**

🔍 **解析：**

使用 `props` 传递数据。

📘 **Vue2 示例：**

```vue
<!-- Parent.vue -->
<template>
  <Child :msg="parentMsg" />
</template>

<script>
import Child from './Child.vue';
export default {
  components: { Child },
  data() {
    return { parentMsg: 'hello from parent' };
  }
};
</script>
```

```vue
<!-- Child.vue -->
<template>
  <p>{{ msg }}</p>
</template>

<script>
export default {
  props: ['msg']
};
</script>
```

📘 **Vue3 示例：**

```vue
<!-- Child.vue -->
<script setup>
defineProps(['msg']);
</script>

<template>
  <p>{{ msg }}</p>
</template>
```

___

### **22\. 子组件如何向父组件传值？**

🔍 **解析：**

通过 `$emit` 或 Vue3 中的 `defineEmits` 触发自定义事件。

📘 **Vue2 示例：**

```vue
<!-- Child.vue -->
<template>
  <button @click="$emit('customEvent', '子组件数据')">传值</button>
</template>
```

```vue
<!-- Parent.vue -->
<Child @customEvent="handleChildData" />

<script>
methods: {
  handleChildData(data) {
    console.log('来自子组件的数据：', data);
  }
}
</script>
```

📘 **Vue3 示例：**

```vue
<!-- Child.vue -->
<script setup>
const emit = defineEmits(['customEvent']);
</script>

<template>
  <button @click="emit('customEvent', 'Hello from child')">传值</button>
</template>
```

___

### **23\. 非父子组件如何通信？**

🔍 **解析：**

1.  使用事件总线（Vue2 常用）
    
2.  使用状态管理（Vuex / Pinia）
    
3.  使用 provide/inject（父链传递）
    

📘 **事件总线（Vue2）：**

```js
// bus.js
import Vue from 'vue';
export const EventBus = new Vue();
```

```js
// 组件A触发
EventBus.$emit('msg', 'hello');

// 组件B监听
EventBus.$on('msg', (val) => console.log(val));
```

___

### **24\. 如何使用 `provide` 和 `inject` 实现通信？**

🔍 **解析：**

适合祖孙组件通信；Vue2 支持基本用法，Vue3 更灵活。

📘 **Vue3 示例：**

```vue
<!-- 父组件 -->
<script setup>
import { provide } from 'vue';
provide('themeColor', 'red');
</script>
```

```vue
<!-- 孙组件 -->
<script setup>
import { inject } from 'vue';
const color = inject('themeColor');
</script>

<template><div :style="{ color }">文字</div></template>
```

___

### **25\. Vue 组件的生命周期有哪些？**

🔍 **解析：**

-   Vue2：`beforeCreate → created → beforeMount → mounted → beforeUpdate → updated → beforeDestroy → destroyed`
    
-   Vue3：组合式 API 中使用 `onMounted()`、`onUnmounted()` 等
    

📘 **Vue3 示例：**

```js
import { onMounted, onUnmounted } from 'vue';

onMounted(() => {
  console.log('组件挂载');
});
onUnmounted(() => {
  console.log('组件卸载');
});
```

___

### **26\. Vue2 中的 `keep-alive` 有什么作用？**

🔍 **解析：**

`<keep-alive>` 用于缓存组件状态，避免重复渲染，常用于 tab 页面或表单。

📘 **示例：**

```vue
<keep-alive>
  <component :is="currentView" />
</keep-alive>
```

___

### **27\. `v-model` 在自定义组件中如何实现？**

🔍 **解析：**

-   Vue2：通过 `value` prop + `input` 事件
    
-   Vue3：使用 `modelValue` + `update:modelValue`
    

📘 **Vue3 示例：**

```vue
<!-- MyInput.vue -->
<script setup>
defineProps(['modelValue']);
defineEmits(['update:modelValue']);
</script>

<template>
  <input :value="modelValue" @input="$emit('update:modelValue', $event.target.value)" />
</template>
```

___

### **28\. 如何实现具名插槽？**

🔍 **解析：**

插槽可以具名，适用于组件结构灵活时。

📘 **示例：**

```vue
<!-- MyLayout.vue -->
<template>
  <header><slot name="header" /></header>
  <main><slot /></main>
  <footer><slot name="footer" /></footer>
</template>
```

```vue
<!-- 使用 -->
<MyLayout>
  <template #header><h1>顶部</h1></template>
  <p>中间内容</p>
  <template #footer><p>底部</p></template>
</MyLayout>
```

___

### **29\. 动态组件是如何实现的？**

🔍 **解析：**

通过 `<component :is="componentName" />` 实现动态切换组件。

📘 **示例：**

```vue
<template>
  <component :is="currentComponent" />
</template>

<script>
import A from './A.vue';
import B from './B.vue';

export default {
  data() {
    return {
      currentComponent: 'A'
    };
  },
  components: { A, B }
}
</script>
```

___

### **30\. 子组件如何访问父组件实例？**

🔍 **解析：**

-   Vue2 可使用 `this.$parent`
    
-   Vue3 推荐使用 `provide/inject`
    

📘 **Vue2 示例：**

```js
mounted() {
  console.log('父组件 msg:', this.$parent.msg);
}
```

⚠️ 注意：这是一种紧耦合方式，不推荐频繁使用。

___

## ✅ 模块四：生命周期与钩子（31–40）

___

### **31\. Vue2 生命周期的执行顺序是什么？每个阶段做什么？**

🔍 **解析：**

**Vue2 生命周期顺序如下：**

```mipsasm
beforeCreate → created → beforeMount → mounted → beforeUpdate → updated → beforeDestroy → destroyed
```

📘 **用途简要说明：**

|阶段|说明|
|---|---|
|beforeCreate|实例初始化，data/props 不可访问|
|created|已创建实例，可访问数据、methods，适合发请求|
|beforeMount|模板编译前|
|mounted|DOM 已挂载，适合操作 DOM|
|beforeUpdate|数据变更但 DOM 未更新|
|updated|DOM 已完成更新|
|beforeDestroy|实例销毁前|
|destroyed|实例已销毁，事件解绑等|

📘 **示例代码：**

```js
export default {
  beforeCreate() {
    console.log('beforeCreate');
  },
  created() {
    console.log('created');
  },
  mounted() {
    console.log('mounted');
  },
  beforeDestroy() {
    console.log('beforeDestroy');
  },
  destroyed() {
    console.log('destroyed');
  }
};
```

___

### **32\. Vue3 的生命周期钩子如何写？**

🔍 **解析：**

使用 Composition API 中的 `onXxx()` 函数。

📘 **示例：**

```js
import { onMounted, onBeforeUnmount } from 'vue';

onMounted(() => {
  console.log('组件已挂载');
});

onBeforeUnmount(() => {
  console.log('组件即将卸载');
});
```

___

### **33\. 在 `mounted` 和 `created` 中发请求有什么区别？**

🔍 **解析：**

-   `created`：数据已初始化，但 DOM 未挂载 → 更快，适合数据准备
    
-   `mounted`：DOM 已挂载 → 若请求依赖 DOM，则用 mounted
    

📘 **示例：**

```js
created() {
  axios.get('/api/list').then(res => {
    this.list = res.data;
  });
}
```

___

### **34\. 哪些生命周期在服务端渲染（SSR）中不会执行？**

🔍 **解析：**

在 SSR 中，`beforeMount`、`mounted`、`updated` 等涉及 DOM 的生命周期不会被执行。

___

### **35\. Vue3 中的 `setup` 是在什么时候执行的？**

🔍 **解析：**

`setup()` 是在组件创建前执行的，是 Composition API 的入口，比 Vue2 的 `created` 更早，不能访问 `this`。

📘 **示例：**

```js
<script setup>
console.log('setup 执行'); // 在生命周期最开始
</script>
```

___

### **36\. 生命周期中做 DOM 操作应该选哪个钩子？**

🔍 **解析：**

**Vue2**：`mounted`，因为此时 DOM 已插入

**Vue3**：`onMounted`

📘 **Vue3 示例：**

```js
onMounted(() => {
  const el = document.getElementById('myDiv');
  console.log(el.innerText);
});
```

___

### **37\. 如何监听组件销毁？可以做什么？**

🔍 **解析：**

使用：

-   Vue2：`beforeDestroy`, `destroyed`
    
-   Vue3：`onBeforeUnmount`, `onUnmounted`
    

📘 **示例：**

```js
onBeforeUnmount(() => {
  console.log('组件将被卸载');
});
```

常用于：

-   清理定时器
    
-   移除事件监听器
    
-   取消网络请求
    

___

### **38\. Vue3 的 `onUpdated` 和 `watchEffect` 有什么区别？**

🔍 **解析：**

-   `onUpdated`：在 DOM 更新后触发
    
-   `watchEffect`：响应式副作用追踪，更早触发，适用于数据变动时执行副作用逻辑
    

📘 **示例：**

```js
watchEffect(() => {
  console.log('数据变了，自动运行');
});

onUpdated(() => {
  console.log('DOM 更新完毕');
});
```

___

### **39\. 生命周期中哪些适合发请求？**

🔍 **解析：**

-   **Vue2**：`created`（推荐）、`mounted`（如果依赖 DOM）
    
-   **Vue3**：`setup` 中直接写或用 `onMounted`（推荐）
    

___

### **40\. 如何在 Vue3 中封装通用的生命周期逻辑？**

🔍 **解析：**

可通过 **组合函数** 封装生命周期逻辑，便于复用。

📘 **示例：**

```js
// usePageLog.js
import { onMounted, onUnmounted } from 'vue';

export function usePageLog() {
  onMounted(() => console.log('页面打开'));
  onUnmounted(() => console.log('页面关闭'));
}
```

```js
// 组件中使用
import { usePageLog } from './usePageLog';
usePageLog();
```

___

## ✅ 模块五：指令与模板语法（41–50）

___

### **41\. Vue 的模板语法有哪些核心语法？**

🔍 **解析：**

-   插值语法：`{{ msg }}`
    
-   指令语法：`v-bind`, `v-if`, `v-for`, `v-model`, `v-on` 等
    
-   缩写：
    
    -   `:` => `v-bind:`
        
    -   `@` => `v-on:`
        

📘 **示例：**

```vue
<template>
  <div :title="tip" v-if="visible">
    {{ msg }}
  </div>
</template>
```

___

### **42\. `v-if` 和 `v-show` 有什么区别？使用场景？**

🔍 **解析：**

|特性|v-if|v-show|
|---|---|---|
|控制方式|DOM 创建/销毁|CSS 控制 display|
|性能|切换频繁时性能差|切换频繁时性能优|
|初始渲染|不渲染隐藏部分|渲染后隐藏|

📘 **示例：**

```vue
<p v-if="isLogin">欢迎回来</p>
<p v-show="isLogin">欢迎回来</p>
```

___

### **43\. 如何使用 `v-for` 渲染列表？并说明 key 的作用。**

🔍 **解析：**

-   `v-for` 用于循环渲染数组/对象
    
-   `key` 用于提升虚拟 DOM 更新效率，应避免使用索引
    

📘 **示例：**

```vue
<ul>
  <li v-for="item in items" :key="item.id">{{ item.name }}</li>
</ul>
```

___

### **44\. 如何监听用户输入？**

🔍 **解析：**

-   使用 `v-model` 实现双向绑定
    
-   可搭配 `@input`, `@change` 等事件精细控制
    

📘 **示例：**

```vue
<input v-model="msg" @input="handleInput" />
```

___

### **45\. `v-bind` 的用法有哪些？可以绑定什么？**

🔍 **解析：**

-   用于绑定 HTML 属性、组件 props、样式、class 等
    
-   可单个或对象绑定
    

📘 **示例：**

```vue
<!-- 单个 -->
<img :src="imgUrl" />

<!-- 对象绑定 style -->
<div :style="{ color: textColor, fontSize: size + 'px' }"></div>

<!-- 绑定 class -->
<div :class="{ active: isActive }"></div>
```

___

### **46\. Vue 的事件修饰符有哪些？**

🔍 **解析：**

|修饰符|含义|
|---|---|
|`.stop`|阻止冒泡|
|`.prevent`|阻止默认行为|
|`.once`|事件只触发一次|
|`.capture`|使用捕获模式|
|`.self`|仅在自身上触发|
|`.native`|子组件绑定原生事件（Vue2）|

📘 **示例：**

```vue
<button @click.stop.prevent="handleClick">点击</button>
```

___

### **47\. 如何使用修饰符限制 `v-model` 的行为？**

🔍 **解析：**

-   `.lazy`: 在 `change` 而非 `input` 时更新
    
-   `.number`: 自动将输入转为 number
    
-   `.trim`: 自动去除首尾空格
    

📘 **示例：**

```vue
<input v-model.lazy="msg" />
<input v-model.number="age" />
<input v-model.trim="username" />
```

___

### **48\. 如何定义自定义指令？**

🔍 **解析：**

📘 **Vue2：**

```js
Vue.directive('focus', {
  inserted(el) {
    el.focus();
  }
});
```

📘 **Vue3：**

```js
const app = createApp(App);
app.directive('focus', {
  mounted(el) {
    el.focus();
  }
});
```

📘 **使用：**

```vue
<input v-focus />
```

___

### **49\. 如何使用模板引用（ref）访问 DOM 或组件？**

🔍 **解析：**

-   Vue2：使用 `$refs`
    
-   Vue3：`ref()` + `onMounted`
    

📘 **Vue2：**

```vue
<input ref="input" />
this.$refs.input.focus();
```

📘 **Vue3：**

```vue
<script setup>
import { ref, onMounted } from 'vue';
const inputRef = ref(null);
onMounted(() => inputRef.value.focus());
</script>

<template>
  <input ref="inputRef" />
</template>
```

___

### **50\. 如何使用 `v-html` 渲染 HTML？有哪些风险？**

🔍 **解析：**

-   作用：将字符串渲染为 HTML
    
-   风险：可能造成 XSS 攻击，须谨慎使用
    

📘 **示例：**

```vue
<div v-html="rawHtml"></div>
```

⚠️ **避免直接渲染用户输入的内容**，应过滤后使用。

___

## ✅ 模块六：Vue Router 与路由管理（51–60）

___

### **51\. Vue Router 是什么？**

🔍 **解析：**

Vue Router 是 Vue 官方的路由管理器，实现单页面应用（SPA）页面导航和状态管理，支持 URL 路由映射、嵌套路由、导航守卫等。

___

### **52\. 如何在 Vue2 中安装并使用 Vue Router？**

📘 **示例：**

```js
import Vue from 'vue';
import VueRouter from 'vue-router';
import Home from './views/Home.vue';

Vue.use(VueRouter);

const routes = [
  { path: '/', component: Home }
];

const router = new VueRouter({
  routes
});

new Vue({
  router,
  render: h => h(App)
}).$mount('#app');
```

___

### **53\. Vue3 如何使用 Vue Router 4？**

📘 **示例：**

```js
import { createApp } from 'vue';
import { createRouter, createWebHistory } from 'vue-router';
import App from './App.vue';
import Home from './views/Home.vue';

const routes = [{ path: '/', component: Home }];

const router = createRouter({
  history: createWebHistory(),
  routes
});

const app = createApp(App);
app.use(router);
app.mount('#app');
```

___

### **54\. 什么是动态路由？如何定义？**

🔍 **解析：**

动态路由是带参数的路由，路径中包含变量（如 `:id`），用于匹配不同参数。

📘 **示例：**

```js
const routes = [
  { path: '/user/:id', component: User }
];
```

访问 `/user/123`，`id` 为 `123`。

___

### **55\. 如何获取路由参数？**

📘 **Vue2：**

```js
this.$route.params.id
```

📘 **Vue3：**

```js
import { useRoute } from 'vue-router';
const route = useRoute();
console.log(route.params.id);
```

___

### **56\. 路由导航守卫是什么？有哪些类型？**

🔍 **解析：**

用于控制路由访问权限，常用于鉴权。

类型：

-   全局守卫：`beforeEach`、`afterEach`
    
-   路由独享守卫：`beforeEnter`
    
-   组件内守卫：`beforeRouteEnter`、`beforeRouteLeave`、`beforeRouteUpdate`
    

___

### **57\. 如何实现路由懒加载？**

🔍 **解析：**

使用动态导入，减少首屏加载体积。

📘 **示例：**

```js
const Home = () => import('./views/Home.vue');

const routes = [
  { path: '/', component: Home }
];
```

___

### **58\. 路由如何实现嵌套？**

🔍 **解析：**

通过子路由实现嵌套，父组件内放置 `<router-view>`。

📘 **示例：**

```js
const routes = [
  {
    path: '/parent',
    component: Parent,
    children: [
      { path: 'child', component: Child }
    ]
  }
];
```

___

### **59\. Vue Router 如何编程式导航？**

📘 **示例：**

```js
// Vue2
this.$router.push('/home');

// Vue3
import { useRouter } from 'vue-router';
const router = useRouter();
router.push('/home');
```

___

### **60\. 如何实现路由重定向？**

📘 **示例：**

```js
const routes = [
  { path: '/home', component: Home },
  { path: '/', redirect: '/home' }
];
```

___

## ✅ 模块七：状态管理 Vuex / Pinia（61–70）

___

### **61\. 什么是 Vuex？它解决了什么问题？**

🔍 **解析：**

Vuex 是 Vue 官方的状态管理库，解决多组件间共享状态复杂的问题，集中管理应用的状态，便于维护和调试。

___

### **62\. Vuex 的核心概念有哪些？**

-   **State**：存储状态
    
-   **Getters**：计算衍生状态
    
-   **Mutations**：同步修改状态
    
-   **Actions**：异步操作，提交 mutations
    
-   **Modules**：分模块管理状态
    

___

### **63\. Vue2 中如何安装使用 Vuex？**

📘 **示例：**

```js
import Vue from 'vue';
import Vuex from 'vuex';

Vue.use(Vuex);

const store = new Vuex.Store({
  state: { count: 0 },
  mutations: {
    increment(state) {
      state.count++;
    }
  }
});

new Vue({
  store,
  render: h => h(App)
}).$mount('#app');
```

___

### **64\. Vue3 中如何使用 Vuex？**

📘 **示例：**

```js
import { createApp } from 'vue';
import { createStore } from 'vuex';
import App from './App.vue';

const store = createStore({
  state() {
    return { count: 0 };
  },
  mutations: {
    increment(state) {
      state.count++;
    }
  }
});

const app = createApp(App);
app.use(store);
app.mount('#app');
```

___

### **65\. 如何使用 Vuex 的 state 和 mutations？**

📘 **示例：**

```js
// 访问 state
computed: {
  count() {
    return this.$store.state.count;
  }
},

// 调用 mutation
methods: {
  increment() {
    this.$store.commit('increment');
  }
}
```

___

### **66\. Vuex 中 actions 的作用是什么？**

🔍 **解析：**

用于封装异步逻辑，通过 `commit` 调用 mutations。

📘 **示例：**

```js
actions: {
  asyncIncrement({ commit }) {
    setTimeout(() => {
      commit('increment');
    }, 1000);
  }
}
```

___

### **67\. 什么是 Vuex 的 getters？**

🔍 **解析：**

类似计算属性，用于从 state 派生数据。

📘 **示例：**

```js
getters: {
  doubleCount(state) {
    return state.count * 2;
  }
}
```

组件内：

```js
computed: {
  doubleCount() {
    return this.$store.getters.doubleCount;
  }
}
```

___

### **68\. Vue3 推荐使用什么状态管理库替代 Vuex？**

🔍 **解析：**

Pinia，被官方推荐为 Vue3 生态的状态管理库，API 更简洁，支持 TS。

___

### **69\. 如何在 Vue3 中安装和使用 Pinia？**

📘 **示例：**

```js
import { createApp } from 'vue';
import { createPinia, defineStore } from 'pinia';
import App from './App.vue';

const pinia = createPinia();

const useCounterStore = defineStore('counter', {
  state: () => ({ count: 0 }),
  actions: {
    increment() {
      this.count++;
    }
  }
});

const app = createApp(App);
app.use(pinia);
app.mount('#app');
```

组件内使用：

```js
import { useCounterStore } from './stores/counter';

const counter = useCounterStore();
counter.increment();
```

___

### **70\. Pinia 和 Vuex 的主要区别是什么？**

|特性|Vuex|Pinia|
|---|---|---|
|API|复杂，需分为 state/mutations/actions/getters|简洁，store 统一管理状态和方法|
|类型支持|较弱|优秀，支持 TS|
|设计理念|Flux 风格|更灵活，类似 Composition API|
|模块管理|通过 modules|通过多个 store|

___

## ✅ 模块八：性能优化与工程化（71–80）

___

### **71\. 什么是前端性能优化？为什么重要？**

🔍 **解析：**

前端性能优化是提升页面加载速度、响应速度和用户体验的技术手段。提升性能能减少用户等待时间，降低跳出率。

___

### **72\. Vue 应用中常见的性能瓶颈有哪些？**

-   大量不必要的组件重新渲染
    
-   频繁的 DOM 操作
    
-   资源（JS/CSS/图片）体积过大
    
-   不合理的事件监听
    

___

### **73\. 如何避免 Vue 组件的重复渲染？**

🔍 **解析：**

-   使用 `v-once` 静态内容只渲染一次
    
-   合理使用 `key` 确保列表高效渲染
    
-   使用计算属性代替复杂表达式
    
-   使用 `shouldComponentUpdate`（Vue 没有此 API，但可用 `watch` 和 `computed` 优化）
    

___

### **74\. Vue 中如何使用 `keep-alive`？**

🔍 **解析：**

`<keep-alive>` 缓存组件状态，避免组件重复渲染，常用于路由组件。

📘 **示例：**

```vue
<keep-alive>
  <router-view />
</keep-alive>
```

___

### **75\. 什么是懒加载？Vue 如何实现？**

🔍 **解析：**

懒加载指按需加载资源，减少初始包体积。

📘 **示例（路由懒加载）：**

```js
const Home = () => import('./views/Home.vue');
```

___

### **76\. Vue 如何减少事件监听器的性能消耗？**

🔍 **解析：**

-   使用事件修饰符 `.once`，减少事件绑定次数
    
-   委托事件，避免给多个元素绑定事件
    
-   使用节流（throttle）或防抖（debounce）优化频繁触发事件
    

___

### **77\. 如何用代码分割优化 Vue 应用？**

🔍 **解析：**

利用动态 import 使代码拆分成多个包，按需加载。

___

### **78\. Vue 组件内如何避免过度 watch？**

🔍 **解析：**

只监听必要的数据，避免监听整个对象或数组，减少无效响应。

___

### **79\. 前端资源压缩和缓存策略有哪些？**

-   JS/CSS 压缩混淆
    
-   图片压缩
    
-   合理设置 Cache-Control
    
-   使用 Service Worker 缓存静态资源
    

___

### **80\. 如何使用 Vue CLI 优化生产环境构建？**

🔍 **解析：**

-   配置 `vue.config.js` 开启 gzip
    
-   配置按需加载
    
-   配置打包分析工具
    

___

## ✅ 模块九：综合应用与实战（81–90）

___

### **81\. 如何在 Vue 中实现表单验证？**

🔍 **解析：**

可使用第三方库如 VeeValidate、 vuelidate，也可手写校验逻辑结合 `watch` 或 `computed`。

📘 **示例（简单示范）：**

```vue
<template>
  <input v-model="email" @blur="validateEmail" />
  <p v-if="error">{{ error }}</p>
</template>

<script>
export default {
  data() {
    return {
      email: '',
      error: ''
    }
  },
  methods: {
    validateEmail() {
      const re = /\S+@\S+\.\S+/;
      this.error = re.test(this.email) ? '' : '邮箱格式错误';
    }
  }
}
</script>
```

___

### **82\. Vue 中如何实现父子组件双向绑定？**

🔍 **解析：**

使用 `.sync` 修饰符或自定义 `v-model` 实现。

📘 **示例（Vue2 使用 `.sync`）：**

```vue
<!-- 父组件 -->
<child-component :value="msg" @update:value="val => msg = val" />
```

```vue
<!-- 子组件 -->
<template>
  <input :value="value" @input="$emit('update:value', $event.target.value)" />
</template>
<script>
export default {
  props: ['value']
}
</script>
```

___

### **83\. 如何解决 Vue 组件通信层级深的问题？**

🔍 **解析：**

-   使用 Vuex 或 Pinia 进行全局状态管理
    
-   使用 provide/inject 传递数据
    
-   事件总线（Vue2），但不推荐
    

___

### **84\. Vue3 Composition API 中如何组织大型项目状态？**

🔍 **解析：**

利用 `setup()` 函数搭配 `reactive` 或 `ref`，并结合 Pinia 组织状态。

___

### **85\. 如何在 Vue 中实现国际化（i18n）？**

🔍 **解析：**

使用 vue-i18n 插件，配置语言包和切换方法。

📘 **示例：**

```js
import { createI18n } from 'vue-i18n';

const messages = {
  en: { welcome: 'Welcome' },
  zh: { welcome: '欢迎' }
};

const i18n = createI18n({
  locale: 'en',
  messages
});
```

___

### **86\. Vue 如何处理表单控件的默认值？**

🔍 **解析：**

用 `v-model` 绑定初始数据，且在 `data` 或 `setup` 中设置默认值。

___

### **87\. Vue 组件中的 `$nextTick` 有什么用？**

🔍 **解析：**

在数据更新且 DOM 更新完成后执行回调，常用于操作更新后的 DOM。

📘 **示例：**

```js
this.msg = '更新';
this.$nextTick(() => {
  console.log('DOM 已更新');
});
```

___

### **88\. Vue3 如何使用 Suspense 处理异步组件？**

🔍 **解析：**

使用 `<Suspense>` 包裹异步组件，支持加载状态和错误边界。

📘 **示例：**

```vue
<Suspense>
  <template #default>
    <AsyncComponent />
  </template>
  <template #fallback>
    <div>加载中...</div>
  </template>
</Suspense>
```

___

### **89\. Vue 如何实现自定义事件？**

🔍 **解析：**

子组件通过 `$emit` 触发事件，父组件监听。

📘 **示例：**

```vue
<!-- 子组件 -->
<button @click="$emit('custom-click')">点我</button>

<!-- 父组件 -->
<child-component @custom-click="handleClick" />
```

___

### **90\. Vue 组件生命周期有哪些？**

🔍 **解析：**

|生命周期钩子|作用|
|---|---|
|beforeCreate|实例初始化，数据观测之前|
|created|实例创建，数据观测后|
|beforeMount|挂载开始前|
|mounted|挂载完成|
|beforeUpdate|数据更新前|
|updated|数据更新后|
|beforeUnmount|卸载前（Vue3）|
|unmounted|卸载后（Vue3）|

___

## ✅ 模块十：Vue3 新特性（91–100）

___

### **91\. Vue3 中的 Composition API 是什么？**

🔍 **解析：**

Composition API 是 Vue3 新增的 API，提供更灵活的逻辑复用和代码组织方式，通过 `setup()` 函数实现组件逻辑组织。

___

### **92\. Vue3 中 `ref` 和 `reactive` 的区别？**

🔍 **解析：**

-   `ref` 用于基本类型，返回带 `.value` 的响应式引用。
    
-   `reactive` 用于对象，返回响应式代理。
    

📘 **示例：**

```js
import { ref, reactive } from 'vue';

const count = ref(0);
const state = reactive({ count: 0 });
```

___

### **93\. 如何在 Vue3 中使用 `watch` 监听响应式数据？**

📘 **示例：**

```js
import { ref, watch } from 'vue';

const count = ref(0);

watch(count, (newVal, oldVal) => {
  console.log(`count 从 ${oldVal} 变为 ${newVal}`);
});
```

___

### **94\. 什么是 Vue3 的 Teleport？**

🔍 **解析：**

Teleport 用于将组件内容传送到 DOM 的另一个位置，常用于模态框、弹窗。

📘 **示例：**

```vue
<Teleport to="body">
  <div class="modal">弹窗内容</div>
</Teleport>
```

___

### **95\. Vue3 如何实现自定义指令？**

📘 **示例：**

```js
const app = createApp(App);

app.directive('focus', {
  mounted(el) {
    el.focus();
  }
});
```

___

### **96\. Vue3 中的 Suspense 作用？**

🔍 **解析：**

Suspense 用于处理异步组件加载状态，支持 fallback 和错误边界。

___

### **97\. Vue3 中 `emits` 选项的作用？**

🔍 **解析：**

声明组件可触发的事件，提高类型推断和代码可维护性。

📘 **示例：**

```js
export default {
  emits: ['update']
}
```

___

### **98\. Vue3 中 `setup` 函数的返回值有什么作用？**

🔍 **解析：**

`setup` 返回的对象中属性可在模板中直接使用。

___

### **99\. Vue3 中如何处理多个响应式数据依赖？**

🔍 **解析：**

通过 `computed` 组合多个响应式数据。

📘 **示例：**

```js
import { reactive, computed } from 'vue';

const state = reactive({ a: 1, b: 2 });

const sum = computed(() => state.a + state.b);
```

___

### **100\. Vue3 如何使用 Provide / Inject 传递状态？**

📘 **示例：**

```js
// 祖先组件
import { provide } from 'vue';

setup() {
  provide('key', 'value');
}

// 子组件
import { inject } from 'vue';

setup() {
  const val = inject('key');
}
```

___

全部 100 道 Vue（含 Vue2/3）面试题及详解完成！

---

