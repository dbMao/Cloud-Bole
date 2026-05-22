2023-10-19 401 发布于广东

版权

举报

版权声明：

本文内容由阿里云实名注册用户自发贡献，版权归原作者所有，阿里云开发者社区不拥有其著作权，亦不承担相应法律责任。具体规则请查看《 [阿里云开发者社区用户服务协议](https://developer.aliyun.com/article/768092)》和 《[阿里云开发者社区知识产权保护指引](https://developer.aliyun.com/article/768093)》。如果您发现本社区中有涉嫌抄袭的内容，填写 [侵权投诉表单](https://yida.alibaba-inc.com/o/right)进行举报，一经查实，本社区将立刻删除涉嫌侵权内容。

_念念不忘，必有回响。_

_—— 李叔同_

![](https://ucc.alicdn.com/pic/developer-ecology/e7s6zlmuhnrra_1311c5dac92d447f8fe4a832a084559a.jpeg?x-oss-process=image%2Fresize%2Cw_1400%2Cm_lfit%2Fformat%2Cwebp)

## CSS面试题

![](https://ucc.alicdn.com/pic/developer-ecology/e7s6zlmuhnrra_ee1565e04fa948c2a453c160e53b30e1.jpeg?x-oss-process=image%2Fresize%2Cw_1400%2Cm_lfit%2Fformat%2Cwebp)

## 介绍一下CSS的盒子模型

CSS的盒子模型有哪些：标准盒子模型、IE盒子模型

CSS的盒子模型区别：

    标准盒子模型：margin、border、padding、content

    IE盒子模型 ：margin、content（ border +  padding  + content ）

通过CSS如何转换盒子模型：

    box-sizing: content-box;    /\*标准盒子模型\*/

    box-sizing: border-box;   /\*IE盒子模型\*/

## line-height和heigh区别【大厂】

line-height是每一行文字的高，如果文字换行则整个盒子高度会增大（行数\*行高）。

height是一个死值，就是这个盒子的高度。

## CSS选择符有哪些？哪些属性可以继承？

CSS选择符：

    通配（\*）

    id选择器（#）

    类选择器（.）

    标签选择器（div、p、h1...）

    相邻选择器(+)

    后代选择器(ul li)

    子元素选择器（ > ）

    属性选择器(a\[href\])

CSS属性哪些可以继承：

        文字系列：font-size、color、line-height、text-align...

\*\*\*不可继承属性：border、padding、margin...

## CSS优先级算法如何计算？

优先级比较：!important > 内联样式 > id > class > 标签 > 通配

CSS权重计算：

第一：内联样式（style）  权重值:1000

第二：id选择器                 权重值:100

第三：类选择器                   权重值:10

第四：标签&伪元素选择器   权重值:1

第五：通配、>、+         权重值:0

## 用CSS画一个三角形

用边框画（border）,例如：

{

        width: 0;

        height: 0;

        border-left:100px solid transparent;

        border-right:100px solid transparent;

        border-top:100px solid transparent;

        border-bottom:100px solid #ccc;

}

## 一个盒子不给宽度和高度如何水平垂直居中？

> 方式一：

<div class='container'>

    <div class='main'>main</div>

</div>

.container{

        display: flex;

        justify-content: center;

        align-items: center;

        width: 300px;

        height: 300px;

        border:5px solid #ccc;

}

.main{

        background: red;

}

> 方式二：

<div class='container'>

    <div class='main'>main</div>

</div>

.container{

        position: relative;

        width: 300px;

        height: 300px;

        border:5px solid #ccc;

}

.main{

        position: absolute;

        left:50%;

        top:50%;

        background: red;

        transform: translate(-50%,-50%);

}

## display有哪些值？说明他们的作用。

none                隐藏元素

block               把某某元素转换成块元素

inline              把某某元素转换成内联元素

inline-block    把某某元素转换成行内块元素

## 对BFC规范(块级格式化上下文：block formatting context)的理解？

BFC就是页面上一个隔离的独立容器，容器里面的子元素不会影响到外面的元素。

1\. 了解BFC ： 块级格式化上下文。

2\. BFC的原则：如果一个元素具有BFC，那么内部元素再怎么弄，都不会影响到外面的元素。

3\. 如何触发BFC：

        float的值非none

        overflow的值非visible

        display的值为：inline-block、table-cell...

        position的值为:absoute、fixed

## 清除浮动有哪些方式？

1\. 触发BFC

2\. 多创建一个盒子，添加样式：clear: both;

3\. after方式

    ul:after{

            content: '';

            display: block;

            clear: both;

    }

## 在网页中的应该使用奇数还是偶数的字体？为什么呢？

偶数 : 让文字在浏览器上表现更好看。

另外说明：ui给前端一般设计图都是偶数的，这样不管是布局也好，转换px也好，方便一点。

## position有哪些值？分别是根据什么定位的？

static \[默认\]  没有定位

fixed  固定定位，相对于浏览器窗口进行定位。

relative  相对于自身定位，不脱离文档流。

absolute    相对于第一个有relative的父元素，脱离文档流。

relative和absolute区别

1\. relative不脱离文档流 、absolute脱离文档流

2\. relative相对于自身 、 absolute相对于第一个有relative的父元素

3\. relative如果有left、right、top、bottom ==》left、top

     absolute如果有left、right、top、bottom ==》left、right、top、bottom

## 写一个左中右布局占满屏幕，其中左、右俩块固定宽200，中间自适应宽，要求先加载中间块，请写出结构及样式。

双飞翼

## 什么是CSS reset？

reset.css           是一个css文件，用来重置css样式的。

normalize.css   为了增强跨浏览器渲染的一致性，一个CSS 重置样式库。

## css sprite是什么,有什么优缺点

1\. 是什么

    把多个小图标合并成一张大图片。

2\. 优缺点

    优点：减少了http请求的次数，提升了性能。

    缺点：维护比较差（例如图片位置进行修改或者内容宽高修改）

## display: none;与visibility: hidden;的区别

1\. 占用位置的区别

display: none;              是不占用位置的

visibility: hidden;   虽然隐藏了，但是占用位置

2\. 重绘和回流的问题

visibility: hidden; 、 display: none;  产生重绘

display: none;     还会产生一次回流

产生回流一定会造成重绘，但是重绘不一定会造成回流。

产生回流的情况：改变元素的位置(left、top...)、显示隐藏元素....

产生重绘的情况：样式改变、换皮肤

## opacity 和 rgba区别

共同性：实现透明效果

1\. opacity 取值范围0到1之间，0表示完全透明，1表示不透明

2\. rgba   R表示红色，G表示绿色，B表示蓝色，取值可以在正整数或者百分数。A表示透明度取值0到1之间

区别：继承的区别

opacity会继承父元素的opacity属性，而RGBA设置的元素的后代元素不会继承不透明属性。

---

好的，下面是 **CSS 部分面试题 + 详细解析 + Demo 示例代码**，涵盖从基础到布局、选择器、动画等多个知识点，适合系统复习和面试准备。

___

## 🎨 CSS 面试题（共 20 题）+ 详细解析与示例

___

### **1\. 盒模型（Box Model）是什么？**

**答：**

CSS 中每个元素都由以下部分组成：

-   `content`：内容区域
    
-   `padding`：内边距
    
-   `border`：边框
    
-   `margin`：外边距
    

**标准盒模型**：`width` 只包含 content

**IE盒模型**：`width` 包含 content + padding + border

**设置方式：**

```css
box-sizing: content-box;  /* 标准盒模型 */
box-sizing: border-box;   /* IE盒模型 */
```

___

### **2\. 如何水平居中一个块级元素？**

**答：**

设置 `margin: 0 auto` 并指定 `width`。

**示例：**

```css
.center {
  width: 300px;
  margin: 0 auto;
}
```

___

### **3\. 如何让一个行内元素水平居中？**

**答：**

设置 `text-align: center` 给父元素。

**示例：**

```html
<div style="text-align: center;">
  <span>我是行内元素</span>
</div>
```

___

### **4\. 清除浮动的方法有哪些？**

**答：**

-   使用 `clearfix`（推荐）
    
-   设置父元素 `overflow: hidden`
    
-   添加空元素 `clear: both`
    

**clearfix 示例：**

```css
.clearfix::after {
  content: "";
  display: block;
  clear: both;
}
```

___

### **5\. display: none 与 visibility: hidden 区别？**

**答：**

-   `display: none`：元素从文档流中移除，不占空间
    
-   `visibility: hidden`：元素不可见，但仍占据空间
    

___

### **6\. 绝对定位的元素是相对于谁定位的？**

**答：**

相对于最近的“已定位”祖先元素（即设置了 `position: relative/absolute/fixed` 的祖先）。如果没有，则相对 `body`。

**示例：**

```css
.parent {
  position: relative;
}
.child {
  position: absolute;
  top: 0;
  left: 0;
}
```

___

### **7\. 如何让两个 div 左右排列？**

**答：**

-   使用 `float`：老方法
    
-   使用 `flex`：推荐
    

**Flex 示例：**

```css
.container {
  display: flex;
  justify-content: space-between;
}
```

___

### **8\. 什么是 BFC？它的作用？**

**答：**

BFC（块级格式化上下文）是一个独立的布局环境。创建 BFC 可防止元素被浮动遮挡、清除 margin 合并等。

**触发 BFC 方法：**

```css
overflow: hidden;
display: flow-root;
```

___

### **9\. `em` 与 `rem` 的区别？**

**答：**

-   `em`：相对于父元素的字体大小
    
-   `rem`：相对于根元素 `html` 的字体大小
    

___

### **10\. 如何设置一个 div 的宽高比为 16:9？**

**答：**

使用 `padding-top` 百分比的技巧：

```css
.aspect-ratio {
  position: relative;
  width: 100%;
  padding-top: 56.25%; /* 9 / 16 = 0.5625 */
}
```

___

### **11\. 如何实现文本溢出显示省略号？**

**答：**

```css
overflow: hidden;
text-overflow: ellipsis;
white-space: nowrap;
```

___

### **12\. `z-index` 的使用注意点？**

**答：**

-   只对 `position` 不为 `static` 的元素有效
    
-   数值越大越靠上
    

___

### **13\. 如何禁用用户选择文字？**

**答：**

```css
user-select: none;
```

___

### **14\. Flex 容器的主轴、交叉轴是怎么定义的？**

**答：**

-   `flex-direction: row`：主轴为水平方向，交叉轴为垂直
    
-   `flex-direction: column`：主轴为垂直，交叉轴为水平
    

___

### **15\. 如何使用 CSS 画一个三角形？**

**答：**

使用透明边框技巧：

```css
.triangle {
  width: 0;
  height: 0;
  border-left: 50px solid transparent;
  border-right: 50px solid transparent;
  border-bottom: 50px solid red;
}
```

___

### **16\. 伪类与伪元素的区别？**

**答：**

-   伪类（`:hover`、`:nth-child()`）：表示某种状态
    
-   伪元素（`::before`、`::after`）：表示虚拟的 DOM 节点
    

___

### **17\. 如何给元素添加多个背景图？**

**答：**

```css
background-image: url(img1.jpg), url(img2.jpg);
```

___

### **18\. 动画和过渡的区别？**

**答：**

-   `transition`：用于状态变化（如 hover）
    
-   `animation`：可实现更复杂的关键帧动画，具有完整时间轴
    

___

### **19\. 如何让一个元素垂直水平居中？**

**答（Flex 方式）：**

```css
.center {
  display: flex;
  justify-content: center;
  align-items: center;
}
```

___

### **20\. 如何使用媒体查询实现响应式布局？**

**答：**

```css
@media screen and (max-width: 600px) {
  body {
    background: lightblue;
  }
}
```

___

---

## CSS(3)部分

[](https://github.com/huruji/FE-Interview/blob/master/docs/CSS.md#css3%E9%83%A8%E5%88%86)

### 1.水平居中的方法

[](https://github.com/huruji/FE-Interview/blob/master/docs/CSS.md#1%E6%B0%B4%E5%B9%B3%E5%B1%85%E4%B8%AD%E7%9A%84%E6%96%B9%E6%B3%95)

1.元素为行内元素，设置父元素text-align:center

2.如果元素宽度固定，可以设置左右margin为auto;

3.如果元素为绝对定位，设置父元素position为relative，元素设left:0;right:0;margin:auto;

4.使用flex-box布局，指定justify-content属性为center

4\. 使用灵活盒布局，将 justify-content 属性指定为中心

5.display设置为tabel-ceil  5.display 设置为 tabel-ceil

### 2.垂直居中的方法

[](https://github.com/huruji/FE-Interview/blob/master/docs/CSS.md#2%E5%9E%82%E7%9B%B4%E5%B1%85%E4%B8%AD%E7%9A%84%E6%96%B9%E6%B3%95)

1.将显示方式设置为表格，display:table-cell,同时设置vertial-align：middle

2.使用flex布局，设置为align-item：center

3.绝对定位中设置bottom:0,top:0,并设置margin:auto

4.绝对定位中固定高度时设置top:50%，margin-top值为高度一半的负值

5.文本垂直居中设置line-height为height值

参考：

1.[CSS实现垂直居中的5种方法](https://www.qianduan.net/css-to-achieve-the-vertical-center-of-the-five-kinds-of-methods/)

2.[16种方法实现水平居中垂直居中](https://juejin.im/post/58f818bbb123db006233ab2a)

3.  [Centering in CSS: A Complete Guide
    
    CSS 中的中心化：完整指南](https://css-tricks.com/centering-css-complete-guide/)

### 3.如何实现一个自适应的正方形

[](https://github.com/huruji/FE-Interview/blob/master/docs/CSS.md#3%E5%A6%82%E4%BD%95%E5%AE%9E%E7%8E%B0%E4%B8%80%E4%B8%AA%E8%87%AA%E9%80%82%E5%BA%94%E7%9A%84%E6%AD%A3%E6%96%B9%E5%BD%A2)

利用padding设置为百分比时是相对于父级元素的，因此同时设置width与padding-top(padding-bottom)为同一个百分数， 并且设置height:0即可实现一个正方形。

### 4.简要介绍一下flex布局

[](https://github.com/huruji/FE-Interview/blob/master/docs/CSS.md#4%E7%AE%80%E8%A6%81%E4%BB%8B%E7%BB%8D%E4%B8%80%E4%B8%8Bflex%E5%B8%83%E5%B1%80)

### 5.如何实现两列布局

[](https://github.com/huruji/FE-Interview/blob/master/docs/CSS.md#5%E5%A6%82%E4%BD%95%E5%AE%9E%E7%8E%B0%E4%B8%A4%E5%88%97%E5%B8%83%E5%B1%80)

1.将元素的display设置为行内元素

2.两个元素全部使用浮动

3.一个元素左浮动，第二个元素不便，同时设置一个margin-left值

4.使用flex-box布局

### 6.简要介绍一下CSS3的新特性

[](https://github.com/huruji/FE-Interview/blob/master/docs/CSS.md#6%E7%AE%80%E8%A6%81%E4%BB%8B%E7%BB%8D%E4%B8%80%E4%B8%8Bcss3%E7%9A%84%E6%96%B0%E7%89%B9%E6%80%A7)

可以对CSS3的新特性做一个简单的分类，在布局方面新增了flex布局，在选择器方面新增了例如:first-of-type,nth-child等选择器， 在盒模型方面添加了box-sizing来改变盒模型，在动画方面增加了animation、2d变换、3d变换等。在颜色方面添加透明、rgba等，在字体方面 允许嵌入字体和设置字体阴影，同时当然也有盒子的阴影，最后还有关键的媒体查询。

### 7.如何使用CSS实现硬件加速？

[](https://github.com/huruji/FE-Interview/blob/master/docs/CSS.md#7%E5%A6%82%E4%BD%95%E4%BD%BF%E7%94%A8css%E5%AE%9E%E7%8E%B0%E7%A1%AC%E4%BB%B6%E5%8A%A0%E9%80%9F)

硬件加速是指通过创建独立的复合图层，让GPU来渲染这个图层，从而提高性能， 一般触发硬件加速的CSS属性有transform、opacity、filter，为了避免2D动画在 开始和结束的时候的repaint操作，一般使用tranform:translateZ(0)

参考：

[CSS动画原理及硬件加速](http://www.cnblogs.com/shytong/p/5419565.html)

[CSS动画之硬件加速](https://www.w3cplus.com/css3/introduction-to-hardware-acceleration-css-animations.html)

[CSS3硬件加速也有坑！！！](https://div.io/topic/1348)

### 8.重绘和回流（重排）是什么，如何避免？

[](https://github.com/huruji/FE-Interview/blob/master/docs/CSS.md#8%E9%87%8D%E7%BB%98%E5%92%8C%E5%9B%9E%E6%B5%81%E9%87%8D%E6%8E%92%E6%98%AF%E4%BB%80%E4%B9%88%E5%A6%82%E4%BD%95%E9%81%BF%E5%85%8D)

DOM的变化影响到了元素的几何属性（宽高）,浏览器重新计算元素的几何属性，其他元素的几何 属性和位置也会受到影响，浏览器需要重新构造渲染树，这个过程称为重排，浏览器将受到影响的部分 重新绘制到屏幕上的过程称为重绘。引起重排的原因有1.添加或者删除可见的DOM元素，2.元素位置、 尺寸、内容改变，3.浏览器页面初始化，4.浏览器窗口尺寸改变，重排一定重绘，重绘不一定重排，减少 重绘和重排的方法：1.不在布局信息改变时做DOM查询，2.使用cssText或者className一次性改变属性 3.使用fragment，4.对于多次重排的元素，如动画，使用绝对定位脱离文档流，让他的改变不影响到其他 元素

参考：

1.[高性能JavaScript 重排与重绘](http://www.cnblogs.com/zichi/p/4720000.html)

2.[网页性能管理详解](http://www.ruanyifeng.com/blog/2015/09/web-page-performance-in-depth.html)

3.[重排重绘，看这一篇就够了](https://juejin.im/entry/582f16fca22b9d006b7afd89)

### 9.说一说你了解的圣杯布局和双飞翼布局？

[](https://github.com/huruji/FE-Interview/blob/master/docs/CSS.md#9%E8%AF%B4%E4%B8%80%E8%AF%B4%E4%BD%A0%E4%BA%86%E8%A7%A3%E7%9A%84%E5%9C%A3%E6%9D%AF%E5%B8%83%E5%B1%80%E5%92%8C%E5%8F%8C%E9%A3%9E%E7%BF%BC%E5%B8%83%E5%B1%80)

### 10.说一说css3的animation  10.说一说 css3 的 animation

[](https://github.com/huruji/FE-Interview/blob/master/docs/CSS.md#10%E8%AF%B4%E4%B8%80%E8%AF%B4css3%E7%9A%84animation)

css3的animation是css3新增的动画属性，这个css3动画的每一帧是通过@keyframes来声明的，keyframes声明了动画的名称，通过from、to或者是百分比来定义 每一帧动画元素的状态，通过animation-name来引用这个动画，同时css3动画也可以定义动画运行的时长、动画开始时间、动画播放方向、动画循环次数、动画播放的方式， 这些相关的动画子属性有：animation-name定义动画名、animation-duration定义动画播放的时长、animation-delay定义动画延迟播放的时间、animation-direction定义 动画的播放方向、animation-iteration-count定义播放次数、animation-fill-mode定义动画播放之后的状态、animation-play-state定义播放状态，如暂停运行等、animation-timing-function 定义播放的方式，如恒速播放、艰涩播放等。

### 11.绝对定位和相对定位的区别？

[](https://github.com/huruji/FE-Interview/blob/master/docs/CSS.md#11%E7%BB%9D%E5%AF%B9%E5%AE%9A%E4%BD%8D%E5%92%8C%E7%9B%B8%E5%AF%B9%E5%AE%9A%E4%BD%8D%E7%9A%84%E5%8C%BA%E5%88%AB)

绝对定位是相对于最近的已经定位的祖先元素，没有则相对于body，绝对定位脱离文档流，而相对定位是相对于元素在文档中的初始位置，并且 相对定位的元素仍然占据原有的空间。

参考：

[MDN Positioning  MDN 定位](https://developer.mozilla.org/en-US/docs/Learn/CSS/CSS_layout/Positioning)

### 12.说一下你了解的CSS选择器？

[](https://github.com/huruji/FE-Interview/blob/master/docs/CSS.md#12%E8%AF%B4%E4%B8%80%E4%B8%8B%E4%BD%A0%E4%BA%86%E8%A7%A3%E7%9A%84css%E9%80%89%E6%8B%A9%E5%99%A8)

参考：

[CSS 选择器参考手册](http://www.w3school.com.cn/cssref/css_selectors.asp)

### 13.BFC是什么？介绍一下，如何触发BFC？

[](https://github.com/huruji/FE-Interview/blob/master/docs/CSS.md#13bfc%E6%98%AF%E4%BB%80%E4%B9%88%E4%BB%8B%E7%BB%8D%E4%B8%80%E4%B8%8B%E5%A6%82%E4%BD%95%E8%A7%A6%E5%8F%91bfc)

BFC也就是常说的块格式化上下文，这是一个独立的渲染区域，规定了内部如何布局，并且这个区域的子元素不会影响到外面的元素。其中比较重要的布局规则有内部box垂直放置、计算BFC的高度的时候，浮动元素也参与计算。 触发BFC的规则有根元素、浮动元素、position为absolute或fixed的元素、display属性为inline-block、table-cell、table-caption、flex、inline-fllex、overflow不为visible的元素。

参考：

[前端精选文摘：BFC 神奇背后的原理](http://www.cnblogs.com/lhb25/p/inside-block-formatting-ontext.html)

[块格式化上下文](https://developer.mozilla.org/zh-CN/docs/Web/Guide/CSS/Block_formatting_context)

### 14.CSS3动画如何实现暂停？

[](https://github.com/huruji/FE-Interview/blob/master/docs/CSS.md#14css3%E5%8A%A8%E7%94%BB%E5%A6%82%E4%BD%95%E5%AE%9E%E7%8E%B0%E6%9A%82%E5%81%9C)

css3动画可以通过设置animation-play-state属性为paused来设置这个动画暂停。

### 15.说一说你知道哪些伪类选择器？

[](https://github.com/huruji/FE-Interview/blob/master/docs/CSS.md#15%E8%AF%B4%E4%B8%80%E8%AF%B4%E4%BD%A0%E7%9F%A5%E9%81%93%E5%93%AA%E4%BA%9B%E4%BC%AA%E7%B1%BB%E9%80%89%E6%8B%A9%E5%99%A8)

### 16.简要介绍一下一种css预处理器？

[](https://github.com/huruji/FE-Interview/blob/master/docs/CSS.md#16%E7%AE%80%E8%A6%81%E4%BB%8B%E7%BB%8D%E4%B8%80%E4%B8%8B%E4%B8%80%E7%A7%8Dcss%E9%A2%84%E5%A4%84%E7%90%86%E5%99%A8)

---

### 1.CSS盒模型，在不同浏览器的差异

**css 标准盒子模型**

css盒子模型 又称为框模型（Box Model），包含了元素内容（content）、内边距（padding）、边框（border）、外边距（margin）几个要素。如下图：

![](https://p3-juejin.byteimg.com/tos-cn-i-k3u1fbpfcp/0f50417c11ab478388263512fbd2bd55~tplv-k3u1fbpfcp-jj-mark:3024:0:0:0:q75.awebp)

图中的内层是content依次是padding border margin。通常我们设置背景时就是内容、内边距、边框这三部分，如果border设置颜色的时候会显示boder颜色当boder颜色是透明时会显示background-color的颜色。而该元素的子元素的是从content开始的。而外边距是透明的，不会遮挡其他元素。  

元素框的总宽度=width+padding-left+padding-right+border-left+border-right+margin-left+margin-right; 

元素框的总高度=height+padding-top+padding-bottom+border-top+border-bottom+margin-top+margin-bottom; 

**IE盒子模型**

IE盒子模型如下图：

![](https://p3-juejin.byteimg.com/tos-cn-i-k3u1fbpfcp/ac20b596101a416eb2cd7f4abfdbb22c~tplv-k3u1fbpfcp-jj-mark:3024:0:0:0:q75.awebp)

图中的内层是content依次是content padding border。通常我们设置背景时就是内容、内边距、边框这三部分。而外边距是透明的，不会遮挡其他元素。

 元素框的总宽度=width（padding-left+padding-right+border-left+border-right)；

 元素框的总高度=height（padding-top+padding-bottom+border-top+border-bottom）;

**两个模型宽度和高度的计算（是不一样的）**  

w3c中的盒子模型的宽:包括margin+border+padding+width; width:margin\*2+border\*2+padding\*2+width; height:margin\*2+border\*2+padding\*2+height;  

iE中的盒子模型的width:包括border+padding+width; 

上面的两个宽度相加的属性是一样的。 因此我们应该选择标准盒子模型，在网页的顶部加上 DOCTYPE 声明。

### 2.CSS所有选择器及其优先级、使用场景，哪些可以继承，如何运用at规则

**css选择器种类有：**

通用选择器：\*

id选择器：#header{}

class选择器：.header{}

元素选择器：div{}

子选择器：ul > li{}

后代选择器：div p{}

伪类选择器：:hover、::selection、.action、:first-child、:last-child、:first-of-type、:last-of-type、:nth-of-type(n)、:nth-of-last-type(n)等,例如a:hover{}

伪元素选择器:  :after、:before等,例如：li:after

属性选择器: input\[type="text"\]

组合选择器：E,F/E F（后代选择器）/E>F（子元素选择器）/E+F（直接相邻元素选择器----匹配之后的相邻同级元素）/E~F（普通相邻元素选择器----匹配之后的同级元素）

层次选择器：p~ul 选择前面有p元素的每个ul元素

**css选择器优先级：**

-   选择器优先级由高到低分别为：
    
    !important > 作为style属性写在元素标签上的内联样式 >id选择器>类选择器>伪类选择器>属性选择器>标签选择器> 通配符选择器（\* 应少用）>浏览器自定义；
    
-   当比较多个相同级别的CSS选择器优先级时，它们定义的位置将决定一切。下面从位置上将CSS优先级由高到低分为六级：
    
    1、位于标签里的中所定义的CSS拥有最高级的优先权。 2、第二级的优先属性由位于 标签中的 @import 引入样式表所定义。 3、第三级的优先属性由标签所引入的样式表定义。 4、第四级的优先属性由标签所引入的样式表内的 @import 导入样式表定义。 5、第五级优先的样式有用户设定。 6、最低级的优先权由浏览器默认。
    

**使用场景：**

-   class使用场景：需要某些特定样式的标签则放在同一个class中，需要此样式的标签可再添加此类。（class不可被javascript中的GetElementByID函数所调用）
-   id使用场景：1、根据提供的唯一id号快速获取标签对象，如：document.getElementById(id) ；2、用于充当label标签for属性的值：示例：用户名：，表示单击此label标签时，id为userid的标签获得焦点

**CSS哪些属性可以继承？**

css继承特性主要是指文本方面的继承(比如字体、颜色、字体大小等)，盒模型相关的属性基本没有继承特性。

不可继承的：

display、margin、border、padding、background、height、min-height、max-height、width、min-width、max-width、overflow、position、top、bottom、left、right、z-index、float、clear、 table-layout、vertical-align、page-break-after、page-bread-before和unicode-bidi。

所有元素可继承的：

visibility和cursor

终极块级元素可继承的：

text-indent和text-align

内联元素可继承的：

letter-spacing、word-spacing、white-space、line-height、color、font、font-family、font-size、font-style、font-variant、font-weight、text-decoration、text-transform、direction

列表元素可继承的：

list-style、list-style-type、list-style-position、list-style-image

### 常用at规则及使用示例：

[](https://link.juejin.cn/?target=http%3A%2F%2Fzervanto.farbox.com%2Fpost%2Fcss3mo-fa-mu-lu%2Fcsszhong-de-atgui-ze%23toc_1 "http://zervanto.farbox.com/post/css3mo-fa-mu-lu/csszhong-de-atgui-ze#toc_1")\* [](https://link.juejin.cn/?target=http%3A%2F%2Fzervanto.farbox.com%2Fpost%2Fcss3mo-fa-mu-lu%2Fcsszhong-de-atgui-ze%23toc_1 "http://zervanto.farbox.com/post/css3mo-fa-mu-lu/csszhong-de-atgui-ze#toc_1")[@charset](https://link.juejin.cn/?target=http%3A%2F%2Fzervanto.farbox.com%2Fpost%2Fcss3mo-fa-mu-lu%2Fcsszhong-de-atgui-ze%23toc_1 "http://zervanto.farbox.com/post/css3mo-fa-mu-lu/csszhong-de-atgui-ze#toc_1")

-   [@import](https://link.juejin.cn/?target=http%3A%2F%2Fzervanto.farbox.com%2Fpost%2Fcss3mo-fa-mu-lu%2Fcsszhong-de-atgui-ze%23toc_2 "http://zervanto.farbox.com/post/css3mo-fa-mu-lu/csszhong-de-atgui-ze#toc_2")
    
-   [@namespace](https://link.juejin.cn/?target=http%3A%2F%2Fzervanto.farbox.com%2Fpost%2Fcss3mo-fa-mu-lu%2Fcsszhong-de-atgui-ze%23toc_3 "http://zervanto.farbox.com/post/css3mo-fa-mu-lu/csszhong-de-atgui-ze#toc_3")
    
-   [@document](https://link.juejin.cn/?target=http%3A%2F%2Fzervanto.farbox.com%2Fpost%2Fcss3mo-fa-mu-lu%2Fcsszhong-de-atgui-ze%23toc_4 "http://zervanto.farbox.com/post/css3mo-fa-mu-lu/csszhong-de-atgui-ze#toc_4")
    
-   [@font-face](https://link.juejin.cn/?target=http%3A%2F%2Fzervanto.farbox.com%2Fpost%2Fcss3mo-fa-mu-lu%2Fcsszhong-de-atgui-ze%23toc_5 "http://zervanto.farbox.com/post/css3mo-fa-mu-lu/csszhong-de-atgui-ze#toc_5")
    
-   [@keyframes](https://link.juejin.cn/?target=http%3A%2F%2Fzervanto.farbox.com%2Fpost%2Fcss3mo-fa-mu-lu%2Fcsszhong-de-atgui-ze%23toc_6 "http://zervanto.farbox.com/post/css3mo-fa-mu-lu/csszhong-de-atgui-ze#toc_6")
    
-   [@media](https://link.juejin.cn/?target=http%3A%2F%2Fzervanto.farbox.com%2Fpost%2Fcss3mo-fa-mu-lu%2Fcsszhong-de-atgui-ze%23toc_7 "http://zervanto.farbox.com/post/css3mo-fa-mu-lu/csszhong-de-atgui-ze#toc_7")
    
-   [@page](https://link.juejin.cn/?target=http%3A%2F%2Fzervanto.farbox.com%2Fpost%2Fcss3mo-fa-mu-lu%2Fcsszhong-de-atgui-ze%23toc_8 "http://zervanto.farbox.com/post/css3mo-fa-mu-lu/csszhong-de-atgui-ze#toc_8")
    
-   [@supports](https://link.juejin.cn/?target=http%3A%2F%2Fzervanto.farbox.com%2Fpost%2Fcss3mo-fa-mu-lu%2Fcsszhong-de-atgui-ze%23toc_9 "http://zervanto.farbox.com/post/css3mo-fa-mu-lu/csszhong-de-atgui-ze#toc_9")
    
    /_定义字符集_/ @charset "utf-8"
    
    /_导入css文件_/ @import "base.css" /_自定义字体_/ @font-face {} /_声明CSS3 animation动画关键帧_/ @keyframes fadeIn {} /_媒体查询_/ @media{}
    

### 3.CSS伪类和伪元素有哪些，它们的区别和实际应用

**伪类的例子有：**

:hover

:active

:first-child

:visited

等。

**伪元素的例子有：**

:first-line

:first-letter

:after

:before

**伪类和伪元素的根本区别在于：**

**它们是否创造了新的元素(抽象)**。从我们模仿其意义的角度来看，如果需要添加新元素加以标识的，就是伪元素，反之，如果只需要在既有元素上添加类别的，就是伪类。

伪元素在一个选择器里只能出现一次，并且只能出现在末尾;

伪类则是像真正的类一样发挥着类的作用，没有数量上的限制，只要不是相互排斥的伪类，也可以同时使用在相同的元素上。

**实际使用：**

伪类用一个冒号表示 :first-child

伪元素则使用两个冒号表示 ::first-line 

### 4.CSS几种定位的规则、定位参照物、对文档流的影响，如何选择最好的定位方式，雪碧图实现原理

1）、static定位(普通流定位) -------------- 默认定位

2）、float定位(浮动定位) 例：float:left;

有两个取值：left(左浮动)和right(右浮动)。浮动元素会在没有浮动元素的上方，效果上看是遮挡住了没有浮动的元素，有float样式规则的元素是脱离文档流的，它的父元素的高度并不能有它撑开。

3）、relative定位(相对定位) position:relative;

相对本元素的左上角进行定位，top,left,bottom,right都可以有值。虽然经过定位后，位置可能会移动，但是本元素并没有脱离文档流，还占有原来的页面空间。可以设置z-index。使本元素相对于文档流中的元素，或者脱离文档流但是z-index的值比本元素的值要小的元素更加靠近用户的视线。

相对定位最大的作用是为了实现某个元素相对于本元素的左上角绝对定位，本元素需要设置position为relative。

4）、absolute定位(绝对定位) position:absolute;

相对于祖代中有relative(相对定位)并且离本元素层级关系上是最近的元素的左上角进行定位，如果在祖代元素中没有有relative定位的，就默认相对于body进行定位。

绝对定位是脱离文档流的，与浮动定位是一样的效果，会压在非定位元素的上方。可以设置z-index属性。

**雪碧图实现原理：**

CSS雪碧的基本原理是把你的网站上用到的一些图片整合到一张单独的图片中，从而减少你的网站的HTTP请求数量。该图片使用CSS background和background-position属性渲染，这也就意味着你的标签变得更加复杂了，图片是在CSS中定义，而非标签。

### 5.写出尽可能多的水平垂直居中的方案并对比它们的优缺点

**行内元素水平居中：**

首先看它的父元素是不是块级元素，如果是，则直接给父元素设置 **text-align: center;**

如果不是，则先将其父元素设置为块级元素，再给父元素设置 **text-align: center;**

**块级元素水平居中(定宽度)：**

1）需要谁居中，给其设置 margin: 0 auto; （作用：使盒子自己居中）

2)  首先设置父元素为相对定位，再设置子元素为绝对定位，设置子元素的**left:50%**，即让子元素的左上角水平居中；

设置绝对子元素的 **margin-left: -元素宽度的一半px;** 或者设置**transform: translateX(-50%);**

**块级元素水平居中(不宽度)：**

1.  默认子元素的宽度和父元素一样，这时需要设置子元素为display: inline-block; 或 display: inline;即将其转换成行内块级/行内元素，给父元素设置 text-align: center;
    
2.  首先设置父元素为相对定位，再设置子元素为绝对定位，设置子元素的**left:50%**，即让子元素的左上角水平居中；
    

利用css3新增属性**transform: translateX(-50%);**

**使用flexbox布局实现水平居中（宽度定不定都可以）:**

使用flexbox布局，只需要给待处理的块状元素的父元素添加属性 display: flex; justify-content: center;  

**单行的行内元素垂直居中:**

只需要设置单行行内元素的"行高等于盒子的高"即可；

**多行的行内元素垂直居中:**

使用给父元素设置\*\*display:table-cell;****和****vertical-align: middle;\*\*属即可；

**块级元素垂直居中方法一：使用定位**

首先设置父元素为相对定位，再设置子元素为绝对定位，设置子元素的**top: 50%**，即让子元素的左上角垂直居中；

**定高度：**设置绝对子元素的 **margin-top: -元素高度的一半px;** 或者设置**transform: translateY(-50%);**

**不定高度：**利用css3新增属性**transform: translateY(-50%);**

**块级元素垂直居中\*\*\*\*方法二：使用flexbox布局实现（高度定不定都可以）**

使用flexbox布局，只需要给待处理的块状元素的父元素添加属性 **display: flex; align-items: center;**

**水平垂直居中-已知高度和宽度的元素：**

**方法一：**

设置父元素为相对定位，给子元素设置绝对定位，**top: 0; right: 0; bottom: 0; left: 0; margin: auto;**

**方法二：**

设置父元素为相对定位，给子元素设置绝对定位，**left: 50%; top: 50%; margin-left: -****\-元素宽度的一半px****; margin-top: -****\-元素高度的一半px****;**

\*\*水平垂直居中-\*\***未知高度和宽度的元素：**

**方法一：使用定位属性**

设置父元素为相对定位，给子元素设置绝对定位，**left: 50%; top: 50%; transform: translateX(-50%) translateY(-50%);**

**方案二：使用flex布局实现**

设置父元素为flex定位，**justify-content: center; align-items: center;**

### 6.BFC的布局规则，实现原理，可以解决的问题

BFC直译为**块级格式化上下文**，它是一个独立的渲染区域，只有Block-level box参与，它规定了**内部的Block-level Box**如何布局，并且与外部毫不相干。

**注意**：可以把BFC理解为一个大的盒子，其内部是由Block-level box组成的

#### BFC布局规则：

1.  内部的Box会在垂直方向，一个接一个地放置。
2.  Box垂直方向的距离由margin决定。属于同一个BFC的两个相邻Box的margin会发生重叠
3.  每个元素的margin box的左边， 与包含块border box的左边相接触(对于从左往右的格式化，否则相反)。即使存在浮动也是如此。
4.  BFC的区域不会与float box重叠。
5.  BFC就是页面上的一个隔离的独立容器，容器里面的子元素不会影响到外面的元素。反之也如此。
6.  计算BFC的高度时，浮动元素也参与计算

### BFC的作用及原理：

#### 1\. 自适应两栏布局

#### 2\. 清除内部浮动

#### 3\. 防止垂直 margin 重叠

`BFC`内部的元素和外部的元素绝对不会互相影响，因此， 当`BFC`外部存在浮动时，它不应该影响`BFC`内部Box的布局，`BFC`会通过变窄，而不与浮动有重叠。同样的，当`BFC`内部有浮动时，为了不影响外部元素的布局，`BFC`计算高度时会包括浮动的高度。避免margin重叠也是这样的一个道理。

### 7.CSS函数有哪些？

根据w3cplus中可以划分为以下几类： 

 属性函数：attr()； 

背景图片函数：linear-gradient()、radial-gradient()、conic-gradient()、repeating-linear-gradient()、repeating-radial-gradient()、repeating-conic-gradient()、image-set()、image()、url()、element()；

 颜色函数：rgb()、rgba()、hsl()、hsla()、hwb()、color-mod()；

 图形函数：circle()、ellipse()、inset()、polygon()、path() 

滤镜函数：blur()、brightness()、contrast()、drop-shadow()、grayscale()、hue-rotate()、invert()、opacity()、saturate()、sepia()；  

转换函数：matrix()、matrix3d()、perspective()、rotate()、rotate3d()、rotateX()、rotateY()、rotateZ()、scale()、scale3d()、scaleX()、scaleY()、scaleZ()、skew()、skewX()、skewY()、translate()、translateX()、translateY()、translateZ()、translate3d()；  

数学函数：calc()、min()、max()、mixmax()、repeat()；

 缓动函数：cubic-bezier()、steps()； 

 其他函数：counter()、counters()、toggle()、var()、 symbols()。 

### 8.PostCSS、Sass、Less的异同，以及使用配置，至少掌握一种

  ● 编译环境不一样，Sass的安装需要Ruby环境，是在服务端处理的，而Less是需要引入less.js来处理Less代码输出css到浏览器，也可以在开发环节使用Less，然后编译成css文件，直接放到项目中；

 ● 变量符号不一样，Less是@，而Scss是$；

 ● 输出设置，Less没有输出设置，Sass提供4中输出选项：nested, compact, compressed 和 expanded；

 ● 处理条件语句，Sass支持条件语句，可以使用if{}else{},for{}循环等等。 LESS的条件语句使用有些另类，他不是我们常见的关键词if和else if之类，而其实现方式是利用关键词“when”；

 ● 引用外部文件，文件名如果以下划线\_开头的话，Sass会认为该文件是一个引用文件，不会将其编译为css文件，ess引用外部文件和css中的@import没什么差异；

 ● 工具库的不同，Sass有工具库Compass, 简单说，Sass和Compass的关系有点像Javascript和jQuery的关系,Compass在Sass的基础上，封装了一系列有用的模块和模板，补充强化了Sass的功能。Less有UI组件库Bootstrap,Bootstrap是web前端开发中一个比较有名的前端UI组件库，Bootstrap的样式文件部分源码就是采用Less语法编写。

 ● PostCSS介绍：

PostCSS 的主要功能只有两个：第一个就是前面提到的把 CSS 解析成 JavaScript 可以操作的 AST，第二个就是调用插件来处理 AST 并得到结果。因此，不能简单的把 PostCSS 归类成 CSS 预处理或后处理工具。PostCSS 所能执行的任务非常多，同时涵盖了传统意义上的预处理和后处理。

 ● PostCSS使用

PostCSS 一般不单独使用，而是与已有的构建工具进行集成。PostCSS 与主流的构建工具，如 Webpack、Grunt 和 Gulp 都可以进行集成。完成集成之后，选择满足功能需求的 PostCSS 插件并进行配置。现在经常用到的是基于PostCSS的Autoprefixer插件，使用方式可以在官网的插件库进行查询。下面是官网地址：

[PostCSS官网地址](https://link.juejin.cn/?target=https%3A%2F%2Fwww.postcss.com.cn%2F "https://www.postcss.com.cn/")

### 9.CSS模块化方案有哪些？

 css的模块化方案可能和js的一样多，下面简单介绍几种主要的模块方案。

## oocss

面对对象的规则，主要的原则是两种：分离结构和外观，分离容器和内容。

### 名词解释

分离结构和外观：增加可重复的设计单元，同时去推进产品和ui对这方面的思考，比如下面的css使用时对象模式的命名和模块化规则。

分离容器和内容：指的是样式的使用不以元素位置唯一匹配，在任何位置你都可以使用这个样式，如果你不适用这个样式，会保持默认的样式。

### 实例

```xml
// dom结构<div class="toogle simple">  <div class="toogle-control open">    <div class="toogle-tittle">标题</div>  </div>  <div class="toogle-details "></div></div>

// 模块的标记 唯一标识.toggle{}// 皮肤样式的写法，如果基本结构是一样的，你可以用complex的一个辅助样式.toggle.simple{}// 是否做嵌套写法 相信很多预处理器的部分会支持嵌套 然后很多人会这样写,不被推荐的.toogle{ .toogle-control{ } .toogle-details{ }}// 其实你会这样组织么 不是很建议 这样会降低查询效率 如果能确认唯一性的时候 其实直接写子即可.toogle{}.toogle-control{}.toogle-details{}
```

## smacss

sma和oocss有很多类似之处，但区分的地方有很多，主要是对样式的分类。分别是：基础、布局、模块、状态、主题

### 基础

可以适用于任何位置，我也称全局样式

### 布局

主要是用来实现不同的特色布局，提高布局的复用率，

### 模块

设计中的模块化，可重复使用的一个单元，一般是dom+css的耦合绑定。

### 状态

描述在特定状态下的布局或者模块的特殊化表现，这里我觉得要推荐下《css禅意花园》，在dom结构不变的情况下，可以通过css的皮肤化实现样式的改版。

### 主题

与状态相比更加定制的是，我们会针对有些特殊的模块，进行主题的设置，包括一系列的颜色、尺寸、交互等进行重度设计，参数化设计。

### 案例

```xml
// dom结构<div class="toogle toogle-simple">  <div class="toogle-control is-active">    <div class="toogle-tittle">标题</div>  </div>  <div class="toogle-details "></div></div>
```

与oocss相比，其实大部分设计思路是一样的，以一个类作为css的作用域（作用域就是两个限制，1 不符合场景时限制禁止使用 2 符合场景时要正确的使用），另外的区别就是针对皮肤和状态的不同书写规则。

## bem

bem就是块、元素、修饰符的思维去写样式。它不涉及具体的css结构，只是建议你如何命名css.

### 案例

```xml
// dom结构<div class="toogle toogle--simple">  <div class="toogle_control toogle_control--active">    <div class="toogle_tittle">标题</div>  </div>  <div class="toogle_details "></div></div>
```

### 解释

-   块级：所属组件的名称
-   元素：元素在组件里的名称
-   修饰符：任何与元素修饰相关的类

**style-components**

彻底抛弃 CSS，用 JavaScript 写 CSS 规则,点击[style-components](https://link.juejin.cn/?target=https%3A%2F%2Fgithub.com%2Fstyled-components%2Fstyled-components "https://github.com/styled-components/styled-components")进入github的主页。

****CSS Modules****

使用JS编译原生的CSS文件，使其具备模块化的能力，点击[CSS Modules](https://link.juejin.cn/?target=https%3A%2F%2Fgithub.com%2Fcss-modules%2Fcss-modules "https://github.com/css-modules/css-modules")进入github主页。

这些模块化方案都是各有优缺点，如命名约定：命名复杂、缺乏扩展、 CSS Modules当然也有一些缺点(你得先学会它再去谈优劣)。在众多解决方案中，没有绝对的优劣。还是要结合自己的场景来决定。

### 10.CSS如何配置按需加载

**●** 使用require.js按需加载CSS

```php
//模块test.js
define(['css!../css/test.css'], function() { //先加载依赖样式
    var test = {};
    return test;
});

//配置
require.config({
    map: { //map告诉RequireJS在任何模块之前，都先载入这个模块
        '*': {
            css: 'lib/css'
        }
    },
    paths: {
        test: 'lib/test',
    }
});

//调用
require(['test'])
```

 ● webpack配置CSS的按需加载

这里以ant desgin css 为例：

```yaml
{
  test: /\.(js|mjs|jsx|ts|tsx)$/,
  include: paths.appSrc,
  loader: require.resolve('babel-loader'),
  options: {
    customize: require.resolve(
      'babel-preset-react-app/webpack-overrides'
    ),
    plugins: [
      ["import",{libraryName: "antd", style: 'css'}],   //只需加一行，手动划重点antd按需加载 
      [
        require.resolve('babel-plugin-named-asset-import'),
        {
          loaderMap: {
            svg: {
              ReactComponent: '@svgr/webpack?-svgo,+ref![path]',
            },
          },
        },
      ],
    ], 
    cacheDirectory: true,
    cacheCompression: isEnvProduction,
    compact: isEnvProduction,
  },
}
```

### 11\. 如何防止CSS阻塞渲染

　默认情况下，CSS 被视为阻塞渲染的资源，这意味着浏览器将不会渲染任何已处理的内容，直至 CSSOM 构建完毕。请务必精简您的 CSS，并利用媒体类型和查询来解除对渲染的阻塞。

我们可以通过 CSS“媒体类型”和“媒体查询”来解决这类用例：

```ini
<link href="style.css" rel="stylesheet"> 
<link href="print.css" rel="stylesheet" media="print"> 
<link href="other.css" rel="stylesheet" media="(min-width: 40em)">
```

媒体查询由媒体类型以及零个或多个检查特定媒体特征状况的表达式组成。

例如，上面的第一个样式表声明未提供任何媒体类型或查询，因此它适用于所有情况，也就是说，它始终会阻塞渲染。第二个样式表则不然，它只在打印内容时适用---或许您想重新安排布局、更改字体等等，因此在网页首次加载时，该样式表不需要阻塞渲染。最后，最后一个样式表声明提供由浏览器执行的“媒体查询”：符合条件时，浏览器将阻塞渲染，直至样式表下载并处理完毕。

### 12.熟练使用CSS(3)实现常见动画，如渐变、移动、旋转、缩放等等

我把一些常用的CSS动画效果代码上传到github了，有需要的同学可以点击下载，[CSS常用动画](https://link.juejin.cn/?target=https%3A%2F%2Fgithub.com%2Fqappleh%2FWeb-Daily-Question%2Fblob%2Fmaster%2FCSS%2Fcss%25E5%25B8%25B8%25E7%2594%25A8%25E5%258A%25A8%25E7%2594%25BB.css "https://github.com/qappleh/Web-Daily-Question/blob/master/CSS/css%E5%B8%B8%E7%94%A8%E5%8A%A8%E7%94%BB.css")；

另外还有一些CSS动画库，比如：[animate.css](https://link.juejin.cn/?target=https%3A%2F%2Fdaneden.github.io%2Fanimate.css%2F "https://daneden.github.io/animate.css/")、[magic.css](https://link.juejin.cn/?target=https%3A%2F%2Fgithub.com%2FminiMAC%2Fmagic "https://github.com/miniMAC/magic")、[Hover.css](https://link.juejin.cn/?target=http%3A%2F%2Fianlunn.github.io%2FHover%2F "http://ianlunn.github.io/Hover/")、

### 13.CSS浏览器兼容性写法

1\. 浏览器CSS样式初始化

由于每个浏览器的css默认样式不尽相同，所以最简单有效的方式就是对其进行初始化，相信很多朋友都写过这样的代码，在所有CSS开始前，先把marin和padding都设为0，以防不同浏览器的显示效果不一样。

```css
*{ 
 margin: 0; 
 padding: 0; 
}
```

关于浏览器CSS样式初始化，经验不丰富的话，可能也不知道该初始化什么，这里给大家推荐一个库，Normalize.css，github star数量接近3.4万，选取展示其中几个样式设置，如下：

```css
html { 
 line-height: 1.15; /* Correct the line height in all browsers */ 
 -webkit-text-size-adjust: 100%; /* Prevent adjustments of font size after orientation changes in iOS. */ 
} 
 
body { 
 margin: 0; 
} 
 
a { 
 background-color: transparent; /* Remove the gray background on active links in IE 10. */ 
} 
 
img { 
 border-style: none; /* Remove the border on images inside links in IE 10. */ 
}
```

通过CSS样式初始化，相信能解决不少常规的兼容性问题，接下来再看看浏览器的私有属性。

2\. 浏览器私有属性

我们经常会在某个CSS的属性前添加一些前缀，比如-webkit-，-moz- ，-ms-，这些就是浏览器的私有属性。

为什么会出现私有属性呢？这是因为制定HTML和CSS标准的组织W3C动作是很慢的。

通常，有W3C组织成员提出一个新属性，比如说圆角border-radius，大家都觉得好，但W3C制定标准，要走很复杂的程序，审查等。而浏览器商市场推广时间紧，如果一个属性已经够成熟了，就会在浏览器中加入支持。

但是为避免日后W3C公布标准时有所变更，会加入一个私有前缀，比如-webkit-border-radius，通过这种方式来提前支持新属性。等到日后W3C公布了标准，border-radius的标准写法确立之后，再让新版的浏览器支持border-radius这种写法。常用的前缀有：

-   \-moz代表firefox浏览器私有属性
-   \-ms代表IE浏览器私有属性
-   \-webkit代表chrome、safari私有属性
-   \-o代表opera私有属性

对于私有属性的顺序要注意，把标准写法放到最后，兼容性写法放到前面

```css
 -webkit-transform:rotate(-3deg); /*为Chrome/Safari*/ 
 -moz-transform:rotate(-3deg); /*为Firefox*/ 
 -ms-transform:rotate(-3deg); /*为IE*/ 
 -o-transform:rotate(-3deg); /*为Opera*/ 
 transform:rotate(-3deg);
```

每个CSS属性写这么一堆兼容性代码，无疑是对生命最大的浪费，后面我们会讲一下通过自动化插件来处理这块。

3\. CSS hack

有时我们需要针对不同的浏览器或不同版本写特定的CSS样式，这种针对不同的浏览器/不同版本写相应的CSS code的过程，叫做CSS hack!

CSS hack的写法大致归纳为3种：条件hack、属性级hack、选择符级hack。

-   各游览器常用兼容标记一览表:
    
-   标记
    
    IE6
    
    IE7
    
    IE8
    
    FF
    
    Opera
    
    Sarari
    
    \[\*+><\]
    
    √
    
    √
    
    X
    
    X
    
    X
    
    X
    
    \_
    
    √
    
    X
    
    X
    
    X
    
    X
    
    X
    
    \\9
    
    √
    
    √
    
    √
    
    X
    
    X
    
    X
    
    \\0
    
    X
    
    X
    
    √
    
    X
    
    √
    
    X
    
    @media screen and (-webkit-min-device-pixel-ratio:0){.bb {}}
    
    X
    
    X
    
    X
    
    X
    
    X
    
    √
    
    .bb , x:-moz-any-link, x:default
    
    X
    
    √
    
    X
    
    √(ff3.5及以下)
    
    X
    
    X
    
    @-moz-document url-prefix(){.bb{}}
    
    X
    
    X
    
    X
    
    √
    
    X
    
    X
    
    @media all and (min-width: 0px){.bb {}}
    
    X
    
    X
    
    X
    
    √
    
    √
    
    √
    
    \* +html .bb {}
    
    X
    
    √
    
    X
    
    X
    
    X
    
    X
    
    游览器内核
    
    Trident
    
    Trident
    
    Trident
    
    Gecko
    
    Presto
    
    WebKit
    
    （以上 .bb 可更换为其它样式名）
    

4.自动化插件

Autoprefixer是一款自动管理浏览器前缀的插件，它可以解析CSS文件并且添加浏览器前缀到CSS内容里，使用Can I Use（caniuse网站）的数据来决定哪些前缀是需要的。

把Autoprefixer添加到资源构建工具（例如Grunt）后，可以完全忘记有关CSS前缀的东西，只需按照最新的W3C规范来正常书写CSS即可。如果项目需要支持旧版浏览器，可修改browsers参数设置 。

```css
//我们编写的代码 
div { 
 transform: rotate(30deg); 
} 
 
// 自动补全的代码，具体补全哪些由要兼容的浏览器版本决定，可以自行设置 
div { 
 -ms-transform: rotate(30deg); 
 -webkit-transform: rotate(30deg); 
 -o-transform: rotate(30deg); 
 -moz-transform: rotate(30deg); 
 transform: rotate(30deg); 
}
```

目前webpack、gulp、grunt都有相应的插件，如果还没有使用，那就赶紧应用到我们的项目中吧，别再让CSS兼容性浪费你的时间！

### 14.掌握一套完整的响应式布局方案

比较常用的布局方式有float,position,display,table,flex,grid等。

#### 全屏布局相关方案的兼容性、性能和自适应一览表：

![](https://p3-juejin.byteimg.com/tos-cn-i-k3u1fbpfcp/dc30fc73e77f46aabf03baf33c5c71d0~tplv-k3u1fbpfcp-jj-mark:3024:0:0:0:q75.awebp)

实际项目使用中一般是根据具体场景去选择相应的布局方式。

附两张CSS知识图谱(建议收藏)：

![](https://p3-juejin.byteimg.com/tos-cn-i-k3u1fbpfcp/1d2a57e8944a437dae8ead803b73218b~tplv-k3u1fbpfcp-jj-mark:3024:0:0:0:q75.awebp)

![](https://p3-juejin.byteimg.com/tos-cn-i-k3u1fbpfcp/b6b28ec9e7a24c7c90a55e6429fdc016~tplv-k3u1fbpfcp-jj-mark:3024:0:0:0:q75.awebp)

![](https://p3-juejin.byteimg.com/tos-cn-i-k3u1fbpfcp/c30684fe4ca44e29b9a39210f7d3e596~tplv-k3u1fbpfcp-jj-mark:3024:0:0:0:q75.awebp)

注：部分内容来源于网络，仅供参考与学习，有遗漏或者错误的地方欢迎指出或者讨论！

---

