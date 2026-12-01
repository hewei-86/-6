# Phone Login Implementation Plan

> **For agentic workers:** Use superpowers:executing-plans and verify each step.

**Goal** 实现 Spug 手机号验证码发送、注册与登录。

**Architecture** 新增验证码和发送限额表，使用现有用户身份表和 JWT。登录界面接入 uni-app，用户状态按账号缓存。

**Tech Stack** FastAPI、SQLAlchemy、httpx、Vue 3、uni-app。

**Spec** [手机号验证码登录设计](../specs/2026-12-01-phone-login-design.md)。

## 约束

六位码、五分钟有效、六十秒重发间隔。保留演示数据，生产环境禁用演示入口。

## 实现与验证

- [x] 在临时数据库中验证手机号首次开户、同号登录、重发限制、过期、错误次数和已用验证码。
- [x] 在后端新增 `POST /auth/sms/send` 和 `POST /auth/sms/verify`，配置 Spug、发送限额及生产环境演示访问限制。
- [x] 在用户端接入登录表单、会话恢复和退出，验证账号间本地作品隔离和草稿缓存按账号分开。
- [x] 运行后端测试、H5、小程序和类型检查，用浏览器及模拟短信验证页面流程。
