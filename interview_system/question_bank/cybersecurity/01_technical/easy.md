## Q001

* role: cybersecurity
* category: technical
* difficulty: easy
* tags: 安全基础, CIA, 安全目标

### question

你如何理解信息安全中的 CIA 三元组？在企业系统中各自对应哪些常见控制措施？

### answer_points

* CIA 分别对应机密性、完整性、可用性
* 机密性常见控制包括访问控制、加密、脱敏
* 完整性常见控制包括校验、签名、审计、变更控制
* 可用性常见控制包括冗余、备份、限流、容灾

### follow_up

* 如果业务必须在机密性和可用性之间做取舍，你会怎么判断？
* 在日志系统里，完整性为什么尤其重要？

## Q002

* role: cybersecurity
* category: technical
* difficulty: easy
* tags: 身份认证, 授权, 鉴权

### question

身份认证、授权和鉴权分别是什么意思？它们在系统访问控制中各起什么作用？

### answer_points

* 身份认证回答“你是谁”
* 授权回答“你可以做什么”
* 鉴权是系统在请求发生时校验权限是否成立
* 三者需要串联，不能只做登录不做后续权限校验

### follow_up

* 为什么很多越权问题出现在“登录成功之后”？
* 接口层和前端页面层的鉴权重点有什么不同？

## Q003

* role: cybersecurity
* category: technical
* difficulty: easy
* tags: MFA, 账号安全, 身份认证

### question

多因素认证为什么能提升账号安全？它主要解决什么问题？

### answer_points

* MFA 要求两个及以上不同类型的认证因子
* 它降低了单一密码泄露后的账号失守风险
* 重点应对撞库、弱口令、钓鱼后密码泄露等场景
* 仍要结合设备信任、风控、异常登录监测一起使用

### follow_up

* 如果员工反映 MFA 影响效率，你会怎么平衡？
* 哪些高风险账号最应该优先启用 MFA？

## Q004

* role: cybersecurity
* category: technical
* difficulty: easy
* tags: SSO, 企业认证, 身份体系

### question

什么是单点登录 SSO？它给企业带来哪些好处和风险？

### answer_points

* SSO 让用户一次认证后访问多个系统
* 好处包括提升体验、减少密码散落、便于统一账号管理
* 风险在于身份源一旦失守，影响范围会扩大
* 需要配合 MFA、权限隔离、会话管理和高可用设计

### follow_up

* 如果 SSO 服务异常，企业应如何降低业务影响？
* 为什么 SSO 上线后不能忽视子系统自己的授权设计？

## Q005

* role: cybersecurity
* category: technical
* difficulty: easy
* tags: RBAC, 权限模型, 访问控制

### question

什么是 RBAC？它适合解决哪类权限管理问题？

### answer_points

* RBAC 是基于角色的访问控制
* 它通过“用户-角色-权限”的关系降低授权复杂度
* 适合岗位职责较稳定、权限边界相对清晰的场景
* 角色设计过粗或过细都会带来治理问题

### follow_up

* 如果一个人兼任多个岗位，RBAC 怎么处理更合理？
* RBAC 在动态审批场景里容易遇到什么局限？

## Q006

* role: cybersecurity
* category: technical
* difficulty: easy
* tags: ABAC, 权限模型, 访问控制

### question

什么是 ABAC？和 RBAC 相比，它的核心区别是什么？

### answer_points

* ABAC 是基于属性的访问控制
* 它会综合用户、资源、环境、动作等属性做决策
* 相比 RBAC 更灵活，更适合动态条件复杂的场景
* 但策略设计、解释性和治理成本通常更高

### follow_up

* 什么场景下 ABAC 会比 RBAC 更有优势？
* 如果策略过多，ABAC 最大的运维难点是什么？

## Q007

* role: cybersecurity
* category: technical
* difficulty: easy
* tags: 最小权限, 权限治理, 内控

### question

你如何理解“最小权限原则”？它为什么是安全设计中的基础原则？

### answer_points

* 最小权限强调只授予完成工作所必需的最低权限
* 它可以降低误操作、越权和账号失陷后的影响面
* 需要覆盖人、服务账号、接口密钥和系统组件
* 权限应定期复核，避免历史权限长期累积

### follow_up

* 为什么服务账号也要严格执行最小权限？
* 你会如何发现系统里权限“越积越多”的问题？

## Q008

* role: cybersecurity
* category: technical
* difficulty: easy
* tags: 零信任, 网络安全, 访问控制

### question

什么是零信任安全理念？它和传统“内网默认可信”有什么不同？

### answer_points

* 零信任强调默认不信任任何用户、设备或网络位置
* 访问控制应基于身份、设备状态、上下文持续验证
* 它弱化“进了内网就安全”的假设
* 需要和最小权限、细粒度授权、持续监测配合

### follow_up

* 零信任是不是等于取消内外网边界？
* 企业推进零信任时最常见的落地阻力是什么？

## Q009

* role: cybersecurity
* category: technical
* difficulty: easy
* tags: 纵深防御, 安全架构, 防御策略

### question

什么叫纵深防御？为什么企业不能依赖单一安全设备或单一控制点？

### answer_points

* 纵深防御强调多层控制协同而不是单点依赖
* 单一控制可能被绕过、失效或误配置
* 多层控制可在预防、检测、响应环节形成互补
* 常见层次包括身份、终端、网络、应用、数据和审计

### follow_up

* 纵深防御和零信任之间是什么关系？
* 如果预算有限，你会优先补哪一层？

## Q010

* role: cybersecurity
* category: technical
* difficulty: easy
* tags: 密码学, 对称加密, 非对称加密

### question

对称加密和非对称加密的主要区别是什么？各自通常用在什么地方？

### answer_points

* 对称加密加解密使用同一密钥，速度快
* 非对称加密使用公钥和私钥，便于密钥分发
* 对称加密常用于大量数据传输或存储加密
* 非对称加密常用于密钥交换、数字签名、证书体系

### follow_up

* 为什么 HTTPS 不会只使用非对称加密来传输全部数据？
* 如果对称密钥管理不善，会带来什么风险？

## Q011

* role: cybersecurity
* category: technical
* difficulty: easy
* tags: 哈希, 完整性, 密码学

### question

哈希算法在安全领域常用于什么场景？它和加密有什么本质区别？

### answer_points

* 哈希主要用于完整性校验、密码摘要存储、指纹计算
* 哈希是单向过程，不是为“还原原文”设计
* 加密强调可逆，目的是保护内容机密性
* 选型时要避免使用已被广泛认为不安全的弱算法

### follow_up

* 为什么密码存储不能只做简单哈希？
* 文件完整性校验场景中，哈希值如何使用更合适？

## Q012

* role: cybersecurity
* category: technical
* difficulty: easy
* tags: 数字签名, 完整性, 不可否认性

### question

什么是数字签名？它主要解决哪几个安全目标？

### answer_points

* 数字签名通常由发送方使用私钥生成
* 接收方可用对应公钥验证签名是否有效
* 它主要保障完整性、身份真实性和一定程度的不可否认性
* 数字签名不等于数据加密，二者目标不同

### follow_up

* 数字签名为什么不能直接替代访问控制？
* 如果私钥泄露，数字签名体系会面临什么问题？

## Q013

* role: cybersecurity
* category: technical
* difficulty: easy
* tags: PKI, 证书, CA

### question

证书体系和 CA 的作用是什么？浏览器为什么要信任某些根证书？

### answer_points

* 证书用于把公钥和主体身份绑定起来
* CA 负责签发和校验证书链的可信性
* 根证书是浏览器或系统预置信任的信任锚点
* 证书链异常、过期或域名不匹配都会破坏信任

### follow_up

* 为什么企业内部私有 CA 也需要严格管理？
* 证书吊销在实际运维中为什么容易被忽视？

## Q014

* role: cybersecurity
* category: technical
* difficulty: easy
* tags: TLS, HTTPS, 传输安全

### question

TLS 的核心作用是什么？为什么企业系统普遍要求使用 HTTPS 而不是明文 HTTP？

### answer_points

* TLS 用于保护传输链路上的机密性和完整性
* HTTPS 能降低窃听、篡改和中间人风险
* 它还能为证书校验提供基础，帮助确认服务身份
* 仅启用 HTTPS 不代表应用层风险自动消失

### follow_up

* 如果页面使用 HTTPS，但资源仍混用 HTTP，会有什么隐患？
* 内部系统是否也应该尽量使用 HTTPS？

## Q015

* role: cybersecurity
* category: technical
* difficulty: easy
* tags: 证书校验, HTTPS, 浏览器安全

### question

浏览器在建立 HTTPS 连接时，通常会检查证书的哪些关键点？

### answer_points

* 检查证书是否由受信任链签发
* 检查证书是否在有效期内
* 检查访问域名是否与证书主体匹配
* 检查证书是否被吊销或存在明显异常

### follow_up

* 如果企业员工习惯点掉证书告警，会带来什么问题？
* 自签名证书在哪些场景可以接受，哪些场景不建议？

## Q016

* role: cybersecurity
* category: technical
* difficulty: easy
* tags: SQL注入, Web安全, 输入校验

### question

你如何向非安全背景同事解释 SQL 注入的风险原理？防御时应抓哪些关键点？

### answer_points

* 本质是把不可信输入混入数据库查询逻辑
* 风险包括数据泄露、篡改、越权查询和业务破坏
* 防御重点是参数化查询、输入校验和最小数据库权限
* 还应做好日志审计、错误信息收敛和安全测试

### follow_up

* 只做前端输入限制为什么不够？
* 数据库账号权限过大时会放大什么问题？

## Q017

* role: cybersecurity
* category: technical
* difficulty: easy
* tags: XSS, Web安全, 输出编码

### question

XSS 风险的核心问题是什么？企业系统通常应该从哪些方向降低这类风险？

### answer_points

* 核心是把不可信内容当作浏览器可执行内容处理
* 风险包括会话劫持、页面篡改和用户欺骗
* 防御重点是输出编码、输入校验、内容安全策略
* 富文本、评论区和后台配置项是常见高风险区域

### follow_up

* 为什么“过滤关键词”通常不是可靠的 XSS 防线？
* XSS 和会话安全之间有什么关系？

## Q018

* role: cybersecurity
* category: technical
* difficulty: easy
* tags: CSRF, 会话安全, Web安全

### question

CSRF 是什么类型的风险？它为什么常出现在“用户已经登录”的情况下？

### answer_points

* CSRF 利用的是浏览器自动携带身份信息的特性
* 用户已登录时，请求可能带上有效 Cookie 或会话信息
* 风险在于诱导用户在不知情情况下发起敏感操作
* 防御重点包括 CSRF Token、SameSite、二次确认和最小权限

### follow_up

* 哪些操作最适合加二次确认机制？
* 只依赖 Referer 校验为什么不稳妥？

## Q019

* role: cybersecurity
* category: technical
* difficulty: easy
* tags: SSRF, 云安全, 服务访问

### question

什么是 SSRF 风险？为什么它在云环境和内部服务场景里经常被重点关注？

### answer_points

* SSRF 是服务端被诱导去访问攻击者指定资源的风险
* 它可能让外部请求借助服务端访问内部网络或元数据服务
* 风险与服务端网络位置、权限和信任关系密切相关
* 防御重点包括出站限制、白名单、协议限制和敏感地址隔离

### follow_up

* 为什么内部网段或云元数据地址通常需要重点限制？
* 哪类“抓取外部 URL”功能容易引入 SSRF 风险？

## Q020

* role: cybersecurity
* category: technical
* difficulty: easy
* tags: 文件上传, Web安全, 内容校验

### question

文件上传功能为什么是常见安全风险点？你会关注哪些基本控制？

### answer_points

* 文件上传会引入内容类型、存储位置、执行权限等风险
* 需要校验扩展名、MIME、文件头和大小限制
* 上传目录应与应用执行路径隔离，避免直接执行
* 还应结合病毒扫描、访问控制和下载鉴权

### follow_up

* 为什么只校验文件后缀名不够？
* 上传后是否应该保留原始文件名，为什么？

## Q021

* role: cybersecurity
* category: technical
* difficulty: easy
* tags: 越权, 接口安全, 访问控制

### question

你如何理解“越权访问”？它和“未登录访问”是同一类问题吗？

### answer_points

* 越权是指用户访问了本不应访问的资源或操作
* 它既可能发生在未登录场景，也常见于已登录场景
* 常见形式包括水平越权和垂直越权
* 防御关键是服务端按资源和动作做真实权限校验

### follow_up

* 为什么很多系统“菜单看不到”但接口仍能越权？
* 水平越权和垂直越权的区别是什么？

## Q022

* role: cybersecurity
* category: technical
* difficulty: easy
* tags: 防火墙, WAF, 边界安全

### question

传统防火墙和 WAF 分别解决什么问题？它们的关注层面有什么不同？

### answer_points

* 传统防火墙主要关注网络层和传输层访问控制
* WAF 主要关注 HTTP/HTTPS 等应用层访问和规则防护
* 两者并非替代关系，而是边界防御中的不同层次
* 应结合业务架构和告警策略共同使用

### follow_up

* 为什么部署了防火墙也不能说明 Web 风险就解决了？
* WAF 规则很多时，误报为什么会成为运营问题？

## Q023

* role: cybersecurity
* category: technical
* difficulty: easy
* tags: IDS, IPS, 检测防护

### question

IDS 和 IPS 的核心区别是什么？企业使用时各自常见的定位是什么？

### answer_points

* IDS 更偏检测和告警，IPS 更偏阻断和防护
* IDS 通常用于发现可疑行为并辅助研判
* IPS 适合在风险较明确时做自动化拦截
* 阻断能力越强，对误报控制要求越高

### follow_up

* 为什么很多企业会先做检测再逐步引入自动阻断？
* 如果 IPS 误拦业务流量，你会优先看什么？

## Q024

* role: cybersecurity
* category: technical
* difficulty: easy
* tags: EDR, 终端安全, 威胁检测

### question

EDR 在企业安全体系中通常承担什么职责？它和传统杀毒软件有什么差异？

### answer_points

* EDR 更关注终端行为监测、关联分析和响应能力
* 传统杀毒偏静态特征匹配，EDR 更强调行为上下文
* EDR 常用于发现异常进程、外联、持久化和横向迹象
* 它需要配合告警研判和响应流程才能真正发挥价值

### follow_up

* 如果 EDR 告警很多，你会如何做优先级处理？
* 为什么 EDR 不是“装上就万事大吉”的产品？

## Q025

* role: cybersecurity
* category: technical
* difficulty: easy
* tags: 漏洞管理, 风险治理, 安全运营

### question

漏洞管理为什么不能等同于“扫出漏洞然后发邮件”？

### answer_points

* 漏洞管理是发现、验证、分级、整改、复测、闭环的完整流程
* 风险判断要结合资产重要性、暴露面和利用可能性
* 仅有扫描结果不代表问题已经被真正解决
* 需要责任归属、时限要求和复盘机制支撑

### follow_up

* 哪些漏洞不适合只看 CVSS 分值来决定优先级？
* 如果业务方迟迟不整改，安全侧还应做什么？

## Q026

* role: cybersecurity
* category: technical
* difficulty: easy
* tags: 补丁管理, 漏洞修复, 变更管理

### question

为什么补丁管理在企业安全中非常重要？它和普通系统升级有什么不同关注点？

### answer_points

* 补丁管理直接影响已知漏洞暴露时间窗口
* 安全补丁更强调风险压降和修复时效
* 需要兼顾测试验证、业务影响和回滚准备
* 高风险资产通常要有更严格的补丁时限要求

### follow_up

* 为什么很多高危漏洞并不是马上就能全量打补丁？
* 如果暂时不能打补丁，有哪些缓解思路？

## Q027

* role: cybersecurity
* category: technical
* difficulty: easy
* tags: 安全日志, 审计, 告警分析

### question

一条对安全分析有价值的日志，通常至少应该包含哪些关键信息？

### answer_points

* 需要能说明谁在什么时间做了什么事情
* 常见字段包括账号、源地址、目标对象、操作结果
* 还应尽量保留时间精度、请求标识和设备或主机信息
* 日志缺字段会直接影响审计、关联分析和事件追查

### follow_up

* 为什么时间同步对日志分析很重要？
* 你会如何处理“日志太多看不过来”的问题？

## Q028

* role: cybersecurity
* category: technical
* difficulty: easy
* tags: 备份恢复, 数据安全, 勒索防护

### question

为什么备份恢复能力本身也是安全能力的一部分？评估备份有效性时你会关注什么？

### answer_points

* 备份是应对误删、系统故障和勒索破坏的重要底线
* 仅有备份文件不代表具备真实恢复能力
* 需要关注备份完整性、恢复时效、隔离性和定期演练
* 关键数据还要考虑版本保留和恢复优先级

### follow_up

* 为什么“定期演练恢复”比“已经做了备份”更重要？
* 如果备份与生产环境没有隔离，会带来什么风险？
