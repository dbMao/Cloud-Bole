## Q031

* role: database
* category: technical
* difficulty: medium
* tags: 索引失效, SQL优化, 查询性能

### question

常见的索引失效场景有哪些？你在排查时通常会先看什么？

### answer_points

* 常见场景包括对索引列做函数计算、隐式类型转换或使用前导模糊匹配
* 联合索引不满足最左前缀时也可能影响索引使用
* 优化器可能因为数据分布判断全表扫描更便宜而放弃索引
* 排查时应先结合执行计划、SQL 写法和数据分布一起分析

### follow_up

* 为什么“建了索引”不等于“查询一定走索引”？
* 隐式类型转换为什么会影响索引命中？

## Q032

* role: database
* category: technical
* difficulty: medium
* tags: 联合索引, 字段顺序, 索引设计

### question

联合索引字段顺序应该如何设计？你会重点考虑哪些因素？

### answer_points

* 要结合查询中的过滤条件、排序条件和连接条件综合设计
* 通常会优先考虑高频过滤字段和高选择性字段，但不能机械套用
* 如果查询还涉及排序或分组，字段顺序要兼顾避免额外排序
* 最终应以实际查询模式和执行计划验证，而不是只凭经验决定

### follow_up

* 为什么有时高选择性字段不一定放在第一位？
* 联合索引顺序和 `ORDER BY` 有什么关系？

## Q033

* role: database
* category: technical
* difficulty: medium
* tags: EXPLAIN, 执行计划, SQL优化

### question

你通常会怎样解读一条 SQL 的执行计划？哪些信息最值得优先关注？

### answer_points

* 先看访问类型、是否用到期望索引以及扫描行数是否异常
* 再看是否出现临时表、文件排序或大范围回表等额外开销
* 对多表 Join 还要关注连接顺序和驱动表选择
* 结合数据量和业务条件判断，避免只孤立看某个字段

### follow_up

* 为什么执行计划里的扫描行数很有参考价值？
* `Using temporary` 或 `Using filesort` 一定意味着 SQL 有问题吗？

## Q034

* role: database
* category: technical
* difficulty: medium
* tags: 慢查询, 优化思路, SQL诊断

### question

如果一条 SQL 很慢，你通常会从哪些维度系统性分析，而不是只想着“加索引”？

### answer_points

* 先明确 SQL 的业务目标、访问频率和影响范围
* 分析执行计划、扫描数据量、过滤条件和返回字段是否合理
* 判断问题来自索引、Join、排序、分页、锁等待还是数据分布
* 在优化前后都要验证收益和副作用，避免只解决表面现象

### follow_up

* 为什么“加索引”有时会治标不治本？
* 什么情况下问题可能出在业务访问方式而不是 SQL 本身？

## Q035

* role: database
* category: technical
* difficulty: medium
* tags: Join原理, 连接优化, 查询执行

### question

数据库执行 Join 时通常会关注哪些关键因素？为什么 Join 优化经常很重要？

### answer_points

* 关键因素包括驱动表选择、连接条件索引、连接类型和数据量大小
* 如果连接字段缺乏索引，可能导致大量扫描和匹配成本
* 多表连接很容易放大中间结果集，增加内存和 I/O 开销
* Join 优化对高频查询和复杂报表性能往往影响很大

### follow_up

* 什么情况下应该优先减少中间结果集？
* 为什么驱动表选择会影响性能？

## Q036

* role: database
* category: technical
* difficulty: medium
* tags: 分页优化, 深分页, SQL优化

### question

为什么深分页通常会越来越慢？常见的优化思路有哪些？

### answer_points

* 深分页往往需要先扫描和丢弃大量前置记录，成本随偏移量增加
* 如果排序字段和过滤条件无法高效命中索引，开销会更大
* 常见优化包括基于游标或主键翻页，而不是单纯依赖大 offset
* 也可以通过业务限制、预计算或缓存改善分页体验

### follow_up

* 基于主键翻页为什么通常更稳定？
* 什么场景下 offset 分页仍然可以接受？

## Q037

* role: database
* category: technical
* difficulty: medium
* tags: COUNT, 聚合优化, SQL性能

### question

为什么 `COUNT(*)` 在大表上可能变慢？优化时应该从哪些角度思考？

### answer_points

* 大表计数可能需要扫描大量记录或索引页
* 具体开销受存储引擎、过滤条件和是否能利用较小索引影响
* 如果是业务统计，可考虑预聚合、缓存或异步统计方案
* 优化时要区分“精确实时计数”和“可接受近似或延迟结果”的场景

### follow_up

* 为什么有些数据库不能直接快速返回精确行数？
* 什么时候不适合为了计数单独建索引？

## Q038

* role: database
* category: technical
* difficulty: medium
* tags: 排序优化, 文件排序, 索引利用

### question

什么情况下 `ORDER BY` 容易触发额外排序开销？如何减少这类成本？

### answer_points

* 排序字段没有合适索引或排序方向与索引不匹配时，容易触发额外排序
* 参与排序的数据量过大时，内存和磁盘临时空间开销会上升
* 可以通过复合索引、提前过滤和减少返回字段来降低成本
* 排序优化要结合查询整体结构，而不是只看 `ORDER BY` 本身

### follow_up

* 为什么排序前先过滤通常很重要？
* 复合索引在支持排序时要注意什么？

## Q039

* role: database
* category: technical
* difficulty: medium
* tags: 分组优化, 临时表, 聚合查询

### question

`GROUP BY` 查询为什么容易出现性能问题？常见优化方向有哪些？

### answer_points

* 分组需要聚合大量数据，数据量大时容易触发临时表或额外排序
* 如果过滤条件不足，参与分组的数据会过多
* 可以通过先过滤、建立合适索引或预聚合汇总来减少开销
* 对高频统计类查询，也可考虑离线统计或缓存结果

### follow_up

* 为什么高频分组统计常常适合做汇总表？
* 分组字段和索引之间是什么关系？

## Q040

* role: database
* category: technical
* difficulty: medium
* tags: 锁机制, 行锁, 表锁

### question

行锁和表锁有什么区别？它们分别适合什么样的场景？

### answer_points

* 行锁锁粒度更细，并发能力更好，但管理成本更高
* 表锁粒度更粗，实现简单，但容易影响并发访问
* 在线事务型场景通常更依赖行锁
* 批量操作、某些引擎或特定管理场景下可能仍会使用表锁

### follow_up

* 为什么“锁粒度更细”不一定总是更好？
* 在 InnoDB 中，什么操作可能看起来像行锁但影响范围更大？

## Q041

* role: database
* category: technical
* difficulty: medium
* tags: MVCC, 一致性读, 并发控制

### question

什么是 MVCC？它主要解决什么问题？

### answer_points

* MVCC 是多版本并发控制，通过保存数据的多个版本支持一致性读
* 它减少了读写互相阻塞，提高并发能力
* 事务可根据自己的视图读取合适版本的数据
* MVCC 常与 undo log、事务 ID 和版本可见性规则结合实现

### follow_up

* MVCC 为什么不能完全替代锁？
* 哪些操作通常仍需要依赖锁机制？

## Q042

* role: database
* category: technical
* difficulty: medium
* tags: 隔离级别, 可重复读, 读已提交

### question

读已提交和可重复读在实际表现上有哪些差异？

### answer_points

* 读已提交下，每次读取都可能看到其他事务已提交的新结果
* 可重复读强调同一事务内多次读取结果更一致
* 两者在不可重复读、幻读处理以及锁行为上存在差异
* 选择隔离级别时要平衡一致性要求和并发性能

### follow_up

* 为什么很多系统不会默认使用最高隔离级别？
* 在高并发业务中，隔离级别选择会影响哪些体验？

## Q043

* role: database
* category: technical
* difficulty: medium
* tags: 间隙锁, InnoDB, 幻读

### question

什么是间隙锁？它通常会在什么场景下出现？

### answer_points

* 间隙锁锁定的是索引记录之间的范围，而不是单独某一行
* 它常用于防止范围查询期间插入新记录带来的并发问题
* 在 InnoDB 某些隔离级别和范围更新场景下更容易出现
* 间隙锁可能扩大锁影响范围，增加锁等待概率

### follow_up

* 间隙锁和普通行锁最大的区别是什么？
* 为什么范围更新或范围查询要特别关注间隙锁？

## Q044

* role: database
* category: technical
* difficulty: medium
* tags: 死锁, 锁等待, 并发事务

### question

死锁是怎么产生的？数据库一般如何处理死锁？

### answer_points

* 死锁通常发生在多个事务互相持有对方需要的锁资源时
* 典型原因是访问顺序不一致或事务范围过大
* 数据库通常会检测死锁并回滚其中一个事务
* 业务和 SQL 设计上应尽量降低死锁出现概率

### follow_up

* 为什么统一访问顺序有助于减少死锁？
* 长事务为什么更容易放大死锁风险？

## Q045

* role: database
* category: technical
* difficulty: medium
* tags: WAL, 持久化, 日志机制

### question

什么是 WAL 思想？它为什么对数据库持久化很重要？

### answer_points

* WAL 是“先写日志，再写数据页”的思想
* 它能在崩溃后根据日志恢复已提交的修改
* 相比直接随机写数据页，顺序写日志通常效率更高
* WAL 是事务持久性和崩溃恢复的重要基础

### follow_up

* WAL 和 redo log 在思想上有什么关系？
* 为什么“先写日志”能帮助提高可靠性？

## Q046

* role: database
* category: technical
* difficulty: medium
* tags: Buffer Pool, 内存管理, 性能优化

### question

Buffer Pool 在数据库中起什么作用？为什么它对性能很关键？

### answer_points

* Buffer Pool 用于缓存数据页和索引页，减少磁盘访问
* 热点数据命中内存后，查询和更新效率会明显提高
* 它也参与脏页管理和后台刷盘流程
* Buffer Pool 配置过小可能导致频繁 I/O，过大也要考虑系统整体资源

### follow_up

* Buffer Pool 命中率为什么是重要监控指标？
* 只增大 Buffer Pool 就一定能解决性能问题吗？

## Q047

* role: database
* category: technical
* difficulty: medium
* tags: 连接池, 数据库连接, 参数调优

### question

为什么应用通常需要连接池，而不是每次请求都新建数据库连接？

### answer_points

* 新建数据库连接成本较高，会增加握手和资源消耗
* 连接池可复用连接，降低频繁创建销毁带来的开销
* 它还有助于控制并发连接数，保护数据库稳定性
* 连接池参数设置不合理也可能引发连接耗尽或资源浪费

### follow_up

* 连接池过大和过小分别可能带来什么问题？
* 为什么数据库性能问题不能简单靠“多开连接”解决？

## Q048

* role: database
* category: technical
* difficulty: medium
* tags: 分区表, 大表管理, 查询优化

### question

分区表适合解决什么问题？它和分库分表有什么本质区别？

### answer_points

* 分区表主要在单库单表内部按规则拆分数据，便于管理和查询裁剪
* 它适合大表按时间或范围组织数据、提升维护效率
* 分库分表更多是从单实例扩展到多实例或多表层面
* 两者目标不同，一个偏本地组织优化，一个偏水平扩展能力

### follow_up

* 什么场景下分区表比直接分库分表更合适？
* 分区设计不合理会带来哪些问题？

## Q049

* role: database
* category: technical
* difficulty: medium
* tags: 子查询, Join改写, SQL优化

### question

子查询和 Join 在优化时通常如何权衡？

### answer_points

* 两者本质上都可用于关联数据，性能表现取决于具体写法和执行计划
* 某些子查询可被优化器改写，某些则可能导致低效执行
* Join 更适合显式表达表间关系并便于统一分析执行计划
* 优化时应以执行计划和实际数据分布为依据，而非机械偏好某种写法

### follow_up

* 为什么不能简单说“Join 一定比子查询快”？
* 什么时候子查询写法更直观或更合理？

## Q050

* role: database
* category: technical
* difficulty: medium
* tags: 回表, 二级索引, InnoDB

### question

什么是回表？为什么它会影响查询性能？

### answer_points

* 回表是通过二级索引定位到主键后，再去主键索引或数据页取完整数据
* 如果查询结果很多，回表会带来额外随机 I/O 或页访问
* 覆盖索引可在一定程度上避免回表
* 回表成本是否明显，还取决于数据量、缓存命中率和访问模式

### follow_up

* 为什么查询列太多时更难做到覆盖索引？
* 回表和主键长度有什么关系？

## Q051

* role: database
* category: technical
* difficulty: medium
* tags: binlog, 复制机制, 日志格式

### question

binlog 的不同记录格式各有什么特点？在理解上你会如何区分？

### answer_points

* 常见有 statement、row 和 mixed 等记录方式
* statement 记录执行语句，体积可能较小，但某些场景确定性较弱
* row 记录行级变更，恢复和复制语义更直接，但日志量可能更大
* mixed 则尝试在不同场景下选择更合适的记录方式

### follow_up

* 为什么行级日志在复制一致性上更直观？
* binlog 格式选择会影响哪些系统能力？

## Q052

* role: database
* category: technical
* difficulty: medium
* tags: 主从复制, 半同步, 一致性

### question

异步复制和半同步复制在一致性与性能上通常有什么差异？

### answer_points

* 异步复制下主库提交后不必等待从库确认，性能更好但数据丢失风险更高
* 半同步复制会等待至少一个从库确认收到日志后再认为提交完成
* 半同步通常能提升主从切换时的数据安全性
* 但等待确认会带来额外延迟，需要结合业务容忍度评估

### follow_up

* 半同步为什么不能完全等同于强一致？
* 什么场景更适合优先考虑吞吐而不是更强复制确认？

## Q053

* role: database
* category: technical
* difficulty: medium
* tags: 高可用, 主备切换, 故障恢复

### question

数据库高可用设计里，主备切换通常要重点关注哪些问题？

### answer_points

* 要关注数据是否追平、切换后业务连接如何恢复以及读写路由如何更新
* 还要评估切换是否会带来短暂不可用或一致性风险
* 自动切换机制需要可靠监控和误判防护
* 切换方案必须经过演练，否则线上风险会被低估

### follow_up

* 为什么“能切换”和“敢切换”是两回事？
* 切换时为什么要特别关注旧主的处理方式？

## Q054

* role: database
* category: technical
* difficulty: medium
* tags: 备份恢复, PITR, 容灾能力

### question

什么是基于备份加日志的时间点恢复？它适合解决什么问题？

### answer_points

* 时间点恢复是先恢复一个备份，再回放日志到指定时间点
* 它适合处理误删、误更新或某个时间点前的逻辑错误
* 这种恢复方式要求备份和日志都完整可用
* 恢复方案需要提前验证时长、步骤和业务影响

### follow_up

* 为什么日志保留策略会直接影响恢复能力？
* 时间点恢复和直接恢复全量备份的场景有何不同？

## Q055

* role: database
* category: technical
* difficulty: medium
* tags: PostgreSQL, MVCC, Vacuum

### question

PostgreSQL 的 MVCC 和 Vacuum 为什么常常被放在一起讨论？

### answer_points

* PostgreSQL 通过多版本机制支持并发访问，会产生旧版本数据
* Vacuum 负责清理不再需要的旧版本并回收可重用空间
* 如果清理不及时，可能导致膨胀、性能下降或事务问题
* 因此理解 PostgreSQL 并发机制时常需要同时考虑 Vacuum 行为

### follow_up

* 为什么长事务会影响旧版本清理？
* 表膨胀通常会带来哪些实际问题？

## Q056

* role: database
* category: technical
* difficulty: medium
* tags: PostgreSQL, 索引类型, 平台认知

### question

PostgreSQL 常见索引类型有哪些？为什么不是所有场景都只用 B-Tree？

### answer_points

* PostgreSQL 常见索引包括 B-Tree、GIN、GiST 等
* B-Tree 适合等值和范围查询，是最常见的默认选择
* 某些复杂数据类型或查询模式更适合其他索引类型
* 索引类型选择应与查询特征和数据结构相匹配

### follow_up

* 什么类型的数据可能不适合单纯依赖 B-Tree？
* 选择特殊索引类型时还要关注哪些维护成本？

## Q057

* role: database
* category: technical
* difficulty: medium
* tags: 缓存一致性, 更新策略, 架构设计

### question

缓存和数据库之间为什么会出现一致性问题？常见处理思路有哪些？

### answer_points

* 缓存和数据库是两个独立状态源，更新时存在时序差异
* 写库删缓存、延时双删、旁路缓存等都是常见思路
* 不同策略在一致性强度、复杂度和性能上各有取舍
* 设计时应结合业务能接受的不一致窗口来选方案

### follow_up

* 为什么“先删缓存再写库”通常风险更高？
* 什么场景需要特别关注缓存击穿带来的数据库压力？

## Q058

* role: database
* category: technical
* difficulty: medium
* tags: 批量写入, Upsert, 数据导入

### question

批量写入数据库时，你通常会关注哪些问题？

### answer_points

* 要关注单批大小、事务范围和锁影响，避免一次写入过重
* 还要考虑索引维护成本和日志写入压力
* 如果存在重复键，需要设计合理的 upsert 或幂等策略
* 对线上库批量写入时尤其要关注对正常业务的影响

### follow_up

* 为什么批量写入不一定是“批越大越好”？
* 什么情况下应该把批量写入拆到离线窗口执行？

## Q059

* role: database
* category: technical
* difficulty: medium
* tags: 在线DDL, 表结构变更, 运维风险

### question

为什么大表做表结构变更要特别谨慎？在线 DDL 想解决什么问题？

### answer_points

* 大表结构变更可能耗时长，并带来锁表、复制延迟或资源抖动
* 在线 DDL 旨在降低变更期间对业务读写的影响
* 但在线并不意味着无风险，仍要评估数据量、引擎和语句类型
* 大表变更前通常需要演练、回滚方案和变更窗口

### follow_up

* 为什么某些看起来简单的 DDL 在线上也可能有很大风险？
* 你会如何评估某次大表 DDL 是否适合上线？

## Q060

* role: database
* category: technical
* difficulty: medium
* tags: 反范式, 设计权衡, 查询性能

### question

什么情况下会选择反范式设计？它带来的收益和代价分别是什么？

### answer_points

* 当查询性能、读取便利性或复杂 Join 成本成为瓶颈时，可能会考虑反范式
* 反范式可减少 Join、提升读性能并简化某些查询
* 但会增加冗余、更新复杂度和一致性维护成本
* 是否采用反范式应结合读写比例和业务一致性要求权衡

### follow_up

* 为什么反范式不是“设计不规范”的同义词？
* 哪些场景反范式收益通常更明显？

## Q061

* role: database
* category: technical
* difficulty: medium
* tags: 连接池, 最大连接数, 稳定性

### question

数据库最大连接数和应用连接池配置为什么需要一起考虑？

### answer_points

* 应用连接池总和若超过数据库承受能力，可能打满实例连接资源
* 最大连接数并不是越大越好，过高会带来上下文切换和内存压力
* 连接池配置应结合实例能力、并发模型和慢查询情况综合确定
* 数据库稳定性往往来自整体配合，而不是单独放大某个参数

### follow_up

* 为什么很多连接问题表面上看是“不够用”，本质上却是 SQL 太慢？
* 如何从监控角度判断连接池配置是否合理？

## Q062

* role: database
* category: technical
* difficulty: medium
* tags: NoSQL对比, 数据库选型, 架构认知

### question

什么时候关系型数据库不一定是最佳方案？你会如何判断是否需要引入 NoSQL？

### answer_points

* 当数据模型极度灵活、访问模式特殊或扩展需求明显时，NoSQL 可能更适合
* 需要评估事务需求、复杂查询需求和一致性要求是否可以接受更弱约束
* 引入 NoSQL 不是为了追求“新技术”，而是为了适配真实场景
* 最终选型还要考虑团队运维能力和长期治理成本

### follow_up

* 为什么很多系统会先用关系型数据库，再逐步引入 NoSQL？
* 哪些问题是 NoSQL 引入后也无法自然解决的？
