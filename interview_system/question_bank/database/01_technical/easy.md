## Q001

* role: database
* category: technical
* difficulty: easy
* tags: 数据库基础, 关系型数据库, 核心概念

### question

你如何理解关系型数据库？它和普通文件存储最大的区别是什么？

### answer_points

* 关系型数据库以表结构组织数据，并通过关系约束表达实体之间的联系
* 支持 SQL 查询、事务控制和一致性约束，适合结构化数据管理
* 相比普通文件存储，数据库更强调可查询性、并发控制和数据完整性
* 数据库通常具备索引、备份恢复、权限控制等工程能力

### follow_up

* 为什么企业业务系统通常不会直接用文件代替数据库？
* 什么场景下关系型数据库不一定是最佳选择？

## Q002

* role: database
* category: technical
* difficulty: easy
* tags: MySQL, PostgreSQL, 数据库选型

### question

MySQL 和 PostgreSQL 有哪些基础差异？你会如何做简单认知上的区分？

### answer_points

* MySQL 在互联网业务场景中应用广泛，生态成熟，运维经验丰富
* PostgreSQL 在标准 SQL、扩展能力和复杂查询支持上通常更强
* 两者都支持事务、索引和主从复制，但具体实现细节存在差异
* 选型时需要结合业务场景、团队经验、生态和功能诉求综合判断

### follow_up

* 什么场景下 PostgreSQL 可能更有优势？
* 为什么数据库选型不能只看单点性能？

## Q003

* role: database
* category: technical
* difficulty: easy
* tags: SQL, DDL, DML

### question

DDL、DML、DCL、TCL 分别是什么意思？各举一个典型操作。

### answer_points

* DDL 主要用于定义数据库对象，例如 `CREATE TABLE`
* DML 主要用于增删改数据，例如 `INSERT`、`UPDATE`
* DCL 主要用于权限控制，例如 `GRANT`
* TCL 主要用于事务控制，例如 `COMMIT`、`ROLLBACK`

### follow_up

* 为什么事务控制语句和数据操作语句需要区分？
* `ALTER TABLE` 属于哪一类语句？

## Q004

* role: database
* category: technical
* difficulty: easy
* tags: 主键, 唯一约束, 表设计

### question

主键和唯一约束有什么区别？

### answer_points

* 主键用于唯一标识一行记录，通常要求非空且一张表只能有一个主键
* 唯一约束也要求值唯一，但一般允许出现空值，且一张表可以有多个
* 主键更偏数据实体身份标识，唯一约束更偏业务规则限制
* 主键常被外键引用，承担更核心的建模作用

### follow_up

* 为什么很多表会同时存在主键和业务唯一键？
* 自增主键和业务主键各有什么优缺点？

## Q005

* role: database
* category: technical
* difficulty: easy
* tags: 外键, 约束, 数据完整性

### question

外键的作用是什么？为什么有些公司在业务库中不用外键约束？

### answer_points

* 外键用于约束表与表之间的引用关系，保证引用完整性
* 它能防止出现孤儿数据，例如订单引用不存在的用户
* 一些公司担心外键会增加写入耦合和运维复杂度，因此改由应用层控制
* 不使用外键时，必须通过规范、代码和校验机制保证数据一致性

### follow_up

* 不用外键约束后最容易出现哪些数据问题？
* 什么场景更适合保留数据库层外键？

## Q006

* role: database
* category: technical
* difficulty: easy
* tags: 范式, 建模, 表设计

### question

什么是数据库范式？第一范式、第二范式、第三范式分别强调什么？

### answer_points

* 范式是规范表结构设计、减少冗余和异常更新的一套原则
* 第一范式强调字段原子性，不应在一个字段里塞多个值
* 第二范式强调非主属性完全依赖主键，避免部分依赖
* 第三范式强调非主属性之间不应存在传递依赖

### follow_up

* 为什么企业项目中有时会做适度反范式设计？
* 你如何判断一张表是否过度冗余？

## Q007

* role: database
* category: technical
* difficulty: easy
* tags: ER模型, 建模, 关系设计

### question

ER 模型是什么？在数据库设计中有什么作用？

### answer_points

* ER 模型用于描述实体、属性以及实体之间的关系
* 它帮助在建表前先理清业务对象和关系结构
* 常用于需求分析和逻辑建模阶段，避免直接上手建表
* 好的 ER 设计能降低后续表结构混乱和口径不一致的风险

### follow_up

* ER 模型和最终物理表结构一定完全一致吗？
* 一对多和多对多关系通常如何落到表结构中？

## Q008

* role: database
* category: technical
* difficulty: easy
* tags: 视图, 数据抽象, 权限控制

### question

视图是什么？它常见的使用场景有哪些？

### answer_points

* 视图是基于查询结果定义出来的逻辑表，本身不一定存储数据
* 它可以封装复杂查询，简化下游使用
* 视图可用于隐藏底层表结构细节或限制部分字段访问
* 复杂场景下也可用于统一查询口径，但要注意性能和维护成本

### follow_up

* 普通视图和物化视图有什么区别？
* 为什么有些复杂视图会导致性能问题？

## Q009

* role: database
* category: technical
* difficulty: easy
* tags: 存储过程, 数据库对象, 业务逻辑

### question

你如何理解存储过程？它有哪些优点和局限？

### answer_points

* 存储过程是封装在数据库中的一组可复用逻辑
* 它可以减少网络往返并统一部分数据库操作
* 在某些场景下有利于权限控制和逻辑复用
* 但过多业务逻辑放在数据库侧可能增加维护难度和迁移成本

### follow_up

* 为什么很多互联网项目更倾向把业务逻辑写在应用层？
* 哪些场景使用存储过程会更合适？

## Q010

* role: database
* category: technical
* difficulty: easy
* tags: 触发器, 自动化逻辑, 风险认知

### question

触发器是什么？在使用时需要注意什么？

### answer_points

* 触发器是在特定事件发生时自动执行的数据库逻辑
* 它可用于审计、日志记录或简单数据同步等场景
* 触发器容易隐藏副作用，增加排查复杂度
* 在高并发或复杂业务中应谨慎使用，避免影响性能和可维护性

### follow_up

* 为什么很多团队会限制触发器的使用？
* 如果不用触发器，你会如何实现审计记录？

## Q011

* role: database
* category: technical
* difficulty: easy
* tags: SQL基础, Join, 查询语法

### question

内连接、左连接、右连接的区别是什么？

### answer_points

* 内连接只返回两边都匹配到的记录
* 左连接会保留左表全部记录，右表匹配不到则补空值
* 右连接会保留右表全部记录，左表匹配不到则补空值
* 具体使用哪种连接方式取决于结果集保留策略

### follow_up

* 为什么很多项目里右连接使用较少？
* 左连接后再对右表字段做过滤时要注意什么？

## Q012

* role: database
* category: technical
* difficulty: easy
* tags: SQL基础, 聚合, 分组

### question

`GROUP BY` 和 `HAVING` 分别有什么作用？

### answer_points

* `GROUP BY` 用于按指定字段分组
* 聚合函数通常和分组一起使用，例如 `COUNT`、`SUM`
* `HAVING` 用于对分组后的结果再做过滤
* `WHERE` 过滤的是分组前的数据，`HAVING` 过滤的是分组后的结果

### follow_up

* 为什么有些条件应写在 `WHERE` 而不是 `HAVING`？
* `GROUP BY` 后查询非分组字段时为什么要谨慎？

## Q013

* role: database
* category: technical
* difficulty: easy
* tags: SQL基础, 排序, 分页

### question

`ORDER BY` 和 `LIMIT` 通常用来做什么？使用时要注意哪些基本问题？

### answer_points

* `ORDER BY` 用于指定结果集排序规则
* `LIMIT` 常用于限制返回行数或实现分页
* 如果排序字段没有合适索引，可能引发额外排序开销
* 深分页场景下单纯依赖 `LIMIT offset` 可能性能较差

### follow_up

* 为什么深分页容易变慢？
* 排序字段选择和索引设计有什么关系？

## Q014

* role: database
* category: technical
* difficulty: easy
* tags: 事务, ACID, 一致性

### question

事务是什么？ACID 四个特性分别代表什么？

### answer_points

* 事务是一组要么全部成功、要么全部失败的数据库操作单元
* 原子性保证事务中的操作不可分割
* 一致性保证事务前后数据满足约束和业务规则
* 隔离性和持久性分别保证并发安全与提交后结果可保存

### follow_up

* 为什么事务不只是“把多条 SQL 放在一起执行”？
* ACID 四个特性之间是否会带来成本？

## Q015

* role: database
* category: technical
* difficulty: easy
* tags: 隔离级别, 脏读, 并发控制

### question

数据库事务隔离级别通常有哪些？脏读、不可重复读、幻读分别是什么意思？

### answer_points

* 常见隔离级别包括读未提交、读已提交、可重复读和串行化
* 脏读是读到了其他事务尚未提交的数据
* 不可重复读是同一事务前后两次读取同一行结果不同
* 幻读是同一事务前后两次范围查询结果集条数发生变化

### follow_up

* 为什么隔离级别越高通常并发性能越差？
* InnoDB 默认是什么隔离级别？

## Q016

* role: database
* category: technical
* difficulty: easy
* tags: 索引基础, 查询优化, B+树

### question

什么是索引？数据库为什么需要索引？

### answer_points

* 索引是帮助数据库更快定位数据的数据结构
* 它可以减少全表扫描，提高查询效率
* 合理索引对过滤、排序和连接性能都有帮助
* 但索引会占用空间，并增加写入维护成本

### follow_up

* 为什么索引不是越多越好？
* 什么类型的查询通常最能从索引中受益？

## Q017

* role: database
* category: technical
* difficulty: easy
* tags: B+树, 索引原理, 存储结构

### question

为什么 MySQL 常见索引会使用 B+ 树，而不是普通二叉树？

### answer_points

* B+ 树层级更低，适合磁盘和页式存储访问
* 非叶子节点只存键值和指针，能容纳更多分支
* 叶子节点顺序链接，范围查询更高效
* 相比普通二叉树，B+ 树更稳定，避免树高度过高

### follow_up

* B+ 树为什么特别适合范围查询？
* 哈希索引和 B+ 树索引适用场景有什么差异？

## Q018

* role: database
* category: technical
* difficulty: easy
* tags: 聚簇索引, 非聚簇索引, InnoDB

### question

什么是聚簇索引？什么是非聚簇索引？

### answer_points

* 聚簇索引决定了数据在磁盘上的物理组织方式
* InnoDB 主键索引通常就是聚簇索引，叶子节点直接存整行数据
* 非聚簇索引的叶子节点通常存索引键和主键值或行位置
* 通过非聚簇索引查整行数据时可能需要回表

### follow_up

* 为什么 InnoDB 建议使用较短且稳定的主键？
* 回表会带来什么成本？

## Q019

* role: database
* category: technical
* difficulty: easy
* tags: 联合索引, 最左前缀, 索引设计

### question

什么是联合索引？最左前缀原则是什么意思？

### answer_points

* 联合索引是把多个列按顺序组合建立的索引
* 查询条件若能从索引最左边开始连续匹配，更容易命中索引
* 跳过前导列通常会影响索引使用效果
* 联合索引字段顺序应结合过滤、排序和区分度综合设计

### follow_up

* 为什么联合索引字段顺序会影响查询性能？
* 一个联合索引能否替代多个单列索引？

## Q020

* role: database
* category: technical
* difficulty: easy
* tags: 覆盖索引, 回表, 查询优化

### question

什么是覆盖索引？它为什么通常比普通索引查询更快？

### answer_points

* 覆盖索引是指查询所需字段都能直接从索引中获取
* 这样可以避免根据主键再回表读取完整数据行
* 减少随机 I/O 往往能显著提升查询效率
* 但为追求覆盖索引而无节制增加索引字段也可能带来写入成本

### follow_up

* 覆盖索引一定适合所有高频查询吗？
* 什么时候为了覆盖索引会导致索引过宽？

## Q021

* role: database
* category: technical
* difficulty: easy
* tags: 执行计划, EXPLAIN, 慢查询

### question

`EXPLAIN` 在数据库优化中有什么作用？

### answer_points

* `EXPLAIN` 用于查看 SQL 的执行计划
* 它可以帮助判断是否走索引、扫描行数和连接方式
* 通过执行计划能初步定位全表扫描、排序或临时表问题
* 它是 SQL 优化的重要起点，但不能替代真实压测和业务理解

### follow_up

* 为什么看执行计划时不能只盯着“有没有用索引”？
* 什么情况下执行计划和真实运行效果可能不完全一致？

## Q022

* role: database
* category: technical
* difficulty: easy
* tags: 慢查询, SQL优化, 性能分析

### question

什么是慢查询？通常该如何看待慢查询日志的价值？

### answer_points

* 慢查询是执行时间超过阈值或扫描行数过多的 SQL
* 慢查询日志能帮助发现性能热点和低效语句
* 它是定位性能问题的重要入口，但需要结合业务访问量分析
* 并不是所有慢查询都要同样优先处理，应结合影响范围排序

### follow_up

* 为什么有些偶发慢查询不一定意味着系统有大问题？
* 你会优先处理哪类慢查询？

## Q023

* role: database
* category: technical
* difficulty: easy
* tags: Join, 查询优化, 表连接

### question

为什么多表 Join 可能比单表查询更容易变慢？

### answer_points

* Join 需要在多张表之间做匹配，数据量和复杂度更高
* 如果连接字段没有合适索引，可能导致大量扫描
* 一对多或多对多关联还可能放大结果集
* Join 顺序、过滤条件和数据分布都会影响性能

### follow_up

* 为什么不是所有 Join 都应该被避免？
* 设计 Join 时最应该优先检查什么？

## Q024

* role: database
* category: technical
* difficulty: easy
* tags: 存储引擎, InnoDB, MyISAM

### question

InnoDB 和 MyISAM 的基础差异有哪些？

### answer_points

* InnoDB 支持事务、行锁和崩溃恢复，适合大多数在线业务场景
* MyISAM 不支持事务，锁粒度通常更粗
* InnoDB 通常更重视一致性和并发能力
* MyISAM 在现代业务系统中使用相对较少

### follow_up

* 为什么 InnoDB 在互联网业务中更常见？
* 如果业务需要事务能力，为什么 MyISAM 通常不合适？

## Q025

* role: database
* category: technical
* difficulty: easy
* tags: 日志机制, redo log, binlog

### question

redo log、undo log、binlog 分别大致负责什么？

### answer_points

* redo log 主要用于崩溃恢复，保证已提交修改可以重做
* undo log 主要用于事务回滚和多版本并发控制
* binlog 主要记录逻辑变更，常用于复制和恢复
* 三者作用不同，但都和事务可靠性或数据恢复相关

### follow_up

* 为什么事务提交不是只写一种日志就够了？
* binlog 和 redo log 在用途上最大的区别是什么？

## Q026

* role: database
* category: technical
* difficulty: easy
* tags: 备份恢复, 逻辑备份, 物理备份

### question

逻辑备份和物理备份有什么区别？

### answer_points

* 逻辑备份通常导出为 SQL 或逻辑数据，便于查看和跨版本迁移
* 物理备份通常直接备份数据文件，恢复速度往往更快
* 逻辑备份灵活，但大库恢复时间可能较长
* 物理备份更适合大规模恢复，但依赖底层环境和版本兼容性

### follow_up

* 什么场景更适合优先做逻辑备份？
* 为什么只做备份而不做恢复演练是不够的？

## Q027

* role: database
* category: technical
* difficulty: easy
* tags: 主从复制, 高可用, 读写分离

### question

主从复制的基本作用是什么？它常见的应用场景有哪些？

### answer_points

* 主从复制可把主库数据同步到从库，提升可用性和读扩展能力
* 常用于读写分离，把部分读请求放到从库
* 也可为备份、报表查询或故障切换提供支持
* 但主从复制通常存在延迟，需要关注一致性边界

### follow_up

* 为什么从库不一定适合承担所有读流量？
* 主从延迟会对业务造成什么影响？

## Q028

* role: database
* category: technical
* difficulty: easy
* tags: 读写分离, 架构基础, 一致性

### question

读写分离的基本思想是什么？它能解决什么问题？

### answer_points

* 写请求主要落到主库，读请求分担到从库
* 它主要用于提升读性能和分散主库压力
* 适用于读多写少或可容忍短暂复制延迟的场景
* 实施读写分离后需要额外考虑主从一致性和路由策略

### follow_up

* 什么场景下不适合贸然做读写分离？
* 为什么读写分离并不能解决所有数据库性能问题？

## Q029

* role: database
* category: technical
* difficulty: easy
* tags: 缓存一致性, 数据库架构, 读性能

### question

为什么很多系统会在数据库前面加缓存？这样做需要注意什么？

### answer_points

* 缓存可以降低数据库读压力，提高热点数据访问速度
* 适合读多写少、热点明显的场景
* 引入缓存后需要考虑更新时的数据一致性问题
* 还要关注缓存穿透、击穿和雪崩等风险

### follow_up

* 为什么缓存并不是所有性能问题的第一选择？
* 数据更新后通常有哪些常见的缓存同步策略？

## Q030

* role: database
* category: technical
* difficulty: easy
* tags: NoSQL, 关系型数据库, 选型对比

### question

NoSQL 和关系型数据库在使用场景上有什么基础差异？

### answer_points

* 关系型数据库更强调结构化数据、事务和复杂查询能力
* NoSQL 更偏灵活模型、高扩展性或特定访问模式优化
* 两者不是完全替代关系，而是各自适合不同业务场景
* 选型时应结合一致性要求、查询模式和团队经验来判断

### follow_up

* 为什么很多系统会同时使用关系型数据库和 NoSQL？
* 什么类型的数据不太适合直接放进关系型数据库？
