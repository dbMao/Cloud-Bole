## Q031

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: 主题域, 数仓规划, 分层设计

### question

如果你要给一个新业务规划数仓主题域，你会如何划分，而不是简单按源系统拆表？

### answer_points

* 先围绕核心业务过程和分析目标识别主题域
* 兼顾数据复用、口径统一和后续扩展性
* 主题域划分不能完全等同于源系统边界
* 需要让主题域与分层设计和指标体系相互支撑

### follow_up

* 为什么直接照搬源系统边界容易造成分析割裂？
* 用户域和订单域之间常见的交叉点有哪些？

## Q032

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: 粒度设计, 事实表, 指标计算

### question

在设计事实表时，为什么先明确业务过程和粒度，比先堆字段更重要？

### answer_points

* 业务过程决定事实表到底在描述什么事件
* 粒度不明确会导致指标重复计算或难以汇总
* 粒度清晰后才能判断维度键和度量字段是否合理
* 先定粒度可以避免后续模型频繁返工

### follow_up

* 订单级和订单明细级事实表的使用差别是什么？
* 一张事实表能否同时承载多个不同粒度？

## Q033

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: 宽表设计, 维度建模, 模型取舍

### question

什么时候应该优先做宽表，什么时候应该坚持维度建模而不是一味加字段？

### answer_points

* 高频分析、稳定口径和明确消费场景适合宽表
* 复用性强、变化复杂的场景更适合保持模型层次
* 宽表过大可能带来维护成本和性能问题
* 设计时要平衡查询便利性与模型可治理性

### follow_up

* 为什么有些团队最后会出现“超级宽表”失控问题？
* 宽表和 DWS 层之间应如何分工？

## Q034

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: 指标口径, 时间口径, 统一定义

### question

如果一个“新增用户数”指标在不同报表里不一致，你会先从哪些维度去检查口径差异？

### answer_points

* 先看时间范围和统计时间字段是否一致
* 检查去重规则和用户定义是否一致
* 确认是否过滤了测试用户、注销用户或异常数据
* 比较口径文档和实际 SQL 实现是否存在偏差

### follow_up

* 为什么同名指标常常因为时间口径不同而结果不一样？
* 口径一致后仍然差异明显时，你会继续查什么？

## Q035

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: 拉链表, SCD, 维度变化

### question

对于用户等级、所属城市这类会变化的维度属性，你会如何判断是否需要做拉链表？

### answer_points

* 先判断历史分析是否依赖“当时属性”
* 关注属性变化频率和业务使用场景
* 若历史口径会受当前值污染，通常应考虑拉链
* 还要平衡存储成本和维护复杂度

### follow_up

* 哪类属性变化通常没必要完整保留历史？
* 拉链表最常见的数据质量风险是什么？

## Q036

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: 快照表, 周期性统计, 历史对比

### question

快照表和拉链表都能保留历史，你会如何理解两者适用场景的差异？

### answer_points

* 快照表偏向定期保留某个时间点的整体状态
* 拉链表偏向记录属性变化区间
* 快照表更直观，拉链表更节省部分重复存储
* 选择要看查询模式、变化频率和历史分析要求

### follow_up

* 为什么账户余额类场景常会考虑快照？
* 拉链表在按任意日期回溯时有什么优势？

## Q037

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: ETL, ELT, 平台能力

### question

如果你的目标平台计算能力很强，为什么很多团队会更倾向 ELT？但它又有什么前提条件？

### answer_points

* ELT 能减少外部转换环节，提升开发统一性
* 平台内转换更便于复用 SQL 和统一治理
* 前提是目标平台算力、存储和权限能力足够
* 也要关注临时表膨胀和中间数据管理成本

### follow_up

* 什么情况下 ETL 仍然更稳妥？
* ELT 模式会对数仓平台提出哪些治理要求？

## Q038

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: CDC, 幂等, 数据同步

### question

基于 CDC 构建增量链路时，为什么幂等设计非常重要？

### answer_points

* 增量链路可能遇到重复消费、重试和补数重放
* 没有幂等会导致重复写入或状态错乱
* 幂等设计需要结合主键、版本号或去重策略
* 它直接影响链路可回放和可恢复能力

### follow_up

* 什么情况下只靠时间戳做幂等并不可靠？
* 实时链路和离线补数对幂等要求有什么共同点？

## Q039

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: 离线链路, 实时链路, 技术选型

### question

你会如何向业务解释“不是所有指标都值得实时化”？

### answer_points

* 实时化会带来更高的开发、运维和稳定性成本
* 是否实时要看业务决策时效和收益
* 很多指标 T+1 已足够支持分析和经营
* 应优先把实时能力留给高时效、强反馈的场景

### follow_up

* 哪类指标最适合优先做实时？
* 实时链路上线前最应该确认什么？

## Q040

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: Kafka, 分区设计, 实时数仓

### question

Kafka topic 的分区设计为什么会影响实时数仓处理效果？

### answer_points

* 分区数影响并行消费能力和吞吐上限
* 分区策略会影响数据局部有序性和下游聚合方式
* 分区不合理可能导致热点或消费不均
* 设计时要结合 key、流量和下游算子特点

### follow_up

* 为什么并不是分区越多越好？
* 下游状态计算对分区策略有什么要求？

## Q041

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: Hive, Spark SQL, 引擎选择

### question

Hive SQL 和 Spark SQL 在离线数仓开发中各有什么常见适用点？

### answer_points

* Hive 适合传统批量离线和相对稳定的 SQL 开发
* Spark SQL 更适合复杂计算和大规模分布式处理
* 选择往往取决于平台资源、任务复杂度和运行效率
* 两者的核心仍是正确建模和合理 SQL 设计

### follow_up

* 为什么同样一段 SQL 在不同引擎上表现差异会很大？
* 引擎选择之外，哪些设计更能决定性能上限？

## Q042

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: Flink SQL, 实时计算, 状态处理

### question

Flink SQL 更适合解决哪类数仓场景问题？它和离线 SQL 最大的思维差别是什么？

### answer_points

* Flink SQL 适合低延迟持续计算和事件流处理
* 它需要考虑状态、窗口、延迟和乱序问题
* 离线 SQL 更偏一次性批量计算
* 实时场景中正确性和时效性往往需要一起权衡

### follow_up

* 为什么实时链路里“晚到数据”会成为重点问题？
* Flink SQL 场景中窗口设计会影响哪些业务结果？

## Q043

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: ClickHouse, Doris, StarRocks

### question

像 ClickHouse、Doris、StarRocks 这类分析型数据库在数仓体系里通常适合承担什么角色？

### answer_points

* 常用于高并发分析查询和看板加速
* 适合服务交互式查询、明细检索或高速聚合
* 它们往往与离线仓并存，而不是完全替代
* 选型时要看导入方式、查询模式和运维能力

### follow_up

* 为什么很多企业会做“离线仓 + 查询引擎”分层？
* 看板场景和深度离线建模场景对引擎诉求有什么不同？

## Q044

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: 列式存储, 压缩, 成本优化

### question

列式存储为什么通常更适合数仓？它对查询效率和存储成本各有什么帮助？

### answer_points

* 分析查询常只读取少量列，列存更利于列裁剪
* 同类数据聚在一起更容易压缩
* 扫描量下降会带来更好的查询性能
* 但写入模式和更新方式也要结合引擎特性考虑

### follow_up

* 为什么列式存储对宽表更友好？
* 在更新频繁的场景里，列存要注意什么？

## Q045

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: 分区设计, 分桶, 排序

### question

分区、分桶和排序这三类设计手段，各自通常解决什么问题？

### answer_points

* 分区主要解决数据裁剪和生命周期管理
* 分桶常用于优化 join 或并行处理
* 排序有助于范围查询、压缩或部分引擎的扫描效率
* 三者应结合数据分布和查询模式综合设计

### follow_up

* 为什么并不是所有表都需要分桶？
* 排序字段选择不当会带来什么副作用？

## Q046

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: Join优化, 大表关联, SQL性能

### question

在数仓 SQL 里，大表 join 大表时你会重点关注哪些问题？

### answer_points

* 关注 join 键分布是否均匀，避免严重倾斜
* 确认是否能先过滤或预聚合减少数据量
* 评估是否存在不必要字段或重复 join
* 兼顾执行性能和结果正确性，防止重复放大

### follow_up

* 为什么先聚合后 join 往往更划算？
* 如果 join 条件不是唯一键，最容易出现什么问题？

## Q047

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: 数据倾斜, 分布式计算, 调优

### question

什么是数据倾斜？它在数仓链路中常会表现出哪些问题？

### answer_points

* 数据倾斜是部分 key 或分区聚集了过多数据
* 它会导致某些任务远慢于其他任务
* 常见表现包括长尾任务、资源打满和作业失败
* 调优时要先定位倾斜位置和产生原因

### follow_up

* 为什么热点 key 容易导致 join 或聚合变慢？
* 数据倾斜和分区设计之间有什么关系？

## Q048

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: 小文件问题, 存储优化, 任务性能

### question

什么是小文件问题？为什么它在数仓里会影响效率？

### answer_points

* 小文件过多会增加元数据管理和任务调度开销
* 读写任务会在大量小文件上反复启动和切换
* 影响存储系统效率，也会拖慢查询和离线作业
* 需要从写入策略、合并机制和分区设计上治理

### follow_up

* 为什么实时写入场景更容易积累小文件？
* 小文件问题通常会在什么阶段最明显暴露？

## Q049

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: SQL优化, 分区裁剪, 查询设计

### question

在写数仓 SQL 时，为什么要尽量利用分区裁剪？

### answer_points

* 分区裁剪能显著减少扫描数据量
* 扫描范围缩小后计算资源和执行时间都会下降
* 它是离线和分析型查询中非常基础的优化手段
* 查询条件如果写得不合理，可能让裁剪失效

### follow_up

* 什么样的写法会导致分区裁剪效果变差？
* 分区裁剪和索引优化在数仓里各适合什么场景？

## Q050

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: 调度系统, 依赖管理, 生产稳定性

### question

数仓调度系统里为什么任务依赖关系比“定时运行”更重要？

### answer_points

* 数据任务往往存在上下游产出关系
* 只靠时间触发容易造成下游读到未准备好的数据
* 依赖关系有助于保障结果一致性和链路稳定性
* 复杂链路还需要配合失败重试和状态监控

### follow_up

* 为什么跨天依赖或跨层依赖更容易出问题？
* 任务依赖过深时通常会带来什么治理难点？

## Q051

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: 补数, 回溯, 幂等

### question

补数和回溯为什么是数仓开发里的高风险操作？设计时要注意什么？

### answer_points

* 补数可能影响已有结果和下游历史数据
* 回溯常涉及依赖链、口径一致性和资源压力
* 需要保证任务幂等和数据覆盖策略明确
* 操作前要确认时间范围、影响面和验证方式

### follow_up

* 为什么补数经常不是“重跑一下”这么简单？
* 下游如果已经消费旧结果，补数后要注意什么？

## Q052

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: 数据质量, 校验规则, 质量体系

### question

如果要为数仓表设计基础数据质量规则，你会优先考虑哪些类型的校验？

### answer_points

* 行数或分区是否按预期生成
* 主键或业务键是否存在重复
* 核心字段是否为空或超出合法范围
* 与上游或下游关键指标是否能对齐

### follow_up

* 为什么质量规则不能只盯空值和重复？
* 质量规则设计过多会带来什么问题？

## Q053

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: 一致性校验, 对账, 数据可信度

### question

数据一致性校验和完整性校验有什么不同？在数仓里为什么两者都重要？

### answer_points

* 完整性更关注数据有没有丢、有无缺口
* 一致性更关注不同系统或不同层结果是否对齐
* 两者分别对应“有没有”和“对不对”两个问题
* 只有同时覆盖，数据可信度才更高

### follow_up

* 为什么行数对得上也不代表结果一致？
* 一致性校验通常应优先覆盖哪些指标？

## Q054

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: 元数据, 数据字典, 数据治理

### question

元数据和数据字典在数仓治理里分别有什么价值？

### answer_points

* 元数据描述表、字段、任务、依赖等结构信息
* 数据字典帮助业务和开发理解字段含义与口径
* 两者能降低理解成本并提升协作效率
* 缺少这些基础治理会导致模型难维护、口径易混乱

### follow_up

* 为什么字段注释不完整会影响跨团队协作？
* 元数据平台通常能为血缘分析提供什么帮助？

## Q055

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: 数据血缘, 影响分析, 治理平台

### question

数据血缘为什么对数仓治理很重要？它能解决哪些日常问题？

### answer_points

* 血缘能说明一个字段或表从哪里来、影响到哪里去
* 它有助于改表前做影响评估
* 也有助于事故定位、指标追溯和任务治理
* 血缘不完整时，改动风险会显著增加

### follow_up

* 为什么血缘断裂会让补数和改口径更危险？
* 字段级血缘和表级血缘在使用上有什么差别？

## Q056

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: 数据安全, 权限控制, 脱敏

### question

在数仓场景中，为什么“谁都能查全量明细”通常是不可接受的？

### answer_points

* 明细数据可能包含敏感信息和高价值业务信息
* 权限过宽会放大误用、泄露和越权风险
* 数仓权限应按角色、数据级别和使用场景控制
* 对敏感字段还要考虑脱敏、审计和导出限制

### follow_up

* 为什么分析师和研发通常不需要同样的数据权限？
* 敏感字段脱敏后还要保留哪些控制？

## Q057

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: 成本优化, 存储优化, 数仓治理

### question

你会从哪些方面去理解数仓成本优化，而不是只盯着“减少机器资源”？

### answer_points

* 成本包括存储、计算、调度和运维复杂度
* 需要结合冷热分层、表设计、任务频率和数据保留策略
* 低价值任务和重复口径也是隐性成本来源
* 成本优化不能牺牲关键链路稳定性和数据可信度

### follow_up

* 为什么重复建表和重复算指标会推高成本？
* 哪些表最适合优先做生命周期治理？

## Q058

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: 数据服务, 指标服务, 消费层

### question

为什么很多企业会建设数据服务层，而不是让所有人都直接查底层数仓表？

### answer_points

* 数据服务能统一口径和访问入口
* 它降低了业务方直接操作底层模型的复杂度
* 有助于权限控制、缓存优化和服务治理
* 还能减少重复开发和“人手一份 SQL”的问题

### follow_up

* 数据服务如果没有口径治理，最容易变成什么？
* 什么场景更适合做 API 化的数据服务？

## Q059

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: 实时数仓, 近实时, SLA

### question

实时数仓里常说的“时效性要求”为什么必须和“数据一致性要求”一起讨论？

### answer_points

* 时效越高，通常越容易遇到乱序、迟到和补偿问题
* 一致性要求会影响链路设计和输出口径
* 不同场景对分钟级、秒级和最终一致的容忍度不同
* 要先明确业务 SLA，再决定技术实现方式

### follow_up

* 看板类场景和财务类场景对一致性的要求有什么不同？
* 为什么不能脱离业务需求谈实时？

## Q060

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: 实时离线一致性, 口径管理, 数仓架构

### question

离线和实时链路同时存在时，为什么经常会出现口径不一致？你会关注哪些根因？

### answer_points

* 两条链路可能使用了不同的数据源或处理规则
* 时间窗口、去重逻辑和迟到数据处理方式可能不同
* 指标定义未统一沉淀时很容易各算各的
* 需要在设计阶段明确主口径和校验机制

### follow_up

* 为什么同一个指标在实时和离线中允许一定差异时要先说清楚？
* 哪些场景最适合建立实时离线对账？

## Q061

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: 标签体系, 用户画像, 数据服务

### question

用户标签体系和普通业务明细表相比，设计上需要额外考虑哪些问题？

### answer_points

* 标签需要关注更新频率、版本和使用场景
* 标签定义要明确口径和可解释性
* 标签通常会被多个下游复用，稳定性要求更高
* 还要考虑权限、敏感性和生命周期管理

### follow_up

* 为什么标签体系容易出现同义标签重复建设？
* 静态标签和动态标签在更新策略上有什么差异？

## Q062

* role: data_warehouse
* category: technical
* difficulty: medium
* tags: Schema演进, 字段兼容, 链路稳定

### question

上游表结构变更为什么经常会影响数仓链路稳定性？你会如何理解 schema 演进的治理需求？

### answer_points

* 字段新增、删除、改名或类型变化都可能影响任务
* 链路越长、依赖越多，结构变化的影响面越大
* 需要变更通知、兼容策略和自动检测机制
* 结构治理应结合血缘和影响分析一起做

### follow_up

* 哪类字段变更最容易引发静默错误？
* 为什么 schema 变更治理不能只靠人工通知？
