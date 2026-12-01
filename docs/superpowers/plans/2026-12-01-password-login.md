# Password Login Implementation Plan

> 使用 Superpowers 的测试驱动流程实现和验证。

**Goal** 给已有手机号账号添加可选的密码登录。

**Architecture** 沿用短信验证码消费和用户查找逻辑，给手机身份对应的用户建立独立密码凭据。补充通过短信设置密码和手机号密码登录两个入口。

**Tech Stack** FastAPI、SQLAlchemy、Vue、uni-app。

**Spec** [手机号与密码登录设计](../specs/2026-12-01-phone-login-design.md)

- [x] 先测试两种登录方式使用同一账号、首次设置需要短信、密码重置撤销旧密码会话及错误尝试限流。
- [x] 实现密码凭据、短信设置或重置、密码登录和会话校验。
- [x] 登录页增加两种模式及设置入口，使用既有会话恢复。
- [x] 验证后端测试、类型检查、H5、小屏浏览器和微信小程序构建。
