## Q001

* role: data_warehouse
* category: technical
* difficulty: easy
* tags: 数据仓库基础, 核心概念, 分析型系统

### question

你如何理解数据仓库？它和普通业务数据库在目标上有什么不同？

### answer_points

* 数据仓库主要服务于分析、决策和报表
* 更强调统一口径、历史沉淀和主题组织
* 普通业务数据库更偏交易处理和实时写入
* 两者在建模方式、查询类型和性能目标上不同

### follow_up

* 为什么数据仓库通常会保留历史数据？
* 数据仓库是否适合直接承载高并发交易写入？

## Q002

* role: data_warehouse
* category: technical
* difficulty: easy
* tags: OLTP, OLAP, 数据平台

### question

OLTP 和 OLAP 的主要区别是什么？

### answer_points

* OLTP 以高并发事务处理为主
* OLAP 以复杂分析和聚合查询为主
* OLTP 更关注写入一致性和响应时间
* OLAP 更关注批量读取、汇总和查询效率

### follow_up

* 为什么面向分析的模型通常不直接照搬业务库表结构？
* 报表系统为什么更适合跑在 OLAP 环境上？

## Q003

* role: data_warehouse
* category: technical
* difficulty: easy
* tags: 数据湖, 数据仓库, Lakehouse

### question

数据湖、数据仓库和 Lakehouse 分别是什么？它们之间是什么关系？

### answer_points

* 数据湖强调低成本存储原始多样化数据
* 数据仓库强调面向分析的建模、分层和口径管理
* Lakehouse 试图结合湖的灵活性和仓的治理能力
* 三者不是完全替代关系，要看场景和治理能力

### follow_up

* 什么场景更适合优先建设数据仓库而不是数据湖？
* Lakehouse 落地时最依赖哪类治理能力？

## Q004

* role: data_warehouse
* category: technical
* difficulty: easy
* tags: 数仓分层, ODS, 建设规范

### question

ODS 层通常承担什么职责？为什么很多企业数仓都会保留 ODS？

### answer_points

* ODS 主要承接上游原始数据或接近原始的数据
* 它便于回溯、重跑和问题定位
* ODS 一般尽量少做复杂业务加工
* 它是后续清洗、建模和核对的重要缓冲层

### follow_up

* ODS 层是否适合直接给业务报表使用？
* ODS 层保留原始字段有什么价值？

## Q005

* role: data_warehouse
* category: technical
* difficulty: easy
* tags: DWD, 明细层, 分层设计

### question

DWD 层通常是做什么的？它和 ODS 层的区别是什么？

### answer_points

* DWD 层主要承接经过清洗和标准化的明细数据
* 它会统一业务口径和核心字段含义
* ODS 更贴近源数据，DWD 更贴近分析使用
* DWD 是后续宽表、指标和汇总层的重要基础

### follow_up

* 为什么很多团队会强调 DWD 的“可复用性”？
* DWD 层是否应该包含过多面向报表的临时字段？

## Q006

* role: data_warehouse
* category: technical
* difficulty: easy
* tags: DWS, 汇总层, 指标口径

### question

DWS 层和 DWD 层相比，最核心的差别是什么？

### answer_points

* DWS 更偏主题汇总和公共统计口径沉淀
* DWD 更偏标准明细数据承接
* DWS 常用于构建公共指标和分析宽表
* DWS 需要在复用性和场景性之间保持平衡

### follow_up

* DWS 层为什么容易出现“重复造指标”的问题？
* 什么情况下 DWS 设计过宽会成为负担？

## Q007

* role: data_warehouse
* category: technical
* difficulty: easy
* tags: ADS, 应用层, 报表服务

### question

ADS 层通常给谁用？它和上层业务报表之间是什么关系？

### answer_points

* ADS 面向具体应用、看板、报表和专题分析
* 它通常更贴近最终消费场景
* ADS 会基于公共层做定制化加工
* ADS 不应反过来污染公共口径设计

### follow_up

* 为什么 ADS 层容易出现字段命名混乱问题？
* 公共口径和场景化口径冲突时应如何处理？

## Q008

* role: data_warehouse
* category: technical
* difficulty: easy
* tags: DIM, 维度表, 建模基础

### question

维度表通常用来描述什么信息？它在数仓分析中有什么作用？

### answer_points

* 维度表主要描述分析对象的属性信息
* 它帮助事实数据从数值走向可解释的业务语义
* 常见维度有用户、商品、时间、地区等
* 维度表便于筛选、分组、钻取和统一口径

### follow_up

* 为什么维度表的字段稳定性通常比事实表更重要？
* 时间维度为什么经常单独建设？

## Q009

* role: data_warehouse
* category: technical
* difficulty: easy
* tags: 事实表, 指标, 业务事件

### question

什么是事实表？事实表和维度表在数仓里怎么配合？

### answer_points

* 事实表记录业务事件、度量值和关联键
* 它通常围绕某个分析过程或业务动作设计
* 事实表通过维度键与维度表关联
* 两者配合后可以形成可分析、可解释的数据模型

### follow_up

* 一个事实表中为什么往往会有多个维度键？
* 什么样的数据不适合直接放进维度表？

## Q010

* role: data_warehouse
* category: technical
* difficulty: easy
* tags: 星型模型, 建模方法, 维度建模

### question

什么是星型模型？它为什么在数仓中很常见？

### answer_points

* 星型模型通常由一张事实表连接多张维度表组成
* 结构清晰，易于理解和分析
* 对报表开发和查询性能通常更友好
* 它适合围绕明确业务过程做主题建模

### follow_up

* 星型模型和业务数据库的范式化设计有什么差异？
* 星型模型在哪些场景下会显得不够灵活？

## Q011

* role: data_warehouse
* category: technical
* difficulty: easy
* tags: 雪花模型, 维度建模, 结构设计

### question

雪花模型和星型模型相比，主要差别是什么？

### answer_points

* 雪花模型会进一步拆分维度层级
* 星型模型通常更扁平，查询更直接
* 雪花模型更规范，但 join 可能更多
* 实际选择要看数据复用、维护成本和查询需求

### follow_up

* 为什么很多企业更偏向先落星型模型？
* 雪花模型在什么情况下更有优势？

## Q012

* role: data_warehouse
* category: technical
* difficulty: easy
* tags: 粒度设计, 建模基础, 指标口径

### question

数仓建模里为什么要先明确“粒度”？

### answer_points

* 粒度决定一行数据代表什么业务对象或事件
* 粒度不清容易导致重复计算或口径混乱
* 它直接影响事实表设计和指标定义
* 先定粒度有助于后续字段和维度选择

### follow_up

* 为什么粒度设计错误会影响后续很多层表？
* 明细粒度和汇总粒度的适用场景有什么不同？

## Q013

* role: data_warehouse
* category: technical
* difficulty: easy
* tags: 宽表设计, 报表, 数据建模

### question

什么是宽表？宽表在数仓里通常解决什么问题？

### answer_points

* 宽表把多个分析常用字段聚合到一张表中
* 它可以减少频繁 join，提高查询便利性
* 宽表适合面向高频分析或报表场景
* 但字段过多也可能带来冗余和维护压力

### follow_up

* 为什么宽表不适合无节制扩张？
* 宽表和公共汇总层之间是什么关系？

## Q014

* role: data_warehouse
* category: technical
* difficulty: easy
* tags: 指标口径, 指标体系, 统一定义

### question

为什么数仓建设里要强调指标口径统一？

### answer_points

* 同一指标口径不统一会导致不同报表结论冲突
* 指标口径关系到业务决策可信度
* 统一口径需要明确时间范围、过滤条件和计算规则
* 指标应尽量沉淀在公共层而不是各算各的

### follow_up

* 指标名称相同但结果不同，常见原因有哪些？
* 谁应该参与指标口径的确认？

## Q015

* role: data_warehouse
* category: technical
* difficulty: easy
* tags: 全量表, 增量表, 数据同步

### question

全量表和增量表的区别是什么？各自适合什么场景？

### answer_points

* 全量表每次保留或重算完整数据快照
* 增量表只处理新增或变化的数据
* 全量表逻辑直观但资源成本更高
* 增量表效率高，但设计和补数更复杂

### follow_up

* 为什么增量链路通常更依赖稳定的变更标识？
* 什么场景下全量重刷反而更合适？

## Q016

* role: data_warehouse
* category: technical
* difficulty: easy
* tags: 快照表, 历史数据, 维度设计

### question

什么是快照表？它通常用来保存哪类信息？

### answer_points

* 快照表用于保留某个时间点的数据状态
* 它常用于历史分析、趋势对比和口径回溯
* 快照可以按天、按月或按批次保留
* 设计时要平衡历史价值和存储成本

### follow_up

* 快照表和实时状态表最大的使用差异是什么？
* 什么情况下不适合做高频快照？

## Q017

* role: data_warehouse
* category: technical
* difficulty: easy
* tags: 拉链表, SCD, 维度历史

### question

什么是拉链表？它主要解决什么问题？

### answer_points

* 拉链表用于记录维度属性随时间变化的历史
* 它能支持按时间点还原状态
* 常见字段包括生效时间、失效时间和当前标记
* 它适合处理需要保留历史变化的维度信息

### follow_up

* 为什么用户等级这类字段常适合做拉链？
* 拉链表和普通快照表有什么区别？

## Q018

* role: data_warehouse
* category: technical
* difficulty: easy
* tags: SCD, 缓慢变化维, 历史管理

### question

你如何理解缓慢变化维 SCD？为什么维度变化处理对数仓很重要？

### answer_points

* SCD 关注维度属性变化如何保留和使用历史
* 不同处理方式会影响历史分析结果
* 若处理不当，历史报表可能被当前属性污染
* 它是维度建模和口径稳定的重要部分

### follow_up

* 哪类维度字段最需要关注变化历史？
* 为什么不是所有维度字段都要完整保留历史？

## Q019

* role: data_warehouse
* category: technical
* difficulty: easy
* tags: 业务主键, 代理键, 维度设计

### question

业务主键和代理键分别是什么？为什么维度表里常会引入代理键？

### answer_points

* 业务主键来自源系统业务字段
* 代理键通常是数仓内部生成的稳定标识
* 代理键有助于维度历史管理和多源统一
* 两者要清晰分工，避免混用带来口径问题

### follow_up

* 为什么直接把业务主键当唯一关联键有时会有风险？
* 代理键在拉链表中有什么价值？

## Q020

* role: data_warehouse
* category: technical
* difficulty: easy
* tags: ETL, ELT, 数据处理

### question

ETL 和 ELT 的主要区别是什么？

### answer_points

* ETL 先抽取再转换最后加载
* ELT 先加载到目标平台，再在平台内完成转换
* ELT 更依赖目标计算引擎能力
* 实际选择要看平台特性、成本和链路复杂度

### follow_up

* 现代云数仓环境中为什么 ELT 更常见？
* ETL 在什么场景下仍然很适合？

## Q021

* role: data_warehouse
* category: technical
* difficulty: easy
* tags: 离线数仓, 实时数仓, 链路认知

### question

离线数仓和实时数仓的主要差别是什么？

### answer_points

* 离线数仓通常按批次处理，强调稳定和全量分析
* 实时数仓强调低延迟和持续更新
* 两者在时效、成本和复杂度上取舍不同
* 企业里常会离线和实时并存，而不是二选一

### follow_up

* 什么场景适合先做离线而不是实时？
* 实时数仓为什么通常对链路稳定性要求更高？

## Q022

* role: data_warehouse
* category: technical
* difficulty: easy
* tags: CDC, 数据同步, 增量采集

### question

CDC 在数据仓库建设中通常用来做什么？

### answer_points

* CDC 用于捕获源系统数据变化
* 它有助于构建增量链路和降低全量同步成本
* CDC 常用于实时链路或近实时同步场景
* 使用时要关注顺序、幂等和延迟问题

### follow_up

* 为什么 CDC 比定时全量拉取更节省资源？
* CDC 链路最容易受源库哪类变化影响？

## Q023

* role: data_warehouse
* category: technical
* difficulty: easy
* tags: Kafka, 消息队列, 实时链路

### question

Kafka 在实时数仓链路中一般承担什么角色？

### answer_points

* Kafka 常作为数据采集和传输缓冲层
* 它支持解耦上游采集和下游消费
* 可以承载埋点、日志、CDC 等实时数据流
* 设计时要关注 topic、分区、消费和保留策略

### follow_up

* 为什么 Kafka 很适合做实时链路中的中间层？
* 分区设计会影响哪些下游能力？

## Q024

* role: data_warehouse
* category: technical
* difficulty: easy
* tags: Hive, 数仓平台, 离线处理

### question

Hive 在数仓体系里通常适合什么类型的任务？

### answer_points

* Hive 适合离线批处理和大规模 SQL 分析
* 它常用于明细加工、汇总和分层建设
* Hive 生态成熟，适合承载传统离线数仓
* 对交互式低延迟查询通常不是最优选择

### follow_up

* 为什么 Hive 更常见于 T+1 类分析场景？
* Hive 表设计时为什么要重视分区？

## Q025

* role: data_warehouse
* category: technical
* difficulty: easy
* tags: Spark SQL, 分布式计算, 离线开发

### question

Spark SQL 相比传统 SQL 引擎，为什么在数仓开发中很常见？

### answer_points

* Spark SQL 适合大规模分布式计算场景
* 它与数据处理、机器学习生态结合较好
* 适合复杂 ETL、聚合和多步加工任务
* 使用时仍要关注 shuffle、资源和任务优化

### follow_up

* Spark SQL 和 Hive 在离线开发上有什么常见配合方式？
* 为什么 Spark SQL 也不能忽视基础 SQL 优化？

## Q026

* role: data_warehouse
* category: technical
* difficulty: easy
* tags: 列式存储, Parquet, ORC

### question

Parquet 和 ORC 这类列式存储格式，为什么在数仓中很常见？

### answer_points

* 列式存储更适合分析型查询的列裁剪
* 它通常能提升压缩率和扫描效率
* 对聚合和少列查询更友好
* 与分区设计、计算引擎能力配合后效果更明显

### follow_up

* 为什么列式存储对宽表场景通常更有优势？
* 行式存储在数仓分析里通常有什么限制？

## Q027

* role: data_warehouse
* category: technical
* difficulty: easy
* tags: 分区表, 存储设计, 查询优化

### question

分区表在数仓里主要有什么作用？

### answer_points

* 分区有助于缩小查询扫描范围
* 便于按时间或业务维度管理数据
* 也方便数据回刷、归档和生命周期治理
* 分区设计不合理会带来查询和管理成本

### follow_up

* 为什么很多数仓表会按日期分区？
* 分区过细可能带来什么问题？

## Q028

* role: data_warehouse
* category: technical
* difficulty: easy
* tags: SQL优化, Join, 查询性能

### question

在数仓 SQL 开发里，为什么 Join 往往是性能和口径都要重点关注的环节？

### answer_points

* Join 会影响数据量放大和计算开销
* 关联条件错误还可能导致重复或漏数
* 大表 join 大表容易带来资源压力
* 设计时要同时考虑性能和业务正确性

### follow_up

* 为什么 join 结果不对经常不是语法问题而是建模问题？
* 哪些场景下可以优先减少不必要 join？

## Q029

* role: data_warehouse
* category: technical
* difficulty: easy
* tags: 调度系统, 任务依赖, 生产链路

### question

调度系统在数仓开发里主要解决什么问题？

### answer_points

* 调度系统用于管理任务执行顺序和依赖关系
* 它帮助任务定时、失败重试和状态监控
* 也是补数、回溯和生产稳定性的基础
* 没有调度治理，链路容易混乱且难排查

### follow_up

* 为什么任务依赖关系必须明确？
* 调度失败后为什么不能只靠手工重跑？

## Q030

* role: data_warehouse
* category: technical
* difficulty: easy
* tags: 数据质量, 完整性校验, 一致性校验

### question

你如何理解数仓里的数据质量？至少会关注哪些基础维度？

### answer_points

* 数据质量常关注完整性、准确性、一致性和及时性
* 还要看唯一性、有效性和稳定性
* 质量问题会直接影响报表和业务决策可信度
* 质量治理应尽量前置并持续监控

### follow_up

* 为什么数据质量不能只靠人工看报表发现？
* 哪类质量问题最容易在上线初期被忽略？
