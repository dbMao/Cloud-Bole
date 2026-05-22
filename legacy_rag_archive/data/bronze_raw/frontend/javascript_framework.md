## JavaScript部分  JavaScript 部分

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#javascript%E9%83%A8%E5%88%86)

### 1.引起内存泄漏的操作有哪些

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#1%E5%BC%95%E8%B5%B7%E5%86%85%E5%AD%98%E6%B3%84%E6%BC%8F%E7%9A%84%E6%93%8D%E4%BD%9C%E6%9C%89%E5%93%AA%E4%BA%9B)

1.全局变量引起

2.闭包引起

3.dom清空，事件未清除

4.子元素存在引用

5.被遗忘的计时器

参考：

[【译】JavaScript 内存泄漏问题](http://octman.com/blog/2016-06-28-four-types-of-leaks-in-your-javascript-code-and-how-to-get-rid-of-them/)

[JavaScript 常见的内存泄漏原因](https://juejin.im/entry/58158abaa0bb9f005873a843)

### 2.如何实现ajax请求

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#2%E5%A6%82%E4%BD%95%E5%AE%9E%E7%8E%B0ajax%E8%AF%B7%E6%B1%82)

1.通过实例化一个XMLHttpRequest对象得到一个实例，调用实例的open方法为这次 ajax请求设定相应的http方法、相应的地址和以及是否异步，当然大多数情况下我们都是选异步， 以异步为例，之后调用send方法ajax请求，这个方法可以设定需要发送的报文主体，然后通过 监听readystatechange事件，通过这个实例的readyState属性来判断这个ajax请求的状态，其中分为0,1,2,3,4这四种 状态，当状态为4的时候也就是接收数据完成的时候，这时候可以通过实例的status属性判断这个请求是否成功

```js
var xhr = new XMLHttpRequest();
xhr.open('get', 'aabb.php', true);
xhr.send(null);
xhr.onreadystatechange = function() {
  if(xhr.readyState==4) {
    if(xhr.status==200) {
      console.log(xhr.responseText);
    }
  }
}
```

### 3.简要介绍ES6

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#3%E7%AE%80%E8%A6%81%E4%BB%8B%E7%BB%8Des6)

ES6在变量的声明和定义方面增加了let、const声明变量，有局部变量的概念，赋值中有比较吸引人的结构赋值，同时ES6对字符串、 数组、正则、对象、函数等拓展了一些方法，如字符串方面的模板字符串、函数方面的默认参数、对象方面属性的简洁表达方式，ES6也 引入了新的数据类型symbol，新的数据结构set和map,symbol可以通过typeof检测出来，为解决异步回调问题，引入了promise和 generator，还有最为吸引人了实现Class和模块，通过Class可以更好的面向对象编程，使用模块加载方便模块化编程，当然考虑到 浏览器兼容性，我们在实际开发中需要使用babel进行编译。

### 4.对js原型的理解

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#4%E5%AF%B9js%E5%8E%9F%E5%9E%8B%E7%9A%84%E7%90%86%E8%A7%A3)

我们知道在es6之前，js没有类和继承的概念，js是通过原型来实现继承的。在js中一个构造函数默认自带有一个prototype属性， 这个的属性值是一个对象，同时这个prototype对象自带有一个constructor属性，这个属性指向这个构造函数，同时每一个实例 都有一个\_\_proto\_\_属性指向这个prototype对象，我们可以将这个叫做隐式原型，我们在使用一个实例的方法的时候，会先检查 这个实例中是否有这个方法，没有则会继续向上查找这个prototype对象是否有这个方法，刚刚我们说到prototype是一个对象， 那么也即是说这个是一个对象的实例，那么这个对象同样也会有一个\_\_proto\_\_属性指向对象的prototype对象。

### 5.对js模块化的理解

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#5%E5%AF%B9js%E6%A8%A1%E5%9D%97%E5%8C%96%E7%9A%84%E7%90%86%E8%A7%A3)

在ES6出现之前，js没有标准的模块化概念，这也就造成了js多人写作开发容易造成全局污染的情况，以前我们可能会采用立即执行 函数、对象等方式来尽量减少变量这种情况，后面社区为了解决这个问题陆续提出了AMD规范和CMD规范，这里不同于Node.js的 CommonJS的原因在于服务端所有的模块都是存在于硬盘中的，加载和读取几乎是不需要时间的，而浏览器端因为加载速度取决于网速， 因此需要采用异步加载，AMD规范中使用define来定义一个模块，使用require方法来加载一个模块，现在ES6也推出了标准的模块 加载方案，通过export和import来导出和导入模块。

### 6.如何实现一个JS的AMD模块加载器

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#6%E5%A6%82%E4%BD%95%E5%AE%9E%E7%8E%B0%E4%B8%80%E4%B8%AAjs%E7%9A%84amd%E6%A8%A1%E5%9D%97%E5%8A%A0%E8%BD%BD%E5%99%A8)

AMD是解决JS模块化的规范，实现这样的一个模块加载器的关键在于解决每个模块依赖的解析。首先我们需要有一个模块的入口，也就是主模块，比如我们使用 一个use方法作为入口，之后以数组的形式列出了主模块的依赖，这时候我们要想到的是如何解析这一个一个的依赖，也就是如何解析出一个个js文件的绝对地址， 我们可以制定一个规则，如默认为主模块的路径为基准，也可以像requirejs一样使用一个config方法来指定一个baseurl和为每一个模块指定一个path，最后就是 模块的问题，我们需要暴露一个define方法来定义模块，也就是模块名，依赖以及每个模块的各自代码。其中每个模块的代码都应该在依赖加载完之后执行，这就是一个 回调函数，模块的依赖、回调函数、状态、名字、模块导出等可以看做是一个模块的属性，因此我们可以使用一个对象来保存所有的模块，然后每个模块的各个属性存放在一个对象中。 最后我们来考虑一下模块加载的问题，上面我们说到use方法，use方法的逻辑就是遍历依赖，然后对每个模块进行加载，也就是解析地址然后使用插入script，我们假设 使用loadModule方法来加载依赖，那么这个函数的逻辑就应该是检查我们的模块是否已经加载过来判断是否需要加载，如果这个模块还有依赖则调用use方法继续解析，模块依赖中我们 还没有提到的问题就是每个模块的依赖是需要被传进模块里来使用的，解决方法就是每个模块的callback方法执行后的返回的export记录下来然后使用apply之类的方法将这些参数传递进去。 大致就是这样子的。

参考：

[动手实现一个AMD模块加载器(一)](https://github.com/huruji/blog/issues/13)

[动手实现一个AMD模块加载器(二)](https://github.com/huruji/blog/issues/16)

[动手实现一个AMD模块加载器(三)](https://github.com/huruji/blog/issues/17)

### 7.简要介绍事件代理，以及什么时候使用，事件代理发生在事件处理流程的哪个阶段，有什么好处？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#7%E7%AE%80%E8%A6%81%E4%BB%8B%E7%BB%8D%E4%BA%8B%E4%BB%B6%E4%BB%A3%E7%90%86%E4%BB%A5%E5%8F%8A%E4%BB%80%E4%B9%88%E6%97%B6%E5%80%99%E4%BD%BF%E7%94%A8%E4%BA%8B%E4%BB%B6%E4%BB%A3%E7%90%86%E5%8F%91%E7%94%9F%E5%9C%A8%E4%BA%8B%E4%BB%B6%E5%A4%84%E7%90%86%E6%B5%81%E7%A8%8B%E7%9A%84%E5%93%AA%E4%B8%AA%E9%98%B6%E6%AE%B5%E6%9C%89%E4%BB%80%E4%B9%88%E5%A5%BD%E5%A4%84)

事件代理就是说我们将事件添加到本来要添加事件的父节点，将事件委托给父节点来触发处理函数，这通常会在 这通常会使用在大量的同级元素需要添加同一类事件的时候，比如一个动态的非常多的列表，需要为每个列表项都添加 点击事件，这时可以使用事件代理，通过判断e.target.nodeName来判断发生的具体元素，从而判断是否是在 列表项中触发，这样的好处是可以减少事件绑定，同时动态的DOM结构仍然可以监听。事件代理发生在冒泡阶段。

参考：

[事件代理](http://www.bubuko.com/infodetail-2290096.html)

[浅析JavaScript的事件代理和委托](https://yq.aliyun.com/articles/185645)

### 8.使用new操作符实例化一个对象的具体步骤

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#8%E4%BD%BF%E7%94%A8new%E6%93%8D%E4%BD%9C%E7%AC%A6%E5%AE%9E%E4%BE%8B%E5%8C%96%E4%B8%80%E4%B8%AA%E5%AF%B9%E8%B1%A1%E7%9A%84%E5%85%B7%E4%BD%93%E6%AD%A5%E9%AA%A4)

1.构造一个新的对象

2.将构造函数的作用域赋给新对象（也就是说this指向了新的对象）

3.执行构造函数中的代码

4.返回新对象

### 9.js如何判断网页中图片加载成功或者失败

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#9js%E5%A6%82%E4%BD%95%E5%88%A4%E6%96%AD%E7%BD%91%E9%A1%B5%E4%B8%AD%E5%9B%BE%E7%89%87%E5%8A%A0%E8%BD%BD%E6%88%90%E5%8A%9F%E6%88%96%E8%80%85%E5%A4%B1%E8%B4%A5)

使用onload事件运行加载成功，使用onerror事件判断失败

### 10.递归和迭代的区别是什么，各有什么优缺点？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#10%E9%80%92%E5%BD%92%E5%92%8C%E8%BF%AD%E4%BB%A3%E7%9A%84%E5%8C%BA%E5%88%AB%E6%98%AF%E4%BB%80%E4%B9%88%E5%90%84%E6%9C%89%E4%BB%80%E4%B9%88%E4%BC%98%E7%BC%BA%E7%82%B9)

程序调用自身称为递归，利用变量的原值推出新值称为迭代，递归的优点 大问题转化为小问题，可以减少代码量，同时应为代码精简，可读性好， 缺点就是，递归调用浪费了空间，而且递归太深容易造成堆栈的溢出。迭代的好处 就是代码运行效率好，因为时间只因循环次数增加而增加，而且没有额外的空间开销， 缺点就是代码不如递归简洁

参考：

[深究递归和迭代的区别、联系、优缺点及实例对比](http://blog.csdn.net/laoyang360/article/details/7855860)

[「递归」和「迭代」有哪些区别？](https://www.zhihu.com/question/20278387)

### 11.策略模式是什么，说一下你的理解？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#11%E7%AD%96%E7%95%A5%E6%A8%A1%E5%BC%8F%E6%98%AF%E4%BB%80%E4%B9%88%E8%AF%B4%E4%B8%80%E4%B8%8B%E4%BD%A0%E7%9A%84%E7%90%86%E8%A7%A3)

策略模式就是说我们将一系列的算法封装起来，使其相互之间可以替换，封装的算法具有一定的独立性，不会随客户端的变化而变化，比较常见的使用常见就是类似于 表单验证这种多场景的情况，我们使用策略模式就可以避免使用一堆的if...else。

### 12.什么是事件循环（EVENT LOOP）？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#12%E4%BB%80%E4%B9%88%E6%98%AF%E4%BA%8B%E4%BB%B6%E5%BE%AA%E7%8E%AFevent-loop)

我们常常说js是单线程的，是指js执行引擎是单线程的，除了这个单线程，还有一个 任务队列，在执行js代码的过程中，执行引擎遇到注册的延时方法，如定时器，DOM事件， 会将这些方法交给相应的浏览器模块处理，当这些延时方法有触发条件去触发的时候， 这些延时方法会被添加至任务队列，而这些任务队列中的方法只有js的主线程空闲了才会执行， 这也就是说我们常常用的定时器定的时间参数只是一个触发条件，具体多少时间后执行其实还需要看 js主线程空闲与否

参考：

[【转向Javascript系列】从setTimeout说事件循环模型](http://www.alloyteam.com/2015/10/turning-to-javascript-series-from-settimeout-said-the-event-loop-model/)

[深入浅出Javascript事件循环机制(上)](https://zhuanlan.zhihu.com/p/26229293)

[深入浅出JavaScript事件循环机制(下)](https://zhuanlan.zhihu.com/p/26238030)

[并发模型与事件循环](https://developer.mozilla.org/zh-CN/docs/Web/JavaScript/EventLoop)

### 13.原生JS操作DOM的方法有哪些？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#13%E5%8E%9F%E7%94%9Fjs%E6%93%8D%E4%BD%9Cdom%E7%9A%84%E6%96%B9%E6%B3%95%E6%9C%89%E5%93%AA%E4%BA%9B)

获取节点的方法getElementById、getElementsByClassName、getElementsByTagName、 getElementsByName、querySelector、querySelectorAll,对元素属性进行操作的 getAttribute、 setAttribute、removeAttribute方法，对节点进行增删改的appendChild、insertBefore、replaceChild、removeChild、 createElement等

### 14.typeof操作符返回值有哪些，对undefined、null、NaN使用这个操作符分别返回什么

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#14typeof%E6%93%8D%E4%BD%9C%E7%AC%A6%E8%BF%94%E5%9B%9E%E5%80%BC%E6%9C%89%E5%93%AA%E4%BA%9B%E5%AF%B9undefinednullnan%E4%BD%BF%E7%94%A8%E8%BF%99%E4%B8%AA%E6%93%8D%E4%BD%9C%E7%AC%A6%E5%88%86%E5%88%AB%E8%BF%94%E5%9B%9E%E4%BB%80%E4%B9%88)

typeof的返回值有undefined、boolean、string、number、object、function、symbol。对undefined 使用返回undefined、null使用返回object，NaN使用返回number

### 15.实现一个类型判断函数，需要鉴别出基本类型、function、null、NaN、数组、对象？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#15%E5%AE%9E%E7%8E%B0%E4%B8%80%E4%B8%AA%E7%B1%BB%E5%9E%8B%E5%88%A4%E6%96%AD%E5%87%BD%E6%95%B0%E9%9C%80%E8%A6%81%E9%89%B4%E5%88%AB%E5%87%BA%E5%9F%BA%E6%9C%AC%E7%B1%BB%E5%9E%8Bfunctionnullnan%E6%95%B0%E7%BB%84%E5%AF%B9%E8%B1%A1)

只需要鉴别这些类型那么使用typeof即可，要鉴别null先判断双等判断是否为null，之后使用typeof判断，如果是obejct的话，再用Array.isArray判断 是否为数组，如果是数字再使用isNaN判断是否为NaN,（需要注意的是NaN并不是JavaScript数据类型，而是一种特殊值）如下：

```js
function type(ele) {
  if(ele===null) {
    return null;
  } else if(typeof ele === 'object') {
    if(Array.isArray(ele)) {
      return 'array';
    } else {
      return typeof ele;
    }
  } else if(typeof ele === 'number') {
    if(isNaN(ele)) {
      return NaN;
    } else {
      return typeof ele;
    }
  } else{
    return typeof ele;
  }
}
```

### 16.javascript做类型判断的方法有哪些？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#16javascript%E5%81%9A%E7%B1%BB%E5%9E%8B%E5%88%A4%E6%96%AD%E7%9A%84%E6%96%B9%E6%B3%95%E6%9C%89%E5%93%AA%E4%BA%9B)

typeof、instanceof 、 Object.prototype.toString()(待续)

### 17.JavaScript严格模式下有哪些不同？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#17javascript%E4%B8%A5%E6%A0%BC%E6%A8%A1%E5%BC%8F%E4%B8%8B%E6%9C%89%E5%93%AA%E4%BA%9B%E4%B8%8D%E5%90%8C)

-   不允许不使用var关键字去创建全局变量，抛出ReferenceError
-   不允许对变量使用delete操作符，抛ReferenceError
-   不可对对象的只读属性赋值，不可对对象的不可配置属性使用delete操作符，不可为不可拓展的对象添加属性，均抛TypeError
-   对象属性名必须唯一
-   函数中不可有重名参数
-   在函数内部对修改参数不会反映到arguments中
-   淘汰arguments.callee和arguments.caller
-   不可在if内部声明函数
-   抛弃with语句

参考：

1.[javascript高级程序设计](https://book.douban.com/subject/10546125/)

### 18.setTimeout和setInterval的区别，包含内存方面的分析？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#18settimeout%E5%92%8Csetinterval%E7%9A%84%E5%8C%BA%E5%88%AB%E5%8C%85%E5%90%AB%E5%86%85%E5%AD%98%E6%96%B9%E9%9D%A2%E7%9A%84%E5%88%86%E6%9E%90)

setTimeout表示间隔一段时间之后执行一次调用，而setInterval则是每间隔一段时间循环调用，直至clearInterval结束。 内存方面，setTimeout只需要进入一次队列，不会造成内存溢出，setInterval因为不计算代码执行时间，有可能同时执行多次代码， 导致内存溢出。

参考：

[JS 中settimeout和setinterval函数的区别](https://my.oschina.net/u/3636678/blog/1499852)

[setTimeout() 和 setInterval() 本质区别在哪里？](https://segmentfault.com/q/1010000005989491)

### 19.同源策略是什么？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#19%E5%90%8C%E6%BA%90%E7%AD%96%E7%95%A5%E6%98%AF%E4%BB%80%E4%B9%88)

同源策略是指只有具有相同源的页面才能够共享数据，比如cookie，同源是指页面具有相同的协议、域名、端口号，有一项不同就不是同源。 有同源策略能够保证web网页的安全性。

参考：

[前端必备HTTP技能之同源策略详解](http://www.jianshu.com/p/beb059c43a8b)

[浏览器同源政策及其规避方法](http://www.ruanyifeng.com/blog/2016/04/same-origin-policy.html)

[浏览器的同源策略](https://developer.mozilla.org/zh-CN/docs/Web/Security/Same-origin_policy)

### 20.ES6之前JavaScript如何实现继承？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#20es6%E4%B9%8B%E5%89%8Djavascript%E5%A6%82%E4%BD%95%E5%AE%9E%E7%8E%B0%E7%BB%A7%E6%89%BF)

ES6之前的继承是通过原型来实现的，也就是每一个构造函数都会有一个prototype属性，然后如果我们调用一个实例的方法或者属性，首先会在自身寻找，然后在 构造函数的prototype上寻找，而prototype本质上就是一个实例，因此如果prototype上还没有则会往prototype上的构造函数的prototype寻找，因此实现继承 可以让构造函数的prototype是父级的一个实例就是以实现继承。

### 21.如何阻止事件冒泡和默认事件？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#21%E5%A6%82%E4%BD%95%E9%98%BB%E6%AD%A2%E4%BA%8B%E4%BB%B6%E5%86%92%E6%B3%A1%E5%92%8C%E9%BB%98%E8%AE%A4%E4%BA%8B%E4%BB%B6)

标准的DOM对象中可以使用事件对象的stopPropagation()方法来阻止事件冒泡，但在IE8以下中IE的事件对象通过设置事件对象的cancelBubble属性为true来阻止冒泡； 默认事件的话通过事件对象的preventDefault()方法来阻止，而IE通过设置事件对象的returnValue属性为false来阻止默认事件。

### 22.addEventListener有哪些参数？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#22addeventlistener%E6%9C%89%E5%93%AA%E4%BA%9B%E5%8F%82%E6%95%B0)

有三个参数，第一个是事件的类型，第二个是事件的回调函数，第三个是一个表示事件是冒泡阶段还是捕获阶段捕获的布尔值，true表示捕获，false表示冒泡

### 23.介绍一下Promise，底层如何实现？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#23%E4%BB%8B%E7%BB%8D%E4%B8%80%E4%B8%8Bpromise%E5%BA%95%E5%B1%82%E5%A6%82%E4%BD%95%E5%AE%9E%E7%8E%B0)

### 24.如何实现懒加载？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#24%E5%A6%82%E4%BD%95%E5%AE%9E%E7%8E%B0%E6%87%92%E5%8A%A0%E8%BD%BD)

懒加载就是根据用户的浏览需要记载内容，也就是在用户即将浏览完当前的内容时进行继续加载内容，这种技术常常用来加载图片的时候使用。我们判断用户是否即将浏览到底部之后进行在家内容 这时候可能会需要加载大量的内容，可以使用fragment来优化一下，因为大部分是使用滑动和滚轮来触发的，因此很有可能会不断触发，可以使用函数节流做一个优化，防止用户不断触发。

### 25.函数节流是什么？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#25%E5%87%BD%E6%95%B0%E8%8A%82%E6%B5%81%E6%98%AF%E4%BB%80%E4%B9%88)

函数节流就是让一个函数无法在很短的时间间隔内连续调用，而是间隔一段时间执行，这在我们为元素绑定一些事件的时候经常会用到，比如我们 为window绑定了一个resize事件，如果用户一直改变窗口大小，就会一直触发这个事件处理函数，这对性能有很大影响。

[什么是函数节流？](http://www.alloyteam.com/2012/11/javascript-throttle/)

### 26.浏览器内核有哪些？分别对应哪些浏览器？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#26%E6%B5%8F%E8%A7%88%E5%99%A8%E5%86%85%E6%A0%B8%E6%9C%89%E5%93%AA%E4%BA%9B%E5%88%86%E5%88%AB%E5%AF%B9%E5%BA%94%E5%93%AA%E4%BA%9B%E6%B5%8F%E8%A7%88%E5%99%A8)

常见的浏览器内核有Trident、Gecko、WebKit、Presto，对应的浏览器为Trident对应于IE，Gecko对应于火狐浏览器，Webkit有chrome和safari，Presto 有Opera。

### 27.什么是深拷贝，什么是浅拷贝？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#27%E4%BB%80%E4%B9%88%E6%98%AF%E6%B7%B1%E6%8B%B7%E8%B4%9D%E4%BB%80%E4%B9%88%E6%98%AF%E6%B5%85%E6%8B%B7%E8%B4%9D)

浅拷贝是指仅仅复制对象的引用，而不是复制对象本身；深拷贝则是把复制对象所引用的全部对象都复制一遍。

### 28.原生js字符串方法有哪些？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#28%E5%8E%9F%E7%94%9Fjs%E5%AD%97%E7%AC%A6%E4%B8%B2%E6%96%B9%E6%B3%95%E6%9C%89%E5%93%AA%E4%BA%9B)

简单分为获取类方法，获取类方法有charAt方法用来获取指定位置的字符，获取指定位置字符的unicode编码的charCodeAt方法， 与之相反的fromCharCode方法，通过传入的unicode返回字符串。查找类方法有indexof()、lastIndexOf()、search()、match() 方法。截取类的方法有substring、slice、substr三个方法，其他的还有replace、split、toLowerCase、toUpperCase方法。

### 29.原生js字符串截取方法有哪些？有什么区别？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#29%E5%8E%9F%E7%94%9Fjs%E5%AD%97%E7%AC%A6%E4%B8%B2%E6%88%AA%E5%8F%96%E6%96%B9%E6%B3%95%E6%9C%89%E5%93%AA%E4%BA%9B%E6%9C%89%E4%BB%80%E4%B9%88%E5%8C%BA%E5%88%AB)

js字符串截取方法有substring、slice、substr三个方法，substring和slice都是指定截取的首尾索引值，不同的是传递负值的时候 substring会当做0来处理，而slice传入负值的规则是-1指最后一个字符，substr方法则是第一个参数是开始截取的字符串，第二个是截取的字符数量， 和slice类似，传入负值也是从尾部算起的。

### 30.SVG和Canvas的区别？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#30svg%E5%92%8Ccanvas%E7%9A%84%E5%8C%BA%E5%88%AB)

### 31.介绍一下ES6的暂时性死区和块级作用域

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#31%E4%BB%8B%E7%BB%8D%E4%B8%80%E4%B8%8Bes6%E7%9A%84%E6%9A%82%E6%97%B6%E6%80%A7%E6%AD%BB%E5%8C%BA%E5%92%8C%E5%9D%97%E7%BA%A7%E4%BD%9C%E7%94%A8%E5%9F%9F)

### 32.请介绍一下装饰者模式，并实现

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#32%E8%AF%B7%E4%BB%8B%E7%BB%8D%E4%B8%80%E4%B8%8B%E8%A3%85%E9%A5%B0%E8%80%85%E6%A8%A1%E5%BC%8F%E5%B9%B6%E5%AE%9E%E7%8E%B0)

在不改变元对象的基础上，对这个对象进行包装和拓展（包括添加属性和方法），从而使这个对象可以有更复杂的功能。

### 33.介绍一下职责链模式？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#33%E4%BB%8B%E7%BB%8D%E4%B8%80%E4%B8%8B%E8%81%8C%E8%B4%A3%E9%93%BE%E6%A8%A1%E5%BC%8F)

将一个流程进行分解，让这个流程在多个对象中进行传递，由最后一个对象完成这个流程。通过职责链模式能够将流程进行分解，从而解耦。

### 33.介绍一下桶排序和基数排序、快速排序

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#33%E4%BB%8B%E7%BB%8D%E4%B8%80%E4%B8%8B%E6%A1%B6%E6%8E%92%E5%BA%8F%E5%92%8C%E5%9F%BA%E6%95%B0%E6%8E%92%E5%BA%8F%E5%BF%AB%E9%80%9F%E6%8E%92%E5%BA%8F)

### 34.请说一下实现jsonp的实现思路？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#34%E8%AF%B7%E8%AF%B4%E4%B8%80%E4%B8%8B%E5%AE%9E%E7%8E%B0jsonp%E7%9A%84%E5%AE%9E%E7%8E%B0%E6%80%9D%E8%B7%AF)

jsonp的原理是使用script标签来实现跨域，因为script标签的的src属性是不受同源策略的影响的，因此可以使用其来跨域。一个最简单的jsonp就是创建一个script标签，设置src为相应的url，在url之后添加相应的callback，格式类似于 url?callback=xxx，服务端根据我们的callback来返回相应的数据，类似于res.send(req.query.callback + '('+ data + ')')，这样就实现了一个最简单的jsonp

参考：

[动手实现一个JSONP](https://github.com/huruji/FE-Interview/blob/master/docs)

[jsonp的原理与实现](https://segmentfault.com/a/1190000007665361)

[fetch-jsonp源码](https://github.com/camsong/fetch-jsonp/blob/master/src/fetch-jsonp.js)

### 35.如何实现一个双向数据绑定？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#35%E5%A6%82%E4%BD%95%E5%AE%9E%E7%8E%B0%E4%B8%80%E4%B8%AA%E5%8F%8C%E5%90%91%E6%95%B0%E6%8D%AE%E7%BB%91%E5%AE%9A)

### 36.如何实现一个前端模板引擎？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#36%E5%A6%82%E4%BD%95%E5%AE%9E%E7%8E%B0%E4%B8%80%E4%B8%AA%E5%89%8D%E7%AB%AF%E6%A8%A1%E6%9D%BF%E5%BC%95%E6%93%8E)

### 37.请简要介绍一下PWA？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#37%E8%AF%B7%E7%AE%80%E8%A6%81%E4%BB%8B%E7%BB%8D%E4%B8%80%E4%B8%8Bpwa)

### 38.chrome浏览器的JS引擎是哪个？这个引擎做了哪些优化？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#38chrome%E6%B5%8F%E8%A7%88%E5%99%A8%E7%9A%84js%E5%BC%95%E6%93%8E%E6%98%AF%E5%93%AA%E4%B8%AA%E8%BF%99%E4%B8%AA%E5%BC%95%E6%93%8E%E5%81%9A%E4%BA%86%E5%93%AA%E4%BA%9B%E4%BC%98%E5%8C%96)

chrome的JS引擎是V8，V8是谷歌公司使用C++开发的

参考：

[为什么V8引擎这么快？](http://blog.csdn.net/horkychen/article/details/7761199)

### 39.请介绍一下你所了解的函数式编程？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#39%E8%AF%B7%E4%BB%8B%E7%BB%8D%E4%B8%80%E4%B8%8B%E4%BD%A0%E6%89%80%E4%BA%86%E8%A7%A3%E7%9A%84%E5%87%BD%E6%95%B0%E5%BC%8F%E7%BC%96%E7%A8%8B)

### 40.let和const的异同有哪些？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#40let%E5%92%8Cconst%E7%9A%84%E5%BC%82%E5%90%8C%E6%9C%89%E5%93%AA%E4%BA%9B)

let和const都是对变量的声明，都有块级作用域的概念，不同的是const是对常量的声明，因此声明同时必须赋值，且之后不能更改，而let则可以。

### 41.将静态资源放在其他域名的目的是什么？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#41%E5%B0%86%E9%9D%99%E6%80%81%E8%B5%84%E6%BA%90%E6%94%BE%E5%9C%A8%E5%85%B6%E4%BB%96%E5%9F%9F%E5%90%8D%E7%9A%84%E7%9B%AE%E7%9A%84%E6%98%AF%E4%BB%80%E4%B9%88)

这样做的主要目的是在请求这些静态资源的时候不会发送cookie，节省了流量，需要注意的是cookie是会发送给子域名的（二级域名），所以这些静态资源是不会放在子域名下的， 而是单独放在一个单独的主域名下。同时还有一个原因就是浏览器对于一个域名会有请求数的限制，这种方法可以方便做CDN。

参考：

[为什么淘宝、腾讯等会把静态资源放在另外一个主域名下？](https://www.zhihu.com/question/20627139)

[为什么很多网站的静态资源会使用独立的域名？](https://www.zhihu.com/question/20534662)

### 42.前端如何实现PV和UV的统计？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#42%E5%89%8D%E7%AB%AF%E5%A6%82%E4%BD%95%E5%AE%9E%E7%8E%B0pv%E5%92%8Cuv%E7%9A%84%E7%BB%9F%E8%AE%A1)

### 43.简要介绍一下RSA

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#43%E7%AE%80%E8%A6%81%E4%BB%8B%E7%BB%8D%E4%B8%80%E4%B8%8Brsa)

### 44.如何实现对一个DOM元素的深拷贝，包括元素的绑定事件？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#44%E5%A6%82%E4%BD%95%E5%AE%9E%E7%8E%B0%E5%AF%B9%E4%B8%80%E4%B8%AAdom%E5%85%83%E7%B4%A0%E7%9A%84%E6%B7%B1%E6%8B%B7%E8%B4%9D%E5%8C%85%E6%8B%AC%E5%85%83%E7%B4%A0%E7%9A%84%E7%BB%91%E5%AE%9A%E4%BA%8B%E4%BB%B6)

### 45.canvas性能优化的方法有哪些？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#45canvas%E6%80%A7%E8%83%BD%E4%BC%98%E5%8C%96%E7%9A%84%E6%96%B9%E6%B3%95%E6%9C%89%E5%93%AA%E4%BA%9B)

### 46.介绍一下KMP算法？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#46%E4%BB%8B%E7%BB%8D%E4%B8%80%E4%B8%8Bkmp%E7%AE%97%E6%B3%95)

### 47.简要介绍一下WebPack的底层实现原理？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#47%E7%AE%80%E8%A6%81%E4%BB%8B%E7%BB%8D%E4%B8%80%E4%B8%8Bwebpack%E7%9A%84%E5%BA%95%E5%B1%82%E5%AE%9E%E7%8E%B0%E5%8E%9F%E7%90%86)

### 48.简要介绍一下gulp的底层实现原理？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#48%E7%AE%80%E8%A6%81%E4%BB%8B%E7%BB%8D%E4%B8%80%E4%B8%8Bgulp%E7%9A%84%E5%BA%95%E5%B1%82%E5%AE%9E%E7%8E%B0%E5%8E%9F%E7%90%86)

### 49.ajax的readyState有哪几个状态，含义分别是什么？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#49ajax%E7%9A%84readystate%E6%9C%89%E5%93%AA%E5%87%A0%E4%B8%AA%E7%8A%B6%E6%80%81%E5%90%AB%E4%B9%89%E5%88%86%E5%88%AB%E6%98%AF%E4%BB%80%E4%B9%88)

ajax的readyState共有5个状态，分别是0-4，其中每个数字的含义分别是0代表还没调用open方法，1代表的是未调用send方法，也就是还没发送数据给服务器 2代表的是还没有接收到响应，3代表的是开始接收到了部分数据，4代表的是接收完成，数据可以在客户端使用了。

### 50.对于ES7你了解多少？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#50%E5%AF%B9%E4%BA%8Ees7%E4%BD%A0%E4%BA%86%E8%A7%A3%E5%A4%9A%E5%B0%91)

### 51.请简要介绍一下service worker？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#51%E8%AF%B7%E7%AE%80%E8%A6%81%E4%BB%8B%E7%BB%8D%E4%B8%80%E4%B8%8Bservice-worker)

### 52.SPA的路由是如果实现的，如果你来做一个前端路由，你会怎么做？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#52spa%E7%9A%84%E8%B7%AF%E7%94%B1%E6%98%AF%E5%A6%82%E6%9E%9C%E5%AE%9E%E7%8E%B0%E7%9A%84%E5%A6%82%E6%9E%9C%E4%BD%A0%E6%9D%A5%E5%81%9A%E4%B8%80%E4%B8%AA%E5%89%8D%E7%AB%AF%E8%B7%AF%E7%94%B1%E4%BD%A0%E4%BC%9A%E6%80%8E%E4%B9%88%E5%81%9A)

### 53.AMD与CMD的区别有哪些？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#53amd%E4%B8%8Ecmd%E7%9A%84%E5%8C%BA%E5%88%AB%E6%9C%89%E5%93%AA%E4%BA%9B)

### 54.听说过UMD吗？可以简要介绍一下吗？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#54%E5%90%AC%E8%AF%B4%E8%BF%87umd%E5%90%97%E5%8F%AF%E4%BB%A5%E7%AE%80%E8%A6%81%E4%BB%8B%E7%BB%8D%E4%B8%80%E4%B8%8B%E5%90%97)

### 55.百度的构建工具FIS你了解吗？

[](https://github.com/huruji/FE-Interview/blob/master/docs/JavaScript.md#55%E7%99%BE%E5%BA%A6%E7%9A%84%E6%9E%84%E5%BB%BA%E5%B7%A5%E5%85%B7fis%E4%BD%A0%E4%BA%86%E8%A7%A3%E5%90%97)

---

|theme  主题|highlight  亮点|
|---|---|
|juejin  嘿|

> 注意：每道题前面出现的 (xx) 数字代表这道题出现的频次，此 JS 基础是基于 30+ 篇前端面经整理出的问题和对应的回答、参考链接等。文章内容为拿到 Offer 的本人整理。

## （2）问：0.1 + 0.2 === 0.3 嘛？为什么？

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#2%E9%97%AE01--02--03-%E5%98%9B%E4%B8%BA%E4%BB%80%E4%B9%88)

JavaScript 使用 Number 类型来表示数字（整数或浮点数），遵循 IEEE 754 标准，通过 64 位来表示一个数字（1 + 11 + 52）

-   1 符号位，0 表示正数，1 表示负数 s
-   11 指数位（e）
-   52 尾数，小数部分（即有效数字）

最大安全数字：Number.MAX\_SAFE\_INTEGER = Math.pow(2, 53) - 1，转换成整数就是 16 位，所以 0.1 === 0.1，是因为通过 toPrecision(16) 去有效位之后，两者是相等的。

在两数相加时，会先转换成二进制，0.1 和 0.2 转换成二进制的时候尾数会发生无限循环，然后进行对阶运算，JS 引擎对二进制进行截断，所以造成精度丢失。

所以总结：**精度丢失可能出现在进制转换和对阶运算中**

### 参考链接

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E5%8F%82%E8%80%83%E9%93%BE%E6%8E%A5)

-   [https://juejin.im/post/5b90e00e6fb9a05cf9080dff](https://juejin.im/post/5b90e00e6fb9a05cf9080dff)

## （4）问：JS 数据类型

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#4%E9%97%AEjs-%E6%95%B0%E6%8D%AE%E7%B1%BB%E5%9E%8B)

基本类型：Number、Boolean、String、null、undefined、symbol（ES6 新增的），BigInt（ES2020） 引用类型：Object，对象子类型（Array，Function）

基本类型：Number、Boolean、String、null、undefined、symbol（ES6 新增的）、BigInt（ES2020） 引用类型：Object，对象子类型（Array，Function）

### 参考链接

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E5%8F%82%E8%80%83%E9%93%BE%E6%8E%A5-1)

-   [https://juejin.im/post/5b2b0a6051882574de4f3d96](https://juejin.im/post/5b2b0a6051882574de4f3d96)
-   [https://developer.mozilla.org/zh-CN/docs/Web/JavaScript/Data\_structures](https://developer.mozilla.org/zh-CN/docs/Web/JavaScript/Data_structures)

## 问：JS 整数是怎么表示的？

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E9%97%AEjs-%E6%95%B4%E6%95%B0%E6%98%AF%E6%80%8E%E4%B9%88%E8%A1%A8%E7%A4%BA%E7%9A%84)

-   通过 Number 类型来表示，遵循 IEEE754 标准，通过 64 位来表示一个数字，（1 + 11 + 52），最大安全数字是 Math.pow(2, 53) - 1，对于 16 位十进制。（符号位 + 指数位 + 小数部分有效位）

## 问：Number() 的存储空间是多大？如果后台发送了一个超过最大自己的数字怎么办

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E9%97%AEnumber-%E7%9A%84%E5%AD%98%E5%82%A8%E7%A9%BA%E9%97%B4%E6%98%AF%E5%A4%9A%E5%A4%A7%E5%A6%82%E6%9E%9C%E5%90%8E%E5%8F%B0%E5%8F%91%E9%80%81%E4%BA%86%E4%B8%80%E4%B8%AA%E8%B6%85%E8%BF%87%E6%9C%80%E5%A4%A7%E8%87%AA%E5%B7%B1%E7%9A%84%E6%95%B0%E5%AD%97%E6%80%8E%E4%B9%88%E5%8A%9E)

Math.pow(2, 53) ，53 为有效数字，会发生截断，等于 JS 能支持的最大数字。

## （4）写代码：实现函数能够深度克隆基本类型

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#4%E5%86%99%E4%BB%A3%E7%A0%81%E5%AE%9E%E7%8E%B0%E5%87%BD%E6%95%B0%E8%83%BD%E5%A4%9F%E6%B7%B1%E5%BA%A6%E5%85%8B%E9%9A%86%E5%9F%BA%E6%9C%AC%E7%B1%BB%E5%9E%8B)

浅克隆：

```js
function shallowClone(obj) {
  let cloneObj = {};

  for (let i in obj) {
    cloneObj[i] = obj[i];
  }

  return cloneObj;
}
```

深克隆：

-   考虑基础类型
-   引用类型
    -   RegExp、Date、函数 不是 JSON 安全的
    -   会丢失 constructor，所有的构造函数都指向 Object
    -   破解循环引用

```js
function deepCopy(obj) {
  if (typeof obj === "object") {
    var result = obj.constructor === Array ? [] : {};

    for (var i in obj) {
      result[i] = typeof obj[i] === "object" ? deepCopy(obj[i]) : obj[i];
    }
  } else {
    var result = obj;
  }

  return result;
}
```

## 问：事件流

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E9%97%AE%E4%BA%8B%E4%BB%B6%E6%B5%81)

事件流是网页元素接收事件的顺序，"DOM2 级事件"规定的事件流包括三个阶段：事件捕获阶段、处于目标阶段、事件冒泡阶段。 首先发生的事件捕获，为截获事件提供机会。然后是实际的目标接受事件。最后一个阶段是时间冒泡阶段，可以在这个阶段对事件做出响应。 虽然捕获阶段在规范中规定不允许响应事件，但是实际上还是会执行，所以有两次机会获取到目标对象。

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <title>事件冒泡</title>
  </head>
  <body>
    <div>
      <p id="parEle">我是父元素 <span id="sonEle">我是子元素</span></p>
    </div>
  </body>
</html>
<script type="text/javascript">
  var sonEle = document.getElementById("sonEle");
  var parEle = document.getElementById("parEle");

  parEle.addEventListener(
    "click",
    function () {
      alert("父级 冒泡");
    },
    false
  );
  parEle.addEventListener(
    "click",
    function () {
      alert("父级 捕获");
    },
    true
  );

  sonEle.addEventListener(
    "click",
    function () {
      alert("子级冒泡");
    },
    false
  );
  sonEle.addEventListener(
    "click",
    function () {
      alert("子级捕获");
    },
    true
  );
</script>
```

当容器元素及嵌套元素，即在`捕获阶段`又在`冒泡阶段`调用事件处理程序时：**事件按 DOM 事件流的顺序**执行事件处理程序：

-   父级捕获
-   子级捕获
-   子级冒泡
-   父级冒泡

且当事件处于目标阶段时，事件调用顺序决定于绑定事件的**书写顺序**，按上面的例子为，先调用冒泡阶段的事件处理程序，再调用捕获阶段的事件处理程序。依次 alert 出“子集冒泡”，“子集捕获”。

### IE 兼容

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#ie-%E5%85%BC%E5%AE%B9)

-   attchEvent('on' + type, handler)
    
    attchEvent（'on' + type， handler）
-   detachEvent('on' + type, handler)
    
    detachEvent（'on' + type， handler）

### 参考链接

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E5%8F%82%E8%80%83%E9%93%BE%E6%8E%A5-2)

-   [https://juejin.im/entry/5826ba9d0ce4630056f85e07](https://juejin.im/entry/5826ba9d0ce4630056f85e07)

## 问：事件是如何实现的？

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E9%97%AE%E4%BA%8B%E4%BB%B6%E6%98%AF%E5%A6%82%E4%BD%95%E5%AE%9E%E7%8E%B0%E7%9A%84)

基于发布订阅模式，就是在浏览器加载的时候会读取事件相关的代码，但是只有实际等到具体的事件触发的时候才会执行。

比如点击按钮，这是个事件（Event），而负责处理事件的代码段通常被称为事件处理程序（Event Handler），也就是「启动对话框的显示」这个动作。

在 Web 端，我们常见的就是 DOM 事件：

-   DOM0 级事件，直接在 html 元素上绑定 on-event，比如 onclick，取消的话，dom.onclick = null，同一个事件只能有一个处理程序，后面的会覆盖前面的。
-   DOM2 级事件，通过 addEventListener 注册事件，通过 removeEventListener 来删除事件，一个事件可以有多个事件处理程序，按顺序执行，捕获事件和冒泡事件
-   DOM3 级事件，增加了事件类型，比如 UI 事件，焦点事件，鼠标事件

### 参考链接

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E5%8F%82%E8%80%83%E9%93%BE%E6%8E%A5-3)

-   [https://zhuanlan.zhihu.com/p/73091706](https://zhuanlan.zhihu.com/p/73091706)

## 问：new 一个函数发生了什么

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E9%97%AEnew-%E4%B8%80%E4%B8%AA%E5%87%BD%E6%95%B0%E5%8F%91%E7%94%9F%E4%BA%86%E4%BB%80%E4%B9%88)

构造调用：

-   创造一个全新的对象
-   这个对象会被执行 \[\[Prototype\]\] 连接，将这个新对象的 \[\[Prototype\]\] 链接到这个构造函数.prototype 所指向的对象
-   这个新对象会绑定到函数调用的 this
-   如果函数没有返回其他对象，那么 new 表达式中的函数调用会自动返回这个新对象

## 问：new 一个构造函数，如果函数返回 `return {}` 、 `return null` ， `return 1` ， `return true` 会发生什么情况？

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E9%97%AEnew-%E4%B8%80%E4%B8%AA%E6%9E%84%E9%80%A0%E5%87%BD%E6%95%B0%E5%A6%82%E6%9E%9C%E5%87%BD%E6%95%B0%E8%BF%94%E5%9B%9E-return---return-null--return-1--return-true-%E4%BC%9A%E5%8F%91%E7%94%9F%E4%BB%80%E4%B9%88%E6%83%85%E5%86%B5)

如果函数返回一个对象，那么 new 这个函数调用返回这个函数的返回对象，否则返回 new 创建的新对象

## 问：`symbol`  有什么用处

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E9%97%AEsymbol-%E6%9C%89%E4%BB%80%E4%B9%88%E7%94%A8%E5%A4%84)

可以用来表示一个独一无二的变量防止命名冲突。但是面试官问还有吗？我没想出其他的用处就直接答我不知道了，还可以利用  `symbol`  不会被常规的方法（除了  `Object.getOwnPropertySymbols`  外）遍历到，所以可以用来模拟私有变量。

主要用来提供遍历接口，布置了  `symbol.iterator`  的对象才可以使用  `for···of`  循环，可以统一处理数据结构。调用之后回返回一个遍历器对象，包含有一个 next 方法，使用 next 方法后有两个返回值 value 和 done 分别表示函数当前执行位置的值和是否遍历完毕。

Symbol.for() 可以在全局访问 symbol

## （3）问：闭包是什么？

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#3%E9%97%AE%E9%97%AD%E5%8C%85%E6%98%AF%E4%BB%80%E4%B9%88)

闭包是指有权访问另外一个函数作用域中的变量的函数

JavaScript 代码的整个执行过程，分为两个阶段，代码编译阶段与代码执行阶段。编译阶段由编译器完成，将代码翻译成可执行代码，这个阶段作用域规则会确定。执行阶段由引擎完成，主要任务是执行可执行代码，执行上下文在这个阶段创建。

[![image.png](https://camo.githubusercontent.com/77e72cf4e5335821336952acb7e4f90c569ce458326c3046039acfecf29571be/68747470733a2f2f70332d6a75656a696e2e62797465696d672e636f6d2f746f732d636e2d692d6b3375316662706663702f63353038613862626164653934613639396430626161643437653564343365647e74706c762d6b3375316662706663702d7a6f6f6d2d312e696d616765)](https://camo.githubusercontent.com/77e72cf4e5335821336952acb7e4f90c569ce458326c3046039acfecf29571be/68747470733a2f2f70332d6a75656a696e2e62797465696d672e636f6d2f746f732d636e2d692d6b3375316662706663702f63353038613862626164653934613639396430626161643437653564343365647e74706c762d6b3375316662706663702d7a6f6f6d2d312e696d616765)

### 什么是作用域？

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E4%BB%80%E4%B9%88%E6%98%AF%E4%BD%9C%E7%94%A8%E5%9F%9F)

ES5 中只存在两种作用域：全局作用域和函数作用域。在 JavaScript 中，我们将作用域定义为一套规则，这套规则用来管理引擎如何在当前作用域以及嵌套子作用域中根据标识符名称进行变量（变量名或者函数名）查找

### 什么是作用域链？

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E4%BB%80%E4%B9%88%E6%98%AF%E4%BD%9C%E7%94%A8%E5%9F%9F%E9%93%BE)

首先要了解作用域链，当访问一个变量时，编译器在执行这段代码时，会首先从当前的作用域中查找是否有这个标识符，如果没有找到，就会去父作用域查找，如果父作用域还没找到继续向上查找，直到全局作用域为止,，而作用域链，就是有当前作用域与上层作用域的一系列变量对象组成，它保证了当前执行的作用域对符合访问权限的变量和函数的有序访问。

### 闭包产生的本质

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E9%97%AD%E5%8C%85%E4%BA%A7%E7%94%9F%E7%9A%84%E6%9C%AC%E8%B4%A8)

当前环境中存在指向父级作用域的引用

### 什么是闭包

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E4%BB%80%E4%B9%88%E6%98%AF%E9%97%AD%E5%8C%85)

闭包是一种特殊的对象，它由两部分组成：执行上下文（代号 A），以及在该执行上下文中创建的函数 （代号 B），当 B 执行时，如果访问了 A 中变量对象的值，那么闭包就会产生，且在 Chrome 中使用这个执行上下文 A 的函数名代指闭包。

### 一般如何产生闭包

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E4%B8%80%E8%88%AC%E5%A6%82%E4%BD%95%E4%BA%A7%E7%94%9F%E9%97%AD%E5%8C%85)

-   返回函数
-   函数当做参数传递

### 闭包的应用场景

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E9%97%AD%E5%8C%85%E7%9A%84%E5%BA%94%E7%94%A8%E5%9C%BA%E6%99%AF)

-   柯里化 bind
-   模块

### 参考文章

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E5%8F%82%E8%80%83%E6%96%87%E7%AB%A0)

-   [https://segmentfault.com/a/1190000012646221](https://segmentfault.com/a/1190000012646221)

## 问：NaN 是什么，用 typeof 会输出什么？

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E9%97%AEnan-%E6%98%AF%E4%BB%80%E4%B9%88%E7%94%A8-typeof-%E4%BC%9A%E8%BE%93%E5%87%BA%E4%BB%80%E4%B9%88)

Not a Number，表示非数字，typeof NaN === 'number'

## （2）问：JS 隐式转换，显示转换

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#2%E9%97%AEjs-%E9%9A%90%E5%BC%8F%E8%BD%AC%E6%8D%A2%E6%98%BE%E7%A4%BA%E8%BD%AC%E6%8D%A2)

一般非基础类型进行转换时会先调用 valueOf，如果 valueOf 无法返回基本类型值，就会调用 toString

### 字符串和数字

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E5%AD%97%E7%AC%A6%E4%B8%B2%E5%92%8C%E6%95%B0%E5%AD%97)

-   "+" 操作符，如果有一个为字符串，那么都转化到字符串然后执行字符串拼接
-   "-" 操作符，转换为数字，相减 (-a, a \* 1 a/1) 都能进行隐式强制类型转换

```js
[] + {} 和 {} + []
```

### 布尔值到数字

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E5%B8%83%E5%B0%94%E5%80%BC%E5%88%B0%E6%95%B0%E5%AD%97)

-   1 + true = 2
    
    1 + 真 = 2
-   1 + false = 1
    
    1 + 假 = 1

### 转换为布尔值

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E8%BD%AC%E6%8D%A2%E4%B8%BA%E5%B8%83%E5%B0%94%E5%80%BC)

-   for 中第二个
-   while  虽然
-   if  如果
-   三元表达式
-   || （逻辑或） && （逻辑与）左边的操作数

### 符号

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E7%AC%A6%E5%8F%B7)

-   不能被转换为数字
-   能被转换为布尔值（都是 true）
-   可以被转换成字符串 "Symbol(cool)"

### 宽松相等和严格相等

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E5%AE%BD%E6%9D%BE%E7%9B%B8%E7%AD%89%E5%92%8C%E4%B8%A5%E6%A0%BC%E7%9B%B8%E7%AD%89)

宽松相等允许进行强制类型转换，而严格相等不允许

#### 字符串与数字

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E5%AD%97%E7%AC%A6%E4%B8%B2%E4%B8%8E%E6%95%B0%E5%AD%97)

转换为数字然后比较

#### 其他类型与布尔类型

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E5%85%B6%E4%BB%96%E7%B1%BB%E5%9E%8B%E4%B8%8E%E5%B8%83%E5%B0%94%E7%B1%BB%E5%9E%8B)

-   先把布尔类型转换为数字，然后继续进行比较

#### 对象与非对象

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E5%AF%B9%E8%B1%A1%E4%B8%8E%E9%9D%9E%E5%AF%B9%E8%B1%A1)

-   执行对象的 ToPrimitive(对象）然后继续进行比较

#### 假值列表

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E5%81%87%E5%80%BC%E5%88%97%E8%A1%A8)

-   undefined  未定义
-   null  无效
-   false  错误
-   +0, -0, NaN  +0， -0， NaN
-   ""

## （2）问：了解 this 嘛，bind，call，apply 具体指什么

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#2%E9%97%AE%E4%BA%86%E8%A7%A3-this-%E5%98%9Bbindcallapply-%E5%85%B7%E4%BD%93%E6%8C%87%E4%BB%80%E4%B9%88)

它们都是函数的方法

`call: Array.prototype.call(this, args1, args2])` `apply: Array.prototype.apply(this, [args1, args2])` ：ES6 之前用来展开数组调用, `foo.appy(null, [])`，ES6 之后使用 ... 操作符

-   New 绑定 > 显示绑定 > 隐式绑定 > 默认绑定
-   如果需要使用 bind 的柯里化和 apply 的数组解构，绑定到 null，尽可能使用 Object.create(null) 创建一个 DMZ 对象

四条规则：

-   默认绑定，没有其他修饰（bind、apply、call)，在非严格模式下定义指向全局对象，在严格模式下定义指向 undefined

```js
function foo() {
  console.log(this.a);
}

var a = 2;
foo();
```

-   隐式绑定：调用位置是否有上下文对象，或者是否被某个对象拥有或者包含，那么隐式绑定规则会把函数调用中的 this 绑定到这个上下文对象。而且，对象属性链只有上一层或者说最后一层在调用位置中起作用

```js
function foo() {
  console.log(this.a);
}

var obj = {
  a: 2,
  foo: foo,
};

obj.foo(); // 2
```

-   显示绑定：通过在函数上运行 call 和 apply ，来显示的绑定 this

```js
function foo() {
  console.log(this.a);
}

var obj = {
  a: 2,
};

foo.call(obj);
```

显示绑定之硬绑定

```js
function foo(something) {
  console.log(this.a, something);

  return this.a + something;
}

function bind(fn, obj) {
  return function () {
    return fn.apply(obj, arguments);
  };
}

var obj = {
  a: 2,
};

var bar = bind(foo, obj);
```

New 绑定，new 调用函数会创建一个全新的对象，并将这个对象绑定到函数调用的 this。

-   New 绑定时，如果是 new 一个硬绑定函数，那么会用 new 新建的对象替换这个硬绑定 this，

```js
function foo(a) {
  this.a = a;
}

var bar = new foo(2);
console.log(bar.a);
```

### （4）问：手写 bind、apply、call

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#4%E9%97%AE%E6%89%8B%E5%86%99-bindapplycall)

```js
// call

Function.prototype.call = function (context, ...args) {
  context = context || window;

  const fnSymbol = Symbol("fn");
  context[fnSymbol] = this;

  context[fnSymbol](...args);
  delete context[fnSymbol];
};
```

```js
// apply

Function.prototype.apply = function (context, argsArr) {
  context = context || window;

  const fnSymbol = Symbol("fn");
  context[fnSymbol] = this;

  context[fnSymbol](...argsArr);
  delete context[fnSymbol];
};
```

```js
// bind

Function.prototype.bind = function (context, ...args) {
  context = context || window;
  const fnSymbol = Symbol("fn");
  context[fnSymbol] = this;

  return function (..._args) {
    args = args.concat(_args);

    context[fnSymbol](...args);
    delete context[fnSymbol];
  };
};
```

## （3）问：`setTimeout(fn, 0)`多久才执行，Event Loop

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#3%E9%97%AEsettimeoutfn-0%E5%A4%9A%E4%B9%85%E6%89%8D%E6%89%A7%E8%A1%8Cevent-loop)

setTimeout 按照顺序放到队列里面，然后等待函数调用栈清空之后才开始执行，而这些操作进入队列的顺序，则由设定的延迟时间来决定

## 手写题：Promise 原理

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E6%89%8B%E5%86%99%E9%A2%98promise-%E5%8E%9F%E7%90%86)

```js
class MyPromise {
  constructor(fn) {
    this.callbacks = [];
    this.state = "PENDING";
    this.value = null;

    fn(this._resolve.bind(this), this._reject.bind(this));
  }

  then(onFulfilled, onRejected) {
    return new MyPromise((resolve, reject) =>
      this._handle({
        onFulfilled: onFulfilled || null,
        onRejected: onRejected || null,
        resolve,
        reject,
      })
    );
  }

  catch(onRejected) {
    return this.then(null, onRejected);
  }

  _handle(callback) {
    if (this.state === "PENDING") {
      this.callbacks.push(callback);

      return;
    }

    let cb =
      this.state === "FULFILLED" ? callback.onFulfilled : callback.onRejected;
    if (!cb) {
      cb = this.state === "FULFILLED" ? callback.resolve : callback.reject;
      cb(this.value);

      return;
    }

    let ret;

    try {
      ret = cb(this.value);
      cb = this.state === "FULFILLED" ? callback.resolve : callback.reject;
    } catch (error) {
      ret = error;
      cb = callback.reject;
    } finally {
      cb(ret);
    }
  }

  _resolve(value) {
    if (value && (typeof value === "object" || typeof value === "function")) {
      let then = value.then;

      if (typeof then === "function") {
        then.call(value, this._resolve.bind(this), this._reject.bind(this));

        return;
      }
    }

    this.state === "FULFILLED";
    this.value = value;
    this.callbacks.forEach((fn) => this._handle(fn));
  }

  _reject(error) {
    this.state === "REJECTED";
    this.value = error;
    this.callbacks.forEach((fn) => this._handle(fn));
  }
}

const p1 = new Promise(function (resolve, reject) {
  setTimeout(() => reject(new Error("fail")), 3000);
});

const p2 = new Promise(function (resolve, reject) {
  setTimeout(() => resolve(p1), 1000);
});

p2.then((result) => console.log(result)).catch((error) => console.log(error));
```

## 问：js 脚本加载问题，async、defer 问题

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E9%97%AEjs-%E8%84%9A%E6%9C%AC%E5%8A%A0%E8%BD%BD%E9%97%AE%E9%A2%98asyncdefer-%E9%97%AE%E9%A2%98)

-   如果依赖其他脚本和 DOM 结果，使用 defer
-   如果与 DOM 和其他脚本依赖不强时，使用 async

### 参考资料

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99)

-   [https://mp.weixin.qq.com/s/pw5lfFeNagmjFj45ygl2dQ](https://mp.weixin.qq.com/s/pw5lfFeNagmjFj45ygl2dQ)

## 问：如何判断一个对象是不是空对象？

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E9%97%AE%E5%A6%82%E4%BD%95%E5%88%A4%E6%96%AD%E4%B8%80%E4%B8%AA%E5%AF%B9%E8%B1%A1%E6%98%AF%E4%B8%8D%E6%98%AF%E7%A9%BA%E5%AF%B9%E8%B1%A1)

Object.keys(obj).length === 0

Object.keys（obj）.length === 0

手写题：在线编程，getUrlParams(url,key); 就是很简单的获取 url 的某个参数的问题，但要考虑边界情况，多个返回值等等

## 问： <script src=’xxx’ ’xxx’/>外部 js 文件先加载还是 onload 先执行，为什么？

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E9%97%AEscript-srcxxx-xxx%E5%A4%96%E9%83%A8-js-%E6%96%87%E4%BB%B6%E5%85%88%E5%8A%A0%E8%BD%BD%E8%BF%98%E6%98%AF-onload-%E5%85%88%E6%89%A7%E8%A1%8C%E4%B8%BA%E4%BB%80%E4%B9%88)

onload 是所以加载完成之后执行的

## 问：怎么加事件监听，两种

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E9%97%AE%E6%80%8E%E4%B9%88%E5%8A%A0%E4%BA%8B%E4%BB%B6%E7%9B%91%E5%90%AC%E4%B8%A4%E7%A7%8D)

onclick 和 addEventListener

## 问：事件传播机制（事件流）

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E9%97%AE%E4%BA%8B%E4%BB%B6%E4%BC%A0%E6%92%AD%E6%9C%BA%E5%88%B6%E4%BA%8B%E4%BB%B6%E6%B5%81)

冒泡和捕获

## （4）问：说一下原型链和原型链的继承吧

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#4%E9%97%AE%E8%AF%B4%E4%B8%80%E4%B8%8B%E5%8E%9F%E5%9E%8B%E9%93%BE%E5%92%8C%E5%8E%9F%E5%9E%8B%E9%93%BE%E7%9A%84%E7%BB%A7%E6%89%BF%E5%90%A7)

-   所有普通的 \[\[Prototype\]\] 链最终都会指向内置的 Object.prototype，其包含了 JavaScript 中许多通用的功能
-   为什么能创建 “类”，借助一种特殊的属性：所有的函数默认都会拥有一个名为 prototype 的共有且不可枚举的属性，它会指向另外一个对象，这个对象通常被称为函数的原型

```js
function Person(name) {
  this.name = name;
}

Person.prototype.constructor = Person;
```

-   在发生 new 构造函数调用时，会将创建的新对象的 \[\[Prototype\]\] 链接到 Person.prototype 指向的对象，这个机制就被称为原型链继承
    
-   方法定义在原型上，属性定义在构造函数上
    
-   首先要说一下 JS 原型和实例的关系：每个构造函数 （constructor）都有一个原型对象（prototype），这个原型对象包含一个指向此构造函数的指针属性，通过 new 进行构造函数调用生成的实例，此实例包含一个指向原型对象的指针，也就是通过 \[\[Prototype\]\] 链接到了这个原型对象
    
-   然后说一下 JS 中属性的查找：当我们试图引用实例对象的某个属性时，是按照这样的方式去查找的，首先查找实例对象上是否有这个属性，如果没有找到，就去构造这个实例对象的构造函数的 prototype 所指向的对象上去查找，如果还找不到，就从这个 prototype 对象所指向的构造函数的 prototype 原型对象上去查找
    
-   什么是原型链：这样逐级查找形似一个链条，且通过   \[\[Prototype\]\] 属性链接，所以被称为原型链
    
-   什么是原型链继承，类比类的继承：当有两个构造函数 A 和 B，将一个构造函数 A 的原型对象的，通过其 \[\[Prototype\]\] 属性链接到另外一个 B 构造函数的原型对象时，这个过程被称之为原型继承。
    

### 标准答案更正确的解释

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E6%A0%87%E5%87%86%E7%AD%94%E6%A1%88%E6%9B%B4%E6%AD%A3%E7%A1%AE%E7%9A%84%E8%A7%A3%E9%87%8A)

**什么是原型链？**

当对象查找一个属性的时候，如果没有在自身找到，那么就会查找自身的原型，如果原型还没有找到，那么会继续查找原型的原型，直到找到 Object.prototype 的原型时，此时原型为 null，查找停止。 这种通过 通过原型链接的逐级向上的查找链被称为原型链

**什么是原型继承？**

一个对象可以使用另外一个对象的属性或者方法，就称之为继承。具体是通过将这个对象的原型设置为另外一个对象，这样根据原型链的规则，如果查找一个对象属性且在自身不存在时，就会查找另外一个对象，相当于一个对象可以使用另外一个对象的属性和方法了。

### 参考链接

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E5%8F%82%E8%80%83%E9%93%BE%E6%8E%A5-4)

-   [https://zhuanlan.zhihu.com/p/35790971](https://zhuanlan.zhihu.com/p/35790971)

## 问：说下对 JS 的了解吧

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E9%97%AE%E8%AF%B4%E4%B8%8B%E5%AF%B9-js-%E7%9A%84%E4%BA%86%E8%A7%A3%E5%90%A7)

是基于原型的动态语言，主要独特特性有 this、原型和原型链。

JS 严格意义上来说分为：语言标准部分（ECMAScript）+ 宿主环境部分

### 语言标准部分

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E8%AF%AD%E8%A8%80%E6%A0%87%E5%87%86%E9%83%A8%E5%88%86)

2015 年发布 ES6，引入诸多新特性使得能够编写大型项目变成可能，标准自 2015 之后以年号代号，每年一更

### 宿主环境部分

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E5%AE%BF%E4%B8%BB%E7%8E%AF%E5%A2%83%E9%83%A8%E5%88%86)

-   在浏览器宿主环境包括 DOM + BOM 等
-   在 Node，宿主环境包括一些文件、数据库、网络、与操作系统的交互等

## 问：数组能够调用的函数有那些？

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E9%97%AE%E6%95%B0%E7%BB%84%E8%83%BD%E5%A4%9F%E8%B0%83%E7%94%A8%E7%9A%84%E5%87%BD%E6%95%B0%E6%9C%89%E9%82%A3%E4%BA%9B)

-   push  用力
-   pop  啪
-   splice  拼接
-   slice  切片
-   shift  转移
-   unshift  未转移
-   sort  分类
-   find  发现
-   findIndex
-   map/filter/reduce 等函数式编程方法
-   还有一些原型链上的方法：toString/valudOf

## 问：如何判断数组类型

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E9%97%AE%E5%A6%82%E4%BD%95%E5%88%A4%E6%96%AD%E6%95%B0%E7%BB%84%E7%B1%BB%E5%9E%8B)

Array.isArray

## 问：  函数中的 arguments 是数组吗？类数组转数组的方法了解一下？

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E9%97%AE-%E5%87%BD%E6%95%B0%E4%B8%AD%E7%9A%84-arguments-%E6%98%AF%E6%95%B0%E7%BB%84%E5%90%97%E7%B1%BB%E6%95%B0%E7%BB%84%E8%BD%AC%E6%95%B0%E7%BB%84%E7%9A%84%E6%96%B9%E6%B3%95%E4%BA%86%E8%A7%A3%E4%B8%80%E4%B8%8B)

是类数组，是属于鸭子类型的范畴，长得像数组，

-   ... 运算符
-   Array.from
-   Array.prototype.slice.apply(arguments)
    
    Array.prototype.slice.apply（参数）

## 问：用过 TypeScript 吗？它的作用是什么？

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E9%97%AE%E7%94%A8%E8%BF%87-typescript-%E5%90%97%E5%AE%83%E7%9A%84%E4%BD%9C%E7%94%A8%E6%98%AF%E4%BB%80%E4%B9%88)

为 JS 添加类型支持，以及提供最新版的 ES 语法的支持，是的利于团队协作和排错，开发大型项目

## 问：PWA 使用过吗？serviceWorker 的使用原理是啥？

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E9%97%AEpwa-%E4%BD%BF%E7%94%A8%E8%BF%87%E5%90%97serviceworker-%E7%9A%84%E4%BD%BF%E7%94%A8%E5%8E%9F%E7%90%86%E6%98%AF%E5%95%A5)

`渐进式网络应用（PWA）`是谷歌在 2015 年底提出的概念。基本上算是 web 应用程序，但在外观和感觉上与`原生app`类似。支持`PWA`的网站可以提供脱机工作、推送通知和设备硬件访问等功能。

`Service Worker`是浏览器在后台独立于网页运行的脚本，它打开了通向不需要网页或用户交互的功能的大门。 现在，它们已包括如推送通知和后台同步等功能。 将来，`Service Worker`将会支持如定期同步或地理围栏等其他功能。 本教程讨论的核心功能是拦截和处理网络请求，包括通过程序来管理缓存中的响应。

### 参考链接

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E5%8F%82%E8%80%83%E9%93%BE%E6%8E%A5-5)

-   [https://juejin.im/post/5e26aa785188254c257c462d#heading-8](https://juejin.im/post/5e26aa785188254c257c462d#heading-8)

## 问：ES6 之前使用 prototype 实现继承

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E9%97%AEes6-%E4%B9%8B%E5%89%8D%E4%BD%BF%E7%94%A8-prototype-%E5%AE%9E%E7%8E%B0%E7%BB%A7%E6%89%BF)

Object.create() 会创建一个 “新” 对象，然后将此对象内部的 \[\[Prototype\]\] 关联到你指定的对象（Foo.prototype）。Object.create(null) 创建一个空 \[\[Prototype\]\] 链接的对象，这个对象无法进行委托。

```js
function Foo(name) {
  this.name = name;
}

Foo.prototype.myName = function () {
  return this.name;
};

// 继承属性，通过借用构造函数调用
function Bar(name, label) {
  Foo.call(this, name);
  this.label = label;
}

// 继承方法，创建备份
Bar.prototype = Object.create(Foo.prototype);

// 必须设置回正确的构造函数，要不然在会发生判断类型出错
Bar.prototype.constructor = Bar;

// 必须在上一步之后
Bar.prototype.myLabel = function () {
  return this.label;
};

var a = new Bar("a", "obj a");

a.myName(); // "a"
a.myLabel(); // "obj a"
```

## 问:如果一个构造函数，bind 了一个对象，用这个构造函数创建出的实例会继承这个对象的属性吗？为什么？

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E9%97%AE%E5%A6%82%E6%9E%9C%E4%B8%80%E4%B8%AA%E6%9E%84%E9%80%A0%E5%87%BD%E6%95%B0bind-%E4%BA%86%E4%B8%80%E4%B8%AA%E5%AF%B9%E8%B1%A1%E7%94%A8%E8%BF%99%E4%B8%AA%E6%9E%84%E9%80%A0%E5%87%BD%E6%95%B0%E5%88%9B%E5%BB%BA%E5%87%BA%E7%9A%84%E5%AE%9E%E4%BE%8B%E4%BC%9A%E7%BB%A7%E6%89%BF%E8%BF%99%E4%B8%AA%E5%AF%B9%E8%B1%A1%E7%9A%84%E5%B1%9E%E6%80%A7%E5%90%97%E4%B8%BA%E4%BB%80%E4%B9%88)

不会继承，因为根据 this 绑定四大规则，new 绑定的优先级高于 bind 显示绑定，通过 new 进行构造函数调用时，会创建一个新对象，这个新对象会代替 bind 的对象绑定，作为此函数的 this，并且在此函数没有返回对象的情况下，返回这个新建的对象

## (3)箭头函数和普通函数有啥区别？箭头函数能当构造函数吗？

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#3%E7%AE%AD%E5%A4%B4%E5%87%BD%E6%95%B0%E5%92%8C%E6%99%AE%E9%80%9A%E5%87%BD%E6%95%B0%E6%9C%89%E5%95%A5%E5%8C%BA%E5%88%AB%E7%AE%AD%E5%A4%B4%E5%87%BD%E6%95%B0%E8%83%BD%E5%BD%93%E6%9E%84%E9%80%A0%E5%87%BD%E6%95%B0%E5%90%97)

-   普通函数通过 function 关键字定义， this 无法结合词法作用域使用，在运行时绑定，只取决于函数的调用方式，在哪里被调用，调用位置。（取决于调用者，和是否独立运行）
-   箭头函数使用被称为 “胖箭头” 的操作 `=>` 定义，箭头函数不应用普通函数 this 绑定的四种规则，而是根据外层（函数或全局）的作用域来决定 this，且箭头函数的绑定无法被修改（new 也不行）。
    -   箭头函数常用于回调函数中，包括事件处理器或定时器
    -   箭头函数和 var self = this，都试图取代传统的 this 运行机制，将 this 的绑定拉回到词法作用域
    -   没有原型、没有 this、没有 super，没有 arguments，没有 new.target
    -   不能通过 new 关键字调用
        -   一个函数内部有两个方法：\[\[Call\]\] 和 \[\[Construct\]\]，在通过 new 进行函数调用时，会执行 \[\[construct\]\] 方法，创建一个实例对象，然后再执行这个函数体，将函数的 this 绑定在这个实例对象上
        -   当直接调用时，执行 \[\[Call\]\] 方法，直接执行函数体
        -   箭头函数没有 \[\[Construct\]\] 方法，不能被用作构造函数调用，当使用 new 进行函数调用时会报错。

```js
function foo() {
  return (a) => {
    console.log(this.a);
  };
}

var obj1 = {
  a: 2,
};

var obj2 = {
  a: 3,
};

var bar = foo.call(obj1);
bar.call(obj2);
```

### 参考资料

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99-1)

-   [https://segmentfault.com/a/1190000015162781](https://segmentfault.com/a/1190000015162781)

## 问：知道 ES6 的 Class 嘛？Static 关键字有了解嘛

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E9%97%AE%E7%9F%A5%E9%81%93-es6-%E7%9A%84-class-%E5%98%9Bstatic-%E5%85%B3%E9%94%AE%E5%AD%97%E6%9C%89%E4%BA%86%E8%A7%A3%E5%98%9B)

为这个类的函数对象直接添加方法，而不是加在这个函数对象的原型对象上

## （3）问：事件循环机制 （Event Loop）

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#3%E9%97%AE%E4%BA%8B%E4%BB%B6%E5%BE%AA%E7%8E%AF%E6%9C%BA%E5%88%B6-event-loop)

事件循环机制从整体上告诉了我们 JavaScript 代码的执行顺序 `Event Loop`即事件循环，是指浏览器或`Node`的一种解决`javaScript`单线程运行时不会阻塞的一种机制，也就是我们经常使用**异步**的原理。

先执行 Script 脚本，然后清空微任务队列，然后开始下一轮事件循环，继续先执行宏任务，再清空微任务队列，如此往复。

-   宏任务：Script/setTimeout/setInterval/setImmediate/ I/O / UI Rendering
-   微任务：process.nextTick()/Promise

上诉的 setTimeout 和 setInterval 等都是任务源，真正进入任务队列的是他们分发的任务。

### 优先级

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E4%BC%98%E5%85%88%E7%BA%A7)

-   setTimeout = setInterval 一个队列
-   setTimeout > setImmediate
-   process.nextTick > Promise

```js
for (const macroTask of macroTaskQueue) {
  handleMacroTask();
  for (const microTask of microTaskQueue) {
    handleMicroTask(microTask);
  }
}
```

### 参考链接

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E5%8F%82%E8%80%83%E9%93%BE%E6%8E%A5-6)

-   [https://juejin.im/post/59e85eebf265da430d571f89](https://juejin.im/post/59e85eebf265da430d571f89)

## （2）手写题：数组扁平化

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#2%E6%89%8B%E5%86%99%E9%A2%98%E6%95%B0%E7%BB%84%E6%89%81%E5%B9%B3%E5%8C%96)

```js
function flatten(arr) {
  let result = [];

  for (let i = 0; i < arr.length; i++) {
    if (Array.isArray(arr[i])) {
      result = result.concat(flatten(arr[i]));
    } else {
      result = result.concat(arr[i]);
    }
  }

  return result;
}

const a = [1, [2, [3, 4]]];
console.log(flatten(a));
```

## 手写题：实现柯里化

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E6%89%8B%E5%86%99%E9%A2%98%E5%AE%9E%E7%8E%B0%E6%9F%AF%E9%87%8C%E5%8C%96)

预先设置一些参数

柯里化是什么：是指这样一个函数，它接收函数 A，并且能返回一个新的函数，这个新的函数能够处理函数 A 的剩余参数

```js
function createCurry(func, args) {
  var argity = func.length;
  var args = args || [];

  return function () {
    var _args = [].slice.apply(arguments);
    args.push(..._args);

    if (args.length < argity) {
      return createCurry.call(this, func, args);
    }

    return func.apply(this, args);
  };
}
```

## 手写题：数组去重

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E6%89%8B%E5%86%99%E9%A2%98%E6%95%B0%E7%BB%84%E5%8E%BB%E9%87%8D)

```js
Array.from(new Set([1, 1, 2, 2]));
```

## 问：let 闭包

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E9%97%AElet-%E9%97%AD%E5%8C%85)

let 会产生临时性死区，在当前的执行上下文中，会进行变量提升，但是未被初始化，所以在执行上下文执行阶段，执行代码如果还没有执行到变量赋值，就引用此变量就会报错，此变量未初始化。

## 问：变量提升

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E9%97%AE%E5%8F%98%E9%87%8F%E6%8F%90%E5%8D%87)

函数在运行的时候，会首先创建执行上下文，然后将执行上下文入栈，然后当此执行上下文处于栈顶时，开始运行执行上下文。

在创建执行上下文的过程中会做三件事：创建变量对象，创建作用域链，确定 this 指向，其中创建变量对象的过程中，首先会为 arguments 创建一个属性，值为 arguments，然后会扫码 function 函数声明，创建一个同名属性，值为函数的引用，接着会扫码 var 变量声明，创建一个同名属性，值为 undefined，这就是变量提升。

## instance 如何使用

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#instance-%E5%A6%82%E4%BD%95%E4%BD%BF%E7%94%A8)

左边可以是任意值，右边只能是函数

```js
"hello tuture" instanceof String; // false
```

## 参考资料

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99-2)

-   [https://juejin.im/post/5d79ccf85188254bf34fd9d1](https://juejin.im/post/5d79ccf85188254bf34fd9d1)
-   [https://mp.weixin.qq.com/s/pw5lfFeNagmjFj45ygl2dQ](https://mp.weixin.qq.com/s/pw5lfFeNagmjFj45ygl2dQ)
-   [https://mp.weixin.qq.com/s/bHclDpsGdfaZQT8u9VRAAw](https://mp.weixin.qq.com/s/bHclDpsGdfaZQT8u9VRAAw)
-   [https://www.jianshu.com/p/cd3fee40ef59](https://www.jianshu.com/p/cd3fee40ef59)

## ❤️ 谢谢支持

[](https://github.com/pftom/frontend-interview/blob/master/%E9%9D%A2%E8%AF%95%E9%A2%98%E7%B3%BB%E5%88%97/%E5%AD%97%E8%8A%82%E8%B7%B3%E5%8A%A8%E6%9C%80%E7%88%B1%E8%80%83%E7%9A%84%E5%89%8D%E7%AB%AF%E9%9D%A2%E8%AF%95%E9%A2%98%EF%BC%9AJavaScript%E5%9F%BA%E7%A1%80.md#%EF%B8%8F-%E8%B0%A2%E8%B0%A2%E6%94%AF%E6%8C%81)

喜欢的话别忘了 分享、点赞、在看 三连哦~。

---

【前端面试复习系列文章】

[2024前端高频面试题-- html篇](https://juejin.cn/post/7316349850855211046 "https://juejin.cn/post/7316349850855211046")

[2024前端高频面试题-- CSS篇](https://juejin.cn/post/6844904013620592654 "https://juejin.cn/post/6844904013620592654")

[2024前端高频面试题-- VUE篇](https://juejin.cn/post/7343484473184698405 "https://juejin.cn/post/7343484473184698405")

[2024前端高频面试题-- react篇](https://juejin.cn/post/7349971654590857216 "https://juejin.cn/post/7349971654590857216")

[2024前端高频面试题-- 前端工程化篇](https://juejin.cn/post/7350535815132659749 "https://juejin.cn/post/7350535815132659749")

[2024前端高频面试题-- HTTP和浏览器篇](https://juejin.cn/post/7351301328206331939 "https://juejin.cn/post/7351301328206331939")

[2024前端高频面试题-- 手写代码篇](https://juejin.cn/post/7353456468094599205 "https://juejin.cn/post/7353456468094599205")

[2024前端高频面试题-- 数据结构与算法篇](https://juejin.cn/post/7356060104565997605 "https://juejin.cn/post/7356060104565997605")

【导读】最近在面试，把一些前端高频面试题或知识点做一个总结，一方面自己做一个梳理和总结，另外一方面也分享给正在面试或有需要的朋友。

下图为思维导图：

![JS.jpg](https://p9-juejin.byteimg.com/tos-cn-i-k3u1fbpfcp/831963d7ed524c3796b1889037da72f9~tplv-k3u1fbpfcp-jj-mark:3024:0:0:0:q75.awebp#?w=1260&h=4032&s=669131&e=jpg&b=313131)

### 1.js基本数据类型有哪些及它们的区别

JavaScript共有八种数据类型，分别是 Undefined、Null、Boolean、Number、String、Object、Symbol、BigInt。

其中 Symbol 和 BigInt 是ES6 中新增的数据类型：

-   Symbol 代表创建后独一无二且不可变的数据类型，它主要是为了解决可能出现的全局变量冲突的问题。
-   BigInt 是一种数字类型的数据，它可以表示任意精度格式的整数，使用 BigInt 可以安全地存储和操作大整数，即使这个数已经超出了 Number 能够表示的安全整数范围。

这些数据可以分为原始数据类型和引用数据类型：

-   栈：原始数据类型（Undefined、Null、Boolean、Number、String、Symbol、BigInt）
-   堆：引用数据类型（对象、数组和函数）

两种类型的区别在于**存储位置的不同：**

-   原始数据类型直接存储在栈（stack）中的简单数据段，占据空间小、大小固定，属于被频繁使用数据，所以放入栈中存储；
-   引用数据类型存储在堆（heap）中的对象，占据空间大、大小不固定。如果存储在栈中，将会影响程序运行的性能；引用数据类型在栈中存储了指针，该指针指向堆中该实体的起始地址。当解释器寻找引用值时，会首先检索其在栈中的地址，取得地址后从堆中获得实体。

堆和栈的概念存在于数据结构和操作系统内存中，在数据结构中：

-   在数据结构中，栈中数据的存取方式为先进后出。
-   堆是一个优先队列，是按优先级来进行排序的，优先级可以按照大小来规定。

在操作系统中，内存被分为栈区和堆区：

-   栈区内存由编译器自动分配释放，存放函数的参数值，局部变量的值等。其操作方式类似于数据结构中的栈。
-   堆区内存一般由开发着分配释放，若开发者不释放，程序结束时可能由垃圾回收机制回收。

### 2\. 数据类型检测的方式有哪些

**（1）typeof**

```javascript
javascript
复制代码console.log(typeof 2);               // number
console.log(typeof true);            // boolean
console.log(typeof 'str');           // string
console.log(typeof []);              // object    
console.log(typeof function(){});    // function
console.log(typeof {});              // object
console.log(typeof undefined);       // undefined
console.log(typeof null);            // object
```

其中数组、对象、null都会被判断为object，其他判断都正确。

**（2）instanceof**

`instanceof`可以正确判断对象的类型，**其内部运行机制是判断在其原型链中能否找到该类型的原型**。

```javascript
javascript
复制代码console.log(2 instanceof Number);                    // false
console.log(true instanceof Boolean);                // false 
console.log('str' instanceof String);                // false 
 
console.log([] instanceof Array);                    // true
console.log(function(){} instanceof Function);       // true
console.log({} instanceof Object);                   // true
```

可以看到，`instanceof`**只能正确判断引用数据类型**，而不能判断基本数据类型。`instanceof` 运算符可以用来测试一个对象在其原型链中是否存在一个构造函数的 `prototype` 属性。

**（3） constructor**

```javascript
javascript
复制代码console.log((2).constructor === Number); // true
console.log((true).constructor === Boolean); // true
console.log(('str').constructor === String); // true
console.log(([]).constructor === Array); // true
console.log((function() {}).constructor === Function); // true
console.log(({}).constructor === Object); // true
```

`constructor`有两个作用，一是判断数据的类型，二是对象实例通过 `constrcutor` 对象访问它的构造函数。需要注意，如果创建一个对象来改变它的原型，`constructor`就不能用来判断数据类型了：

```ini
javascript
复制代码function Fn(){};
 
Fn.prototype = new Array();
 
var f = new Fn();
 
console.log(f.constructor===Fn);    // false
console.log(f.constructor===Array); // true
```

**（4）Object.prototype.toString.call()**

`Object.prototype.toString.call()` 使用 Object 对象的原型方法 toString 来判断数据类型：

```vbscript
javascript
复制代码var a = Object.prototype.toString;
 
console.log(a.call(2));
console.log(a.call(true));
console.log(a.call('str'));
console.log(a.call([]));
console.log(a.call(function(){}));
console.log(a.call({}));
console.log(a.call(undefined));
console.log(a.call(null));
```

同样是检测对象obj调用toString方法，obj.toString()的结果和Object.prototype.toString.call(obj)的结果不一样，这是为什么？

这是因为toString是Object的原型方法，而Array、function等**类型作为Object的实例，都重写了toString方法**。不同的对象类型调用toString方法时，根据原型链的知识，调用的是对应的重写之后的toString方法（function类型返回内容为函数体的字符串，Array类型返回元素组成的字符串…），而不会去调用Object上原型toString方法（返回对象的具体类型），所以采用obj.toString()不能得到其对象类型，只能将obj转换为字符串类型；因此，在想要得到对象的具体类型时，应该调用Object原型上的toString方法。

### 3\. 判断数组的方式有哪些

-   通过Object.prototype.toString.call()做判断

```javascript
javascript
复制代码Object.prototype.toString.call(obj).slice(8,-1) === 'Array';
```

-   通过原型链做判断

```ini
javascript
复制代码obj.__proto__ === Array.prototype;
```

-   通过ES6的Array.isArray()做判断

```ini
javascript
复制代码Array.isArrray(obj);
```

-   通过instanceof做判断

```javascript
javascript
复制代码obj instanceof Array
```

-   通过Array.prototype.isPrototypeOf

```javascript
javascript
复制代码Array.prototype.isPrototypeOf(obj)
```

### 4.请简述JavaScript中的this

this 是执行上下文中的一个属性，它指向最后一次调用这个方法的对象。在实际开发中，this 的指向可以通过四种调用模式来判断。

-   第一种是**函数调用模式**，当一个函数不是一个对象的属性时，直接作为函数来调用时，this 指向全局对象。
-   第二种是**方法调用模式**，如果一个函数作为一个对象的方法来调用时，this 指向这个对象。
-   第三种是**构造器调用模式**，如果一个函数用 new 调用时，函数执行前会新创建一个对象，this 指向这个新创建的对象。
-   第四种是 **apply 、 call 和 bind 调用模式**，这三个方法都可以显示的指定调用函数的 this 指向。其中 apply 方法接收两个参数：一个是 this 绑定的对象，一个是参数数组。call 方法接收的参数，第一个是 this 绑定的对象，后面的其余参数是传入函数执行的参数。也就是说，在使用 call() 方法时，传递给函数的参数必须逐个列举出来。bind 方法通过传入一个对象，返回一个 this 绑定了传入对象的新函数。这个函数的 this 指向除了使用 new 时会被改变，其他情况下都不会改变。

这四种方式，使用构造器调用模式的优先级最高，然后是 apply、call 和 bind 调用模式，然后是方法调用模式，然后是函数调用模式。

3.箭头函数与普通函数有什么区别

**（1）箭头函数比普通函数更加简洁**

-   如果没有参数，就直接写一个空括号即可
-   如果只有一个参数，可以省去参数的括号
-   如果有多个参数，用逗号分割
-   如果函数体的返回值只有一句，可以省略大括号
-   如果函数体不需要返回值，且只有一句话，可以给这个语句前面加一个void关键字。最常见的就是调用一个函数：

```csharp
javascript
复制代码let fn = () => void doesNotReturn();
```

**（2）箭头函数没有自己的this**

箭头函数不会创建自己的this， 所以它没有自己的this，它只会在自己作用域的上一层继承this。所以箭头函数中this的指向在它在定义时已经确定了，之后不会改变。

**（3）箭头函数继承来的this指向永远不会改变**

```javascript
javascript
复制代码var id = 'GLOBAL';
var obj = {
  id: 'OBJ',
  a: function(){
    console.log(this.id);
  },
  b: () => {
    console.log(this.id);
  }
};
obj.a();    // 'OBJ'
obj.b();    // 'GLOBAL'
new obj.a()  // undefined
new obj.b()  // Uncaught TypeError: obj.b is not a constructor
```

对象obj的方法b是使用箭头函数定义的，这个函数中的this就永远指向它定义时所处的全局执行环境中的this，即便这个函数是作为对象obj的方法调用，this依旧指向Window对象。需要注意，定义对象的大括号`{}`是无法形成一个单独的执行环境的，它依旧是处于全局执行环境中。

**（4）call()、apply()、bind()等方法不能改变箭头函数中this的指向**

```bash
javascript
复制代码var id = 'Global';
let fun1 = () => {
    console.log(this.id)
};
fun1();                     // 'Global'
fun1.call({id: 'Obj'});     // 'Global'
fun1.apply({id: 'Obj'});    // 'Global'
fun1.bind({id: 'Obj'})();   // 'Global'
```

**（5）箭头函数不能作为构造函数使用**

构造函数在new的步骤在上面已经说过了，实际上第二步就是将函数中的this指向该对象。 但是由于箭头函数时没有自己的this的，且this指向外层的执行环境，且不能改变指向，所以不能当做构造函数使用。

**（6）箭头函数没有自己的arguments**

箭头函数没有自己的arguments对象。在箭头函数中访问arguments实际上获得的是它外层函数的arguments值。

**（7）箭头函数没有prototype**

**（8）箭头函数不能用作Generator函数，不能使用yeild关键字**

### 5.AMD和CommonJS的区别

它们都是实现模块体系的方式，直到 `ES2015` 出现之前，`JavaScript` 一直没有模块体系。`CommonJS` 是同步的，而 `AMD（Asynchronous Module Definition）` 从全称中可以明显看出是异步的。`CommonJS` 的设计是为服务器端开发考虑的，而 `AMD` 支持异步加载模块，更适合浏览器。

我发现 `AMD` 的语法非常冗长，`CommonJS` 更接近其他语言 `import` 声明语句的用法习惯。大多数情况下，我认为 `AMD` 没有使用的必要，因为如果把所有 `JavaScript` 都捆绑进一个文件中，将无法得到异步加载的好处。此外，`CommonJS` 语法上更接近 `Node` 编写模块的风格，在前后端都使用 `JavaScript` 开发之间进行切换时，语境的切换开销较小。

我很高兴看到 `ES2015` 的模块加载方案同时支持同步和异步，我们终于可以只使用一种方案了。虽然它尚未在浏览器和 `Node` 中完全推出，但是我们可以使用代码转换工具进行转换。

### 6.**ES6**模块与**CommonJS**模块有什么异同？

ES6 Module和CommonJS模块的区别：

-   CommonJS是对模块的浅拷⻉，ES6 Module是对模块的引⽤，即ES6 Module只存只读，不能改变其值，也就是指针指向不能变，类似const；
-   import的接⼝是read-only（只读状态），不能修改其变量值。 即不能修改其变量的指针指向，但可以改变变量内部指针指向，可以对commonJS对重新赋值（改变指针指向），但是对ES6 Module赋值会编译报错。

ES6 Module和CommonJS模块的共同点：

-   CommonJS和ES6 Module都可以对引⼊的对象进⾏赋值，即对对象内部属性的值进⾏改变。

### 7\. let、const、var的区别

**（1）块级作用域：** 块作用域由 `{ }`包括，let和const具有块级作用域，var不存在块级作用域。块级作用域解决了ES5中的两个问题：

-   内层变量可能覆盖外层变量
-   用来计数的循环变量泄露为全局变量

**（2）变量提升：** var存在变量提升，let和const不存在变量提升，即在变量只能在声明之后使用，否在会报错。

**（3）给全局添加属性：** 浏览器的全局对象是window，Node的全局对象是global。var声明的变量为全局变量，并且会将该变量添加为全局对象的属性，但是let和const不会。

**（4）重复声明：** var声明变量时，可以重复声明变量，后声明的同名变量会覆盖之前声明的遍历。const和let不允许重复声明变量。

**（5）暂时性死区：** 在使用let、const命令声明变量之前，该变量都是不可用的。这在语法上，称为**暂时性死区**。使用var声明的变量不存在暂时性死区。

**（6）初始值设置：** 在变量声明时，var 和 let 可以不用设置初始值。而const声明变量必须设置初始值。

**（7）指针指向：** let和const都是ES6新增的用于创建变量的语法。 let创建的变量是可以更改指针指向（可以重新赋值）。但const声明的变量是不允许改变指针的指向。

|**区别**|**var**|**let**|**const**|
|---|---|---|---|
|是否有块级作用域|×|✔️|✔️|
|是否存在变量提升|✔️|×|×|
|是否添加全局属性|✔️|×|×|
|能否重复声明变量|✔️|×|×|
|是否存在暂时性死区|×|✔️|✔️|
|是否必须设置初始值|×|×|✔️|
|能否改变指针指向|✔️|✔️|×|

### 8.new操作符的实现原理

**new操作符的执行过程：**

（1）首先创建了一个新的空对象

（2）设置原型，将对象的原型设置为函数的 prototype 对象。

（3）让函数的 this 指向这个对象，执行构造函数的代码（为这个新对象添加属性）

（4）判断函数的返回值类型，如果是值类型，返回创建的对象。如果是引用类型，就返回这个引用类型的对象。

具体实现：

```javascript
function objectFactory() {
  let newObject = null;
  let constructor = Array.prototype.shift.call(arguments);
  let result = null;
  // 判断参数是否是一个函数
  if (typeof constructor !== "function") {
    console.error("type error");
    return;
  }
  // 新建一个空对象，对象的原型为构造函数的 prototype 对象
  newObject = Object.create(constructor.prototype);
  // 将 this 指向新建对象，并执行函数
  result = constructor.apply(newObject, arguments);
  // 判断返回对象
  let flag = result && (typeof result === "object" || typeof result === "function");
  // 判断返回结果
  return flag ? result : newObject;
}
// 使用方法
objectFactory(构造函数, 初始化参数);
```

### 9.数组有哪些原生方法？

数组和字符串的转换方法：toString()、toLocalString()、join() 其中 join() 方法可以指定转换为字符串时的分隔符。

数组尾部操作的方法 pop() 和 push()，push 方法可以传入多个参数。

数组首部操作的方法 shift() 和 unshift() 重排序的方法 reverse() 和 sort()，sort() 方法可以传入一个函数来进行比较，传入前后两个值，如果返回值为正数，则交换两个参数的位置。

数组连接的方法 concat() ，返回的是拼接好的数组，不影响原数组。

数组截取办法 slice()，用于截取数组中的一部分返回，不影响原数组。

数组插入方法 splice()，影响原数组查找特定项的索引的方法，indexOf() 和 lastIndexOf() 迭代方法 every()、some()、filter()、map() 和 forEach() 方法

数组归并方法 reduce() 和 reduceRight() 方法

### 10.for in和for of的区别

for…of 是ES6新增的遍历方式，允许遍历一个含有iterator接口的数据结构（数组、对象等）并且返回各项的值，和ES3中的for…in的区别如下

-   for…of 遍历获取的是对象的键值，for…in 获取的是对象的键名；
-   for… in 会遍历对象的整个原型链，性能非常差不推荐使用，而 for … of 只遍历当前对象不会遍历原型链；
-   对于数组的遍历，for…in 会返回数组中所有可枚举的属性(包括原型链上可枚举的属性)，for…of 只返回数组的下标对应的属性值；

**总结：** for...in 循环主要是为了遍历对象而生，不适用于遍历数组；for...of 循环可以用来遍历数组、类数组对象，字符串、Set、Map 以及 Generator 对象。

### 11.数组的遍历方法有哪些？

|**方法**|**是否改变原数组**|**特点**|
|---|---|---|
|forEach()|否|数组方法，值是基本类型, 改变不了;如果是引用类型分两种情况：1、没有修改形参元素的地址值, 只是修改形参元素内部的某些属性，会改变原数组；2、直接修改整个元素对象时，无法改变原数组，没有返回值|
|map()|否|数组方法，不改变原数组，有返回值，可链式调用|
|filter()|否|数组方法，过滤数组，返回包含符合条件的元素的数组，可链式调用|
|for...of|否|for...of遍历具有Iterator迭代器的对象的属性，返回的是数组的元素、对象的属性值，不能遍历普通的obj对象，将异步循环变成同步循环|
|every() 和 some()|否|数组方法，some()只要有一个是true，便返回true；而every()只要有一个是false，便返回false.|
|find() 和 findIndex()|否|数组方法，find()返回的是第一个符合条件的值；findIndex()返回的是第一个返回条件的值的索引值|
|reduce() 和 reduceRight()|否|数组方法，reduce()对数组正序操作；reduceRight()对数组逆序操作|

### 12.forEach和map的区别

这方法都是用来遍历数组的，两者区别如下：

-   forEach()方法会针对每一个元素执行提供的函数，对数据的操作会改变原数组，该方法没有返回值；
-   map()方法不会改变原数组的值，返回一个新数组，新数组中的值为原数组调用函数处理之后的值；

### 13.原型和原型链

#### 1\. 对原型、原型链的理解

在JavaScript中是使用构造函数来新建一个对象的，每一个构造函数的内部都有一个 prototype 属性，它的属性值是一个对象，这个对象包含了可以由该构造函数的所有实例共享的属性和方法。当使用构造函数新建一个对象后，在这个对象的内部将包含一个指针，这个指针指向构造函数的 prototype 属性对应的值，在 ES5 中这个指针被称为对象的原型。一般来说不应该能够获取到这个值的，但是现在浏览器中都实现了 **proto** 属性来访问这个属性，但是最好不要使用这个属性，因为它不是规范中规定的。ES5 中新增了一个 Object.getPrototypeOf() 方法，可以通过这个方法来获取对象的原型。

当访问一个对象的属性时，如果这个对象内部不存在这个属性，那么它就会去它的原型对象里找这个属性，这个原型对象又会有自己的原型，于是就这样一直找下去，也就是原型链的概念。原型链的尽头一般来说都是 Object.prototype 所以这就是新建的对象为什么能够使用 toString() 等方法的原因。

**特点：** JavaScript 对象是通过引用来传递的，创建的每个新对象实体中并没有一份属于自己的原型副本。当修改原型时，与之相关的对象也会继承这一改变。

#### 2\. 原型修改、重写

```javascript
javascript
复制代码function Person(name) {
    this.name = name
}
// 修改原型
Person.prototype.getName = function() {}
var p = new Person('hello')
console.log(p.__proto__ === Person.prototype) // true
console.log(p.__proto__ === p.constructor.prototype) // true
// 重写原型
Person.prototype = {
    getName: function() {}
}
var p = new Person('hello')
console.log(p.__proto__ === Person.prototype)        // true
console.log(p.__proto__ === p.constructor.prototype) // false
```

可以看到修改原型的时候p的构造函数不是指向Person了，因为直接给Person的原型对象直接用对象赋值时，它的构造函数指向的了根构造函数Object，所以这时候`p.constructor === Object` ，而不是`p.constructor === Person`。要想成立，就要用constructor指回来：

```ini
javascript
复制代码Person.prototype = {
    getName: function() {}
}
var p = new Person('hello')
p.constructor = Person
console.log(p.__proto__ === Person.prototype)        // true
console.log(p.__proto__ === p.constructor.prototype) // true
```

#### 3\. 原型链指向

```javascript
javascript
复制代码p.__proto__  // Person.prototype
Person.prototype.__proto__  // Object.prototype
p.__proto__.__proto__ //Object.prototype
p.__proto__.constructor.prototype.__proto__ // Object.prototype
Person.prototype.constructor.prototype.__proto__ // Object.prototype
p1.__proto__.constructor // Person
Person.prototype.constructor  // Person
```

#### 4\. 原型链的终点是什么？如何打印出原型链的终点？

由于`Object`是构造函数，原型链终点是`Object.prototype.__proto__`，而`Object.prototype.__proto__=== null // true`，所以，原型链的终点是`null`。原型链上的所有原型都是对象，所有的对象最终都是由`Object`构造的，而`Object.prototype`的下一级是`Object.prototype.__proto__`。

#### 5\. 如何获得对象非原型链上的属性？

使用后`hasOwnProperty()`方法来判断属性是否属于原型链的属性：

```scss
javascript
复制代码function iterate(obj){
   var res=[];
   for(var key in obj){
        if(obj.hasOwnProperty(key))
           res.push(key+': '+obj[key]);
   }
   return res;
} 
```

### 14\. 对执行上下文,作用域(链),闭包的理解

#### 1\. 对闭包的理解

**闭包是指有权访问另一个函数作用域中变量的函数**，创建闭包的最常见的方式就是在一个函数内创建另一个函数，创建的函数可以访问到当前函数的局部变量。

闭包有两个常用的用途；

-   闭包的第一个用途是使我们在函数外部能够访问到函数内部的变量。通过使用闭包，可以通过在外部调用闭包函数，从而在外部访问到函数内部的变量，可以使用这种方法来创建私有变量。
-   闭包的另一个用途是使已经运行结束的函数上下文中的变量对象继续留在内存中，因为闭包函数保留了这个变量对象的引用，所以这个变量对象不会被回收。

比如，函数 A 内部有一个函数 B，函数 B 可以访问到函数 A 中的变量，那么函数 B 就是闭包。

```javascript
javascript
复制代码function A() {
  let a = 1
  window.B = function () {
      console.log(a)
  }
}
A()
B() // 1
```

在 JS 中，闭包存在的意义就是让我们可以间接访问函数内部的变量。经典面试题：循环中使用闭包解决 var 定义函数的问题

```css
javascript
复制代码for (var i = 1; i <= 5; i++) {
  setTimeout(function timer() {
    console.log(i)
  }, i * 1000)
}
```

首先因为 `setTimeout` 是个异步函数，所以会先把循环全部执行完毕，这时候 `i` 就是 6 了，所以会输出一堆 6。解决办法有三种：

-   第一种是使用闭包的方式

```javascript
javascript
复制代码for (var i = 1; i <= 5; i++) {  ;(function(j) {    setTimeout(function timer() {      console.log(j)    }, j * 1000)  })(i)}
```

在上述代码中，首先使用了立即执行函数将 `i` 传入函数内部，这个时候值就被固定在了参数 `j` 上面不会改变，当下次执行 `timer` 这个闭包的时候，就可以使用外部函数的变量 `j`，从而达到目的。

-   第二种就是使用 `setTimeout` 的第三个参数，这个参数会被当成 `timer` 函数的参数传入。

```css
javascript
复制代码for (var i = 1; i <= 5; i++) {
  setTimeout(
    function timer(j) {
      console.log(j)
    },
    i * 1000,
    i
  )
}
```

-   第三种就是使用 `let` 定义 `i` 了来解决问题了，这个也是最为推荐的方式

```css
javascript
复制代码for (let i = 1; i <= 5; i++) {
  setTimeout(function timer() {
    console.log(i)
  }, i * 1000)
}
```

#### 2\. 对作用域、作用域链的理解

##### 1）全局作用域和函数作用域

（1）全局作用域

-   最外层函数和最外层函数外面定义的变量拥有全局作用域
-   所有未定义直接赋值的变量自动声明为全局作用域
-   所有window对象的属性拥有全局作用域
-   全局作用域有很大的弊端，过多的全局作用域变量会污染全局命名空间，容易引起命名冲突。

（2）函数作用域

-   函数作用域声明在函数内部的变零，一般只有固定的代码片段可以访问到
-   作用域是分层的，内层作用域可以访问外层作用域，反之不行

##### 2）块级作用域

-   使用ES6中新增的let和const指令可以声明块级作用域，块级作用域可以在函数中创建也可以在一个代码块中的创建（由`{ }`包裹的代码片段）
-   let和const声明的变量不会有变量提升，也不可以重复声明
-   在循环中比较适合绑定块级作用域，这样就可以把声明的计数器变量限制在循环内部。

**作用域链：** 在当前作用域中查找所需变量，但是该作用域没有这个变量，那这个变量就是自由变量。如果在自己作用域找不到该变量就去父级作用域查找，依次向上级作用域查找，直到访问到window对象就被终止，这一层层的关系就是作用域链。

作用域链的作用是**保证对执行环境有权访问的所有变量和函数的有序访问，通过作用域链，可以访问到外层环境的变量和函数。**

作用域链的本质上是一个指向变量对象的指针列表。变量对象是一个包含了执行环境中所有变量和函数的对象。作用域链的前端始终都是当前执行上下文的变量对象。全局执行上下文的变量对象（也就是全局对象）始终是作用域链的最后一个对象。

当查找一个变量时，如果当前执行环境中没有找到，可以沿着作用域链向后查找。

#### 3\. 对执行上下文的理解

##### 1\. 执行上下文类型

**（1）全局执行上下文**

任何不在函数内部的都是全局执行上下文，它首先会创建一个全局的window对象，并且设置this的值等于这个全局对象，一个程序中只有一个全局执行上下文。

**（2）函数执行上下文**

当一个函数被调用时，就会为该函数创建一个新的执行上下文，函数的上下文可以有任意多个。

**（3）** `eval`**函数执行上下文**

执行在eval函数中的代码会有属于他自己的执行上下文，不过eval函数不常使用，不做介绍。

##### 2\. 执行上下文栈

-   JavaScript引擎使用执行上下文栈来管理执行上下文
-   当JavaScript执行代码时，首先遇到全局代码，会创建一个全局执行上下文并且压入执行栈中，每当遇到一个函数调用，就会为该函数创建一个新的执行上下文并压入栈顶，引擎会执行位于执行上下文栈顶的函数，当函数执行完成之后，执行上下文从栈中弹出，继续执行下一个上下文。当所有的代码都执行完毕之后，从栈中弹出全局执行上下文。

```sql
javascript
复制代码let a = 'Hello World!';
function first() {
  console.log('Inside first function');
  second();
  console.log('Again inside first function');
}
function second() {
  console.log('Inside second function');
}
first();
//执行顺序
//先执行second(),在执行first()
```

##### 3\. 创建执行上下文

创建执行上下文有两个阶段：**创建阶段**和**执行阶段**

**1）创建阶段**

（1）this绑定

-   在全局执行上下文中，this指向全局对象（window对象）
-   在函数执行上下文中，this指向取决于函数如何调用。如果它被一个引用对象调用，那么 this 会被设置成那个对象，否则 this 的值被设置为全局对象或者 undefined

（2）创建词法环境组件

-   词法环境是一种有**标识符——变量映射**的数据结构，标识符是指变量/函数名，变量是对实际对象或原始数据的引用。
-   词法环境的内部有两个组件：**加粗样式**：环境记录器:用来储存变量个函数声明的实际位置**外部环境的引用**：可以访问父级作用域

（3）创建变量环境组件

-   变量环境也是一个词法环境，其环境记录器持有变量声明语句在执行上下文中创建的绑定关系。

**2）执行阶段** 此阶段会完成对变量的分配，最后执行完代码。

**简单来说执行上下文就是指：**

在执行一点JS代码之前，需要先解析代码。解析的时候会先创建一个全局执行上下文环境，先把代码中即将执行的变量、函数声明都拿出来，变量先赋值为undefined，函数先声明好可使用。这一步执行完了，才开始正式的执行程序。

在一个函数执行之前，也会创建一个函数执行上下文环境，跟全局执行上下文类似，不过函数执行上下文会多出this、arguments和函数的参数。

-   全局上下文：变量定义，函数声明
-   函数上下文：变量定义，函数声明，`this`，`arguments`

### 15\. 实现call、apply 及 bind 函数

**（1）call 函数的实现步骤：**

-   判断调用对象是否为函数，即使是定义在函数的原型上的，但是可能出现使用 call 等方式调用的情况。
-   判断传入上下文对象是否存在，如果不存在，则设置为 window 。
-   处理传入的参数，截取第一个参数后的所有参数。
-   将函数作为上下文对象的一个属性。
-   使用上下文对象来调用这个方法，并保存返回结果。
-   删除刚才新增的属性。
-   返回结果。

```javascript
Function.prototype.myCall = function(context) {
  // 判断调用对象
  if (typeof this !== "function") {
    console.error("type error");
  }
  // 获取参数
  let args = [...arguments].slice(1),
    result = null;
  // 判断 context 是否传入，如果未传入则设置为 window
  context = context || window;
  // 将调用函数设为对象的方法
  context.fn = this;
  // 调用函数
  result = context.fn(...args);
  // 将属性删除
  delete context.fn;
  return result;
};
```

**（2）apply 函数的实现步骤：**

-   判断调用对象是否为函数，即使是定义在函数的原型上的，但是可能出现使用 call 等方式调用的情况。
-   判断传入上下文对象是否存在，如果不存在，则设置为 window 。
-   将函数作为上下文对象的一个属性。
-   判断参数值是否传入
-   使用上下文对象来调用这个方法，并保存返回结果。
-   删除刚才新增的属性
-   返回结果

```javascript
Function.prototype.myApply = function(context) {
  // 判断调用对象是否为函数
  if (typeof this !== "function") {
    throw new TypeError("Error");
  }
  let result = null;
  // 判断 context 是否存在，如果未传入则为 window
  context = context || window;
  // 将函数设为对象的方法
  context.fn = this;
  // 调用方法
  if (arguments[1]) {
    result = context.fn(...arguments[1]);
  } else {
    result = context.fn();
  }
  // 将属性删除
  delete context.fn;
  return result;
};
```

**（3）bind 函数的实现步骤：**

-   判断调用对象是否为函数，即使是定义在函数的原型上的，但是可能出现使用 call 等方式调用的情况。
-   保存当前函数的引用，获取其余传入参数值。
-   创建一个函数返回
-   函数内部使用 apply 来绑定函数调用，需要判断函数作为构造函数的情况，这个时候需要传入当前函数的 this 给 apply 调用，其余情况都传入指定的上下文对象。

```javascript
Function.prototype.myBind = function(context) {
  // 判断调用对象是否为函数
  if (typeof this !== "function") {
    throw new TypeError("Error");
  }
  // 获取参数
  var args = [...arguments].slice(1),
    fn = this;
  return function Fn() {
    // 根据调用方式，传入不同绑定值
    return fn.apply(
      this instanceof Fn ? this : context,
      args.concat(...arguments)
    );
  };
};
```

### 16\. call、apply 函数的区别

它们的作用一模一样，区别仅在于传入参数的形式的不同。

-   apply 接受两个参数，第一个参数指定了函数体内 this 对象的指向，第二个参数为一个带下标的集合，这个集合可以为数组，也可以为类数组，apply 方法把这个集合中的元素作为参数传递给被调用的函数。
-   call 传入的参数数量不固定，跟 apply 相同的是，第一个参数也是代表函数体内的 this 指向，从第二个参数开始往后，每个参数被依次传入函数。

### 17\. 异步编程的实现方式？

```markdown
JavaScript中的异步机制可以分为以下几种：

-   **回调函数** 的方式，使用回调函数的方式有一个缺点是，多个回调函数嵌套的时候会造成回调函数地狱，上下两层的回调函数间的代码耦合度太高，不利于代码的可维护。
-   **Promise** 的方式，使用 Promise 的方式可以将嵌套的回调函数作为链式调用。但是使用这种方法，有时会造成多个 then 的链式调用，可能会造成代码的语义不够明确。
-   **generator** 的方式，它可以在函数的执行过程中，将函数的执行权转移出去，在函数外部还可以将执行权转移回来。当遇到异步函数执行的时候，将函数执行权转移出去，当异步函数执行完毕时再将执行权给转移回来。因此在 generator 内部对于异步操作的方式，可以以同步的顺序来书写。使用这种方式需要考虑的问题是何时将函数的控制权转移回来，因此需要有一个自动执行 generator 的机制，比如说 co 模块等方式来实现 generator 的自动执行。
-   **async 函数** 的方式，async 函数是 generator 和 promise 实现的一个自动执行的语法糖，它内部自带执行器，当函数内部执行到一个 await 语句的时候，如果语句返回一个 promise 对象，那么函数将会等待 promise 对象的状态变为 resolve 后再继续向下执行。因此可以将异步逻辑，转化为同步的顺序来书写，并且这个函数可以自动执行。
```

### 18\. setTimeout、Promise、Async/Await 的区别

#### （1）setTimeout

```javascript
javascript
复制代码console.log('script start') //1. 打印 script start
setTimeout(function(){
    console.log('settimeout') // 4. 打印 settimeout
})  // 2. 调用 setTimeout 函数，并定义其完成后执行的回调函数
console.log('script end') //3. 打印 script start
// 输出顺序：script start->script end->settimeout
```

#### （2）Promise

Promise本身是**同步的立即执行函数**， 当在executor中执行resolve或者reject的时候, 此时是异步操作， 会先执行then/catch等，当主栈完成后，才会去调用resolve/reject中存放的方法执行，打印p的时候，是打印的返回结果，一个Promise实例。

```javascript
javascript
复制代码console.log('script start')
let promise1 = new Promise(function (resolve) {
    console.log('promise1')
    resolve()
    console.log('promise1 end')
}).then(function () {
    console.log('promise2')
})
setTimeout(function(){
    console.log('settimeout')
})
console.log('script end')
// 输出顺序: script start->promise1->promise1 end->script end->promise2->settimeout
```

当JS主线程执行到Promise对象时：

-   promise1.then() 的回调就是一个 task
-   promise1 是 resolved或rejected: 那这个 task 就会放入当前事件循环回合的 microtask queue
-   promise1 是 pending: 这个 task 就会放入 事件循环的未来的某个(可能下一个)回合的 microtask queue 中
-   setTimeout 的回调也是个 task ，它会被放入 macrotask queue 即使是 0ms 的情况

#### （3）async/await

```javascript
javascript
复制代码async function async1(){
   console.log('async1 start');
    await async2();
    console.log('async1 end')
}
async function async2(){
    console.log('async2')
}
console.log('script start');
async1();
console.log('script end')
// 输出顺序：script start->async1 start->async2->script end->async1 end
```

async 函数返回一个 Promise 对象，当函数执行的时候，一旦遇到 await 就会先返回，等到触发的异步操作完成，再执行函数体内后面的语句。可以理解为，是让出了线程，跳出了 async 函数体。

例如：

```javascript
javascript
复制代码async function func1() {
    return 1
}
console.log(func1())
```

func1的运行结果其实就是一个Promise对象。因此也可以使用then来处理后续逻辑。

```scss
javascript
复制代码func1().then(res => {
    console.log(res);  // 30
})
```

await的含义为等待，也就是 async 函数需要等待await后的函数执行完成并且有了返回结果（Promise对象）之后，才能继续执行下面的代码。await通过返回一个Promise对象来实现同步的效果。

### 19\. Promise.all和Promise.race的区别的使用场景

**（1）Promise.all** `Promise.all`可以将多个`Promise`实例包装成一个新的Promise实例。同时，成功和失败的返回值是不同的，成功的时候返回的是**一个结果数组**，而失败的时候则返回**最先被reject失败状态的值**。

Promise.all中传入的是数组，返回的也是是数组，并且会将进行映射，传入的promise对象返回的值是按照顺序在数组中排列的，但是注意的是他们执行的顺序并不是按照顺序的，除非可迭代对象为空。

需要注意，Promise.all获得的成功结果的数组里面的数据顺序和Promise.all接收到的数组顺序是一致的，这样当遇到发送多个请求并根据请求顺序获取和使用数据的场景，就可以使用Promise.all来解决。

**（2）Promise.race**

顾名思义，Promse.race就是赛跑的意思，意思就是说，Promise.race(\[p1, p2, p3\])里面哪个结果获得的快，就返回那个结果，不管结果本身是成功状态还是失败状态。当要做一件事，超过多长时间就不做了，可以用这个方法来解决：

```ini
javascript
复制代码Promise.race([promise1,timeOutPromise(5000)]).then(res=>{})
```

### 20\. 对async/await 的理解

async/await其实是`Generator` 的语法糖，它能实现的效果都能用then链来实现，它是为优化then链而开发出来的。从字面上来看，async是“异步”的简写，await则为等待，所以很好理解async 用于申明一个 function 是异步的，而 await 用于等待一个异步方法执行完成。当然语法上强制规定await只能出现在asnyc函数中，先来看看async函数返回了什么：

```javascript
async function testAsy(){
   return 'hello world';
}
let result = testAsy(); 
console.log(result)
```

所以，async 函数返回的是一个 Promise 对象。async 函数（包含函数语句、函数表达式、Lambda表达式）会返回一个 Promise 对象，如果在函数中 `return` 一个直接量，async 会把这个直接量通过 `Promise.resolve()` 封装成 Promise 对象。

async 函数返回的是一个 Promise 对象，所以在最外层不能用 await 获取其返回值的情况下，当然应该用原来的方式：`then()` 链来处理这个 Promise 对象，就像这样：

```javascript
async function testAsy(){
   return 'hello world'
}
let result = testAsy() 
console.log(result)
result.then(v=>{
    console.log(v)   // hello world
})
```

那如果 async 函数没有返回值，又该如何？很容易想到，它会返回 `Promise.resolve(undefined)`。

联想一下 Promise 的特点——无等待，所以在没有 `await` 的情况下执行 async 函数，它会立即执行，返回一个 Promise 对象，并且，绝不会阻塞后面的语句。这和普通返回 Promise 对象的函数并无二致。

**注意：** `Promise.resolve(x)` 可以看作是 `new Promise(resolve => resolve(x))` 的简写，可以用于快速封装字面量对象或其他对象，将其封装成 Promise 实例。

### 21\. 浏览器的垃圾回收机制

````markdown
#### （1）垃圾回收的概念

**垃圾回收**：JavaScript代码运行时，需要分配内存空间来储存变量和值。当变量不在参与运行时，就需要系统收回被占用的内存空间，这就是垃圾回收。

**回收机制**：

-   Javascript 具有自动垃圾回收机制，会定期对那些不再使用的变量、对象所占用的内存进行释放，原理就是找到不再使用的变量，然后释放掉其占用的内存。
-   JavaScript中存在两种变量：局部变量和全局变量。全局变量的生命周期会持续要页面卸载；而局部变量声明在函数中，它的生命周期从函数执行开始，直到函数执行结束，在这个过程中，局部变量会在堆或栈中存储它们的值，当函数执行结束后，这些局部变量不再被使用，它们所占有的空间就会被释放。
-   不过，当局部变量被外部函数使用时，其中一种情况就是闭包，在函数执行结束后，函数外部的变量依然指向函数内部的局部变量，此时局部变量依然在被使用，所以不会回收。

#### （2）垃圾回收的方式

浏览器通常使用的垃圾回收方法有两种：标记清除，引用计数。 **1）标记清除**

-   标记清除是浏览器常见的垃圾回收方式，当变量进入执行环境时，就标记这个变量“进入环境”，被标记为“进入环境”的变量是不能被回收的，因为他们正在被使用。当变量离开环境时，就会被标记为“离开环境”，被标记为“离开环境”的变量会被内存释放。
-   垃圾收集器在运行的时候会给存储在内存中的所有变量都加上标记。然后，它会去掉环境中的变量以及被环境中的变量引用的标记。而在此之后再被加上标记的变量将被视为准备删除的变量，原因是环境中的变量已经无法访问到这些变量了。最后。垃圾收集器完成内存清除工作，销毁那些带标记的值，并回收他们所占用的内存空间。

**2）引用计数**

-   另外一种垃圾回收机制就是引用计数，这个用的相对较少。引用计数就是跟踪记录每个值被引用的次数。当声明了一个变量并将一个引用类型赋值给该变量时，则这个值的引用次数就是1。相反，如果包含对这个值引用的变量又取得了另外一个值，则这个值的引用次数就减1。当这个引用次数变为0时，说明这个变量已经没有价值，因此，在在机回收期下次再运行时，这个变量所占有的内存空间就会被释放出来。
-   这种方法会引起**循环引用**的问题：例如：`obj1`和`obj2`通过属性进行相互引用，两个对象的引用次数都是2。当使用循环计数时，由于函数执行完后，两个对象都离开作用域，函数执行结束，`obj1`和`obj2`还将会继续存在，因此它们的引用次数永远不会是0，就会引起循环引用。

```
function fun() {
    let obj1 = {};
    let obj2 = {};
    obj1.a = obj2; // obj1 引用 obj2
    obj2.a = obj1; // obj2 引用 obj1
}
```

这种情况下，就要手动释放变量占用的内存：

```
obj1.a =  null
 obj2.a =  null
```

#### （3）减少垃圾回收

虽然浏览器可以进行垃圾自动回收，但是当代码比较复杂时，垃圾回收所带来的代价比较大，所以应该尽量减少垃圾回收。

-   **对数组进行优化：** 在清空一个数组时，最简单的方法就是给其赋值为[ ]，但是与此同时会创建一个新的空对象，可以将数组的长度设置为0，以此来达到清空数组的目的。
-   **对**`object`**进行优化：** 对象尽量复用，对于不再使用的对象，就将其设置为null，尽快被回收。
-   **对函数进行优化：** 在循环中的函数表达式，如果可以复用，尽量放在函数的外面。
````

### 22\. 哪些情况会导致内存泄漏

```markdown
以下四种情况会造成内存的泄漏：

-   **意外的全局变量：** 由于使用未声明的变量，而意外的创建了一个全局变量，而使这个变量一直留在内存中无法被回收。
-   **被遗忘的计时器或回调函数：** 设置了 setInterval 定时器，而忘记取消它，如果循环函数有对外部变量的引用的话，那么这个变量会被一直留在内存中，而无法被回收。
-   **脱离 DOM 的引用：** 获取一个 DOM 元素的引用，而后面这个元素被删除，由于一直保留了对这个元素的引用，所以它也无法被回收。
-   **闭包：** 不合理的使用闭包，从而导致某些变量一直被留在内存当中。
```

### 23\. ES6有哪些新特性

1.箭头函数

2.解构赋值

3.模板字符串

4.promise

5.symbol Symbol是ES6中引入的一种新的基本数据类型,用于表示一个独一无二的值,不能与其他数据类型进行运算

6.新的变量声明方式-let和const

7.模块化-es6新增了模块化，根据功能封装模块，通过import导入，然后通过export导出也可以使用export default导出

8.for…of 循环,用于遍历可迭代对象(如数组、Map 和 Set)中的元素

9.扩展运算符:使用 ... 可以将数组或对象展开成多个参数,或者将多个参数合并成一个数组

10.展开运算符:在ES6中用...来表示展开运算符,它可以将数组或者对象进行展开

11.Map 和 Set，引入了两种新的数据结构，分别用于存储键值对和唯一值

12.Proxy，允许在对象和函数调用等操作前后添加自定义的行为

13.类（Class），引入了面向对象编程中类的概念

14.默认参数（Default Parameter），在定义函数时可以给参数设置默认值

### 24\. 匿名函数的典型应用场景是什么？

匿名函数可以在 IIFE 中使用，来封装局部作用域内的代码，以便其声明的变量不会暴露到全局作用域。

```javascript
(function () {
  // 一些代码。
})();
```

匿名函数可以作为只用一次，不需要在其他地方使用的回调函数。当处理函数在调用它们的程序内部被定义时，代码具有更好地自闭性和可读性，可以省去寻找该处理函数的函数体位置的麻烦。

```javascript
setTimeout(function () {
  console.log('Hello world!');
}, 1000);
```

匿名函数可以用于函数式编程或 Lodash（类似于回调函数）。

```c
const arr = [1, 2, 3];
const double = arr.map(function (el) {
  return el * 2;
});
console.log(double); // [2, 4, 6]
```

### 25.你能举出一个柯里化函数（curry function）的例子吗？它有哪些好处？

柯里化（currying）是一种模式，其中具有多个参数的函数被分解为多个函数，当被串联调用时，将一次一个地累积所有需要的参数。这种技术帮助编写函数式风格的代码，使代码更易读、紧凑。值得注意的是，对于需要被 curry 的函数，它需要从一个函数开始，然后分解成一系列函数，每个函数都需要一个参数。

```scss
function curry(fn) {
  if (fn.length === 0) {
    return fn;
  }

  function _curried(depth, args) {
    return function (newArgument) {
      if (depth - 1 === 0) {
        return fn(...args, newArgument);
      }
      return _curried(depth - 1, [...args, newArgument]);
    };
  }

  return _curried(fn.length, []);
}

function add(a, b) {
  return a + b;
}

var curriedAdd = curry(add);
var addFive = curriedAdd(5);

var result = [0, 1, 2, 3, 4, 5].map(addFive); // [5, 6, 7, 8, 9, 10]
```

### 26.什么是事件循环？调用堆栈和任务队列之间有什么区别？

事件循环是一个单线程循环，用于监视调用堆栈并检查是否有工作即将在任务队列中完成。如果调用堆栈为空并且任务队列中有回调函数，则将回调函数出队并推送到调用堆栈中执行。

### 27.js设计模式有哪些？

总体来说设计模式分为三大类：(`C5S7B11`)

1.  **创建型模式**，共五种：**工厂方法模式**、抽象工厂模式、**单例模式**、建造者模式、**原型模式**。
2.  **结构型模式**，共七种：**适配器模式**、**装饰器模式**、**代理模式**、外观模式、桥接模式、组合模式、享元模式。
3.  **行为型模式**，共十一种：策略模式、模板方法模式、**观察者模式/发布订阅模式**、迭代子模式、责任链模式、命令模式、备忘录模式、状态模式、访问者模式、中介者模式、解释器模式。

## 手写单例模式（创建模式）

```javascript
javascript
复制代码let CreateSingleton = (function(){
    let instance;
    return function(name) {
        if (instance) {
            return instance;
        }
        this.name = name;
        return instance = this;
    }
})();
CreateSingleton.prototype.getName = function() {
    console.log(this.name);
}
```

代码测试

```ini
javascript
复制代码let Winner = new CreateSingleton('Winner');
let Looser = new CreateSingleton('Looser');

console.log(Winner === Looser); // true
console.log(Winner.getName());  // 'Winner'
console.log(Looser.getName());  // 'Winner'
```

## 手写观察者模式（行为模式）

```ini
javascript
复制代码// 定义observe
const queuedObservers = new Set();
const observe = fn => queuedObservers.add(fn);


const observable = obj => new Proxy(obj, {
  set(target, key, value, receiver) {
    const result = Reflect.set(target, key, value, receiver);
    // notify
    queuedObservers.forEach(observer => observer());
    return result;
  }
});
```

代码测试

```javascript
javascript
复制代码
obj = observable({
  name:'789'
})

observe(function test(){
  console.log('触发了')
})

obj.name ="前端柒八九"
// 触发了
// 前端柒八九
```

## 手写发布订阅 （行为模式）

```kotlin
javascript
复制代码class Observer {
  caches = {}; // 事件中心
  
  // eventName事件名-独一无二, fn订阅后执行的自定义行为
  on (eventName, fn){ 
    this.caches[eventName] = this.caches[eventName] || [];
    this.caches[eventName].push(fn);
  }
  
  // 发布 => 将订阅的事件进行统一执行
  emit (eventName, data) { 
    if (this.caches[eventName]) {
      this.caches[eventName]
      .forEach(fn => fn(data));
    }
  }
  // 取消订阅 => 若fn不传, 直接取消该事件所有订阅信息
  off (eventName, fn) { 
    if (this.caches[eventName]) {
      const newCaches = fn 
        ? this.caches[eventName].filter(e => e !== fn) 
        : [];
      this.caches[eventName] = newCaches;
    }
  }

}
```

代码测试

```javascript
javascript
复制代码ob = new Observer();

l1 = (data) => console.log(`l1_${data}`)
l2 = (data) => console.log(`l2_${data}`)

ob.on('event1',l1)
ob.on('event1',l2)

//发布订阅
ob.emit('event1',789) 
// l1_789
// l2_789

// 取消，订阅l1
ob.off('event1',l1)

ob.emit('event1',567)
//l2_567
```

## 观察者模式 VS 发布订阅模式

![img](https://p3-juejin.byteimg.com/tos-cn-i-k3u1fbpfcp/c708723f8b984c1c9ceaf24d674306b3~tplv-k3u1fbpfcp-jj-mark:3024:0:0:0:q75.awebp#?w=1014&h=804&s=19910&e=webp&b=fdf8f4)

1.  从表面上看：
    
    -   观察者模式里，只有两个角色 —— **观察者** + **被观察者**
    -   而发布订阅模式里，却不仅仅只有发布者和订阅者两个角色，还有一个经常被我们忽略的 —— {经纪人|Broker}
2.  往更深层次讲：
    
    -   观察者和被观察者，是`松耦合`的关系
    -   发布者和订阅者，则完全不存在耦合
3.  从使用层面上讲：
    
    -   观察者模式，多用于**单个应用内部**
    -   发布订阅模式，则更多的是一种{跨应用的模式|cross-application pattern} ，比如我们常用的消息中间件

PS.未完待续，文中有错误的地方也欢迎评论指出或评论分享自己的面试题。

**另外作者也在找工作，欢迎公司有HC的同学内推，base地：深圳、广州或长沙。**

---

