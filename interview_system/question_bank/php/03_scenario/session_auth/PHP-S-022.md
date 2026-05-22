---
id: PHP-S-022
role: php
type: scenario
topic: session_auth
difficulty: medium
source: ai_generated
tags:
  - php
  - scenario
  - session_auth
---

# 问题

如果系统使用 JWT，但产品要求“用户退出登录后令牌立即失效”，你会怎么设计？

# 考察点

- JWT 边界
- 退出登录设计
- 状态补充

# 参考答案

JWT 的优势是无状态，但“立即失效”本质上又需要状态，所以这题不能只从 JWT 本身找答案。

常见做法是引入黑名单、短期 access token + refresh token、版本号或服务端会话状态，把“撤销能力”补回来。

设计时要明确退出登录、踢人下线、密码修改、权限变更这些动作的失效要求，因为它们对方案选择影响很大。

# 可追问

- 为什么 JWT 在强制下线场景下不如 Session 直接？
- 黑名单方案的成本主要体现在哪？

# 处理框架

1. 先明确哪些场景要求令牌立刻失效。
2. 为 JWT 增加服务端状态，如黑名单或版本号。
3. 采用短 token 加 refresh token 降低风险窗口。
4. 对退出、踢下线和权限变更分别设计失效策略。
5. 补监控和过期清理，控制状态成本。

# 相关知识

- JWT
- 黑名单
- refresh token
