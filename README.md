# 甲语 NAILTALE · 第一版

> **把今天，涂在指尖。**  
> 一套包含附近美甲地图、十指创作、AI 一键穿戴、社区、纯文字 RAG AI 助手和独立管理后台的美甲 App 第一版。

![甲语 NAILTALE 视觉方向](design/甲语-视觉方向A.png)

> **第一版定位：已接入 FastAPI + MySQL 的可交互用户端 + 可用的超级管理员后台。**  
> 社区、颜色库、AI、点赞、评论、发布和设计保存已经与 FastAPI 联调，并已在本地 MySQL 8.4.9 上验证；后端不可达时自动回退到本地演示数据。附近页通过 FastAPI 查询高德收录的真实门店，支持设备定位和手动选择区域。

### 当前界面截图

| 创作 | 社区 | 作品详情 |
|---|---|---|
| ![创作](design/screens/01-创作.png) | ![社区](design/screens/02-社区.png) | ![作品详情](design/screens/03-作品详情.png) |

| 附近 | 单甲精修 | 复制此指 |
|---|---|---|
| ![附近](design/screens/04-附近.png) | ![单甲精修](design/screens/05-单甲精修.png) | ![复制此指](design/screens/06-复制此指.png) |

| AI 一键穿戴 | AI 顾问 | 我的 |
|---|---|---|
| ![AI 一键穿戴](design/screens/13-AI一键穿戴.png) | ![AI 顾问](design/screens/08-AI顾问.png) | ![我的](design/screens/09-我的.png) |

| 管理后台 | 颜色库 | 管理员登录 |
|---|---|---|
| ![管理后台](design/screens/10-管理后台.png) | ![颜色库](design/screens/11-颜色库.png) | ![管理员登录](design/screens/12-管理员登录.png) |

---

## 当前可以体验的内容

| 模块 | 状态 |
|---|---|
| 暖调编辑感用户界面 | ✅ 可交互 |
| 五 Tab：创作 / 社区 / AI / 附近 / 我的 | ✅ 可切换 |
| 附近美甲店 | 设备定位、按距离查找门店、手动选区、导航和电话 |
| 十指设计画布、单甲/五指/十指、颜色库、甲型、线条、装饰 | ✅ 可交互 |
| 单甲精修、放大画布、线条层、装饰、复制此指 | ✅ 可交互 |
| 撤销 / 重做 / 清空 / 本地自动保存 | ✅ 可交互 |
| 社区作品流、筛选、详情、点赞、收藏、评论、发布 | ✅ 已接 FastAPI，断网回退本地 |
| 社区真实美甲演示内容（小红书封面 + 作者/来源） | ✅ 内部演示，8 篇 |
| AI 文字顾问、多轮推荐、作品卡片、一键创作 | ✅ Qwen3.8-Max 生成回复、社区作品检索和本地回退 |
| AI 一键穿戴：手照 + 参考款 → 上手图 | ✅ 创作页入口；即梦 / Seedream 4.0 API 已接通并真实验证；保存/发布已通 |
| 我的：作品、收藏、喜欢、设置 | ✅ 可交互 |
| FastAPI 后端、JWT、用户隔离、社区、AI API | ✅ 可运行 |
| 管理后台与前端数据联动 | ✅ 作品审核/颜色库会修改真实后端数据 |
| 独立超级管理员后台 | ✅ 可登录、审核、颜色库、审计 |
| 微信小程序构建 | ✅ `build:mp-weixin` 通过，未在真机调试验收 |
| App 构建 | ⏳ 代码结构已兼容，需后续用 HBuilderX / 云打包验证 |

视觉方向说明文档：[全模块产品与技术方案](docs/甲语NAILTALE-全模块产品与技术方案.md)

---

## 技术栈

- 用户端：**uni-app + Vue 3 + TypeScript + Vite**
- 管理后台：**Vue 3 + Vite**，独立桌面 Web
- 后端：**FastAPI + SQLAlchemy 2**
- 生产数据库：**MySQL 8.x**（Compose 固定 MySQL 8.0；本机联调使用 8.4.9）
- 本地开发数据库：支持 MySQL，也保留 SQLite 零依赖回退
- 缓存 / 任务：Redis（生产配置已预留）
- 向量库：Qdrant（容器已预留，当前 AI 使用本地检索演示）
- 部署：Docker Compose + Nginx

---

## 目录

```text
美甲style/
├── frontend/          用户端（uni-app H5 / 微信小程序 / App）
├── admin/             独立超级管理员后台
├── backend/           FastAPI 后端
├── design/            视觉概念稿
├── docs/              产品与技术方案
├── docker-compose.yml
└── README.md
```

---

## 本地启动

需要：

- Node.js 20+
- Python 3.12+
- npm

### 1. 启动后端

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env   # 可选；不创建时使用本地 SQLite 默认值
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

- API：http://127.0.0.1:8000
- Swagger：http://127.0.0.1:8000/docs
- 健康检查：http://127.0.0.1:8000/health

默认管理员：

```text
账号：admin
密码：NailAdmin!2026
```

> 这是本地演示默认值，生产环境必须通过环境变量替换。

### 2. 启动用户端 H5

```powershell
cd frontend
npm install
Copy-Item .env.example .env.local   # 可选：填写高德 Key
npm run dev:h5
```

打开：**http://127.0.0.1:5173/**

高德地图需要在 `frontend/.env.local` 中填写 Web 端（JS API）Key：

```env
VITE_AMAP_KEY=你的高德 Web 端 Key
VITE_AMAP_SECURITY_CODE=你的安全密钥（如已开启）
```

在 `backend/.env` 中填写 `AMAP_WEB_SERVICE_KEY`，使用高德控制台「Web 服务」类型的 Key，然后启动或重启本地 FastAPI。微信小程序共用这个后端查询接口，地图使用小程序原生组件。

在「附近」页点「开启定位」或输入城市和区县。默认查询 5 公里，空结果可以扩大到 10 公里。页面在前台时监听位置变化，移动约 300 米且间隔至少 30 秒时刷新列表。网页可通过本机 localhost 测试定位，手机浏览器访问测试地址时需要受信任的 HTTPS。微信真机需使用开通定位接口且已填写隐私声明的 AppID，前台连续定位不可用时可以手动重新定位。

### AI 文字顾问（Qwen3.8-Max）

本地运行时在 `backend/.env` 填写 `QWEN_API_KEY`。使用 Docker Compose 时在项目根目录的 `.env` 配置同名变量。默认使用百炼华北 2（北京）兼容接口和 `qwen3.8-max`，可按控制台提供的地址调整 `QWEN_BASE_URL`。

后端把当前对话、最近十条消息和检索到的社区作品摘要用于生成回复，作品卡片仍来自数据库。密钥缺失或百炼调用失败时，后端会使用原有的关键词回复。

### AI 一键穿戴（即梦 / Seedream 4.0）

在 `backend/.env` 中配置火山方舟（Ark）API Key：

```env
JIMENG_API_KEY=你的火山方舟 API Key
JIMENG_BASE_URL=https://ark.cn-beijing.volces.com/api/v3
JIMENG_MODEL=doubao-seedream-4-0-20260415
PUBLIC_BASE_URL=http://127.0.0.1:8000
```

创作页顶部「AI 一键穿戴」会打开上传面板：一张手照 + 一张美甲/美甲手参考图，后端调用 Ark `POST /images/generations`，使用 Seedream 4.0 的多参考图能力，把结果保存到本地 `backend/media/ai-tryon/`。生成成功后可保存到「我的作品」或发布到社区；若账号未在火山方舟控制台开通「即梦AI-图片生成4.0」，会直接提示去开通模型。

用户端支持中国大陆手机号加短信验证码或密码登录。登录页的「注册账号」可通过昵称、手机号、验证码和密码创建账号，注册后自动登录。首次短信登录也会自动创建账号。在登录页选择「设置或找回密码」可通过短信验证更新密码。

本地运行时在 `backend/.env` 配置 `SPUG_SMS_URL`。使用 Docker Compose 时在项目根目录的 `.env` 配置同名变量，并在生产环境使用独立的随机 `SECRET_KEY`。模板地址是短信服务凭据，应保存在后端配置中。

验证码为六位，五分钟有效，六十秒内不可重发，每个验证码最多尝试五次。演示账号仅可在开发环境显式设置 `ALLOW_DEMO_LOGIN=true` 后，通过演示接口访问。

密码允许 10 至 128 个字符。密码登录会限制重复尝试，达到限制后仍可使用短信登录。重置密码会使此前使用密码登录的会话失效。

- 后端在线：社区点赞/收藏/评论/发布、AI 会话都会写入后端。
- 登录或恢复会话需要连接后端。已打开的会话遇到断网时，部分功能仍可使用本地缓存。
- 设计草稿、当前搭配和部分本地体验仍通过 `uni.setStorageSync` 缓存。

### 3. 启动管理后台

```powershell
cd admin
npm install
npm run dev
```

打开：**http://127.0.0.1:5174/**

后台会调用本地 FastAPI：

- 总览
- 用户搜索、禁用/恢复、调整生成额度
- 社区作品、评论、举报处理
- 颜色库新增、编辑、上下架
- RAG 索引状态与重建
- 操作审计

---

## 本地数据库与 MySQL

后端默认在没有环境变量时使用 SQLite，便于零依赖启动：

```env
DATABASE_URL=sqlite:///./nailed_dev.db
```

MySQL 模式：

```env
DATABASE_URL=mysql+pymysql://nailtale:your-password@127.0.0.1:3306/nailtale?charset=utf8mb4
```

创建数据库时请使用：

```sql
CREATE DATABASE nailtale
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
```

当前工作区的本地开发环境已切换到 MySQL：

- MySQL 8.4.9，监听 `127.0.0.1:3307`
- 后端配置保存在被 git 忽略的 `backend/.env`
- 已实际验证建表、种子数据、社区读写、AI 会话、发布和后台管理

后端启动时会自动执行 `create_all` 并写入第一版种子数据。  
**注意：** 正式上线前应迁移到 Alembic 管理数据库迁移，不应长期使用 `create_all`。

Docker Compose 已配置 MySQL 8.0、Redis、Qdrant、API、用户端 H5 和管理后台。

---

## 生产部署（云服务器）

### 前置准备

- Linux 服务器、Docker Engine、Docker Compose v2、`bash`、`curl` 和 `flock`
- 用户端和管理端域名，以及能终止 HTTPS 的 Nginx 或负载均衡。中国大陆云服务器请按服务商流程配置域名备案
- 按项目需要配置 Spug、百炼、即梦和高德。上线小程序时另外准备小程序 AppID 和合法请求域名

### GitHub Actions 部署

1. 在部署账号的服务器家目录建立 `~/nailtale-deploy`，把 `.env.docker.example` 复制为该目录的 `.env`，权限设为 `600`。填写真实 HTTPS 地址和独立随机密码。数据库连接串中的 `MYSQL_PASSWORD` 建议用十六进制随机字符串，避免 URL 保留字符。
2. 将 `deploy/receive.sh` 安装到服务器 `~/nailtale-deploy/receive-ci.sh`，设为部署账号可执行。为 CI 使用专用 SSH 密钥，在 `authorized_keys` 为这个公钥添加 `restrict,command="/绝对路径/nailtale-deploy/receive-ci.sh"` 选项。部署账号需能执行 Docker Compose。
3. 在 GitHub 仓库的 Actions Secrets 配置 `DEPLOY_HOST`、`DEPLOY_USER`、`DEPLOY_SSH_KEY`、`DEPLOY_KNOWN_HOSTS`，非默认端口时加 `DEPLOY_PORT`。从服务器可信来源核对主机公钥记录后填入 `DEPLOY_KNOWN_HOSTS`。
4. 在 `main` 手动运行 **CI and cloud deployment** 完成首发。CI 会检查用户端、管理端和后端，发布前会构建三张版本化镜像。容器或同源接口检查失败时，会恢复上次验证通过的应用版本。数据卷在发布之间复用。
5. 首发验证通过后，在 GitHub Actions Variables 将 `CD_ENABLED` 设为 `true`，后续提交到 `main` 会在 CI 通过后自动发布。

### 服务器直接启动

```bash
cp .env.docker.example .env
# 先填写 .env 中的 HTTPS 地址、数据库密码、管理员密码和 SECRET_KEY。
docker compose -p nailtale up -d --build --wait
docker compose ps
```

默认端口：

| 服务 | 端口 |
|---|---|
| API | 容器网络内的 8000 |
| 用户端 H5 | 127.0.0.1:8080 |
| 管理后台 | 127.0.0.1:8081 |
| MySQL / Redis / Qdrant | 仅容器网络，不对外 |

建议通过云服务器外层 Nginx 或负载均衡配置：

```text
h5.yourdomain.com    → http://127.0.0.1:8080（同域处理 /api/ 和 /media/）
admin.yourdomain.com → http://127.0.0.1:8081
```

微信小程序需要：

- HTTPS
- 已备案域名
- 将用户端 HTTPS 域名加入微信后台合法请求域名

> 不要将 MySQL、Redis、Qdrant 端口暴露到公网。

### 服务器安全基线

- 安全组只开放 22 / 80 / 443
- SSH 使用密钥登录，22 端口限制来源 IP
- 管理后台加固定 IP / VPN 白名单
- `.env` 不提交到代码仓库
- 备份 MySQL 数据和媒体卷。试戴原始手照和参考图保存在媒体卷中，站点代理只提供头像、帖子照片和试戴成品路径
- 管理后台独立 JWT，普通用户 token 不能调用管理 API

---

## 构建

### 用户端 H5

```powershell
cd frontend
npm run build:h5
```

输出：`frontend/dist/build/h5`

生产构建需要把 API 地址替换成线上域名：

```powershell
$env:VITE_API_BASE = "https://api.yourdomain.com/api/v1"
npm run build:h5
```

微信小程序同样使用 `VITE_API_BASE`：

```powershell
$env:VITE_API_BASE = "https://api.yourdomain.com/api/v1"
npm run build:mp-weixin
```

微信小程序只能请求 HTTPS 合法域名，不能使用 `127.0.0.1`。Docker 内的 H5 / 管理后台默认使用 `/api/v1`，由 Nginx 反向代理到 FastAPI。

### 微信小程序

```powershell
cd frontend
npm run build:mp-weixin
```

输出：`frontend/dist/build/mp-weixin`  
用微信开发者工具导入该目录即可预览。正式上线前还需要：

- 配置小程序 AppID
- 配置合法请求域名
- 真机调试自定义 tabBar、滚动、输入法和相册
- 接入微信内容安全检测

### App

uni-app 工程已包含 App 构建条件。后续使用 HBuilderX 或 DCloud 云打包生成 Android / iOS 安装包。需要补充相机、相册和隐私权限说明。

### 管理后台

```powershell
cd admin
npm run build
```

输出：`admin/dist`

---

## 后端 API 概览

```text
GET    /health
POST   /api/v1/auth/sms/send
POST   /api/v1/auth/sms/verify
POST   /api/v1/auth/password/login
POST   /api/v1/auth/password/reset
POST   /api/v1/auth/register
GET    /api/v1/users/me
GET    /api/v1/colors
GET    /api/v1/posts
GET    /api/v1/posts/{id}
POST   /api/v1/posts
POST   /api/v1/posts/{id}/like
POST   /api/v1/posts/{id}/favorite
POST   /api/v1/posts/{id}/comments
GET    /api/v1/looks
POST   /api/v1/looks
POST   /api/v1/tryon/jobs
GET    /api/v1/tryon/jobs
GET    /api/v1/assistant/threads
POST   /api/v1/assistant/threads
GET    /api/v1/assistant/threads/{id}
POST   /api/v1/assistant/threads/{id}/messages

POST   /api/v1/admin/auth/login
GET    /api/v1/admin/overview
GET    /api/v1/admin/users
PATCH  /api/v1/admin/users/{id}
GET    /api/v1/admin/posts
PATCH  /api/v1/admin/posts/{id}
GET    /api/v1/admin/comments
PATCH  /api/v1/admin/comments/{id}
GET    /api/v1/admin/reports
PATCH  /api/v1/admin/reports/{id}
GET    /api/v1/admin/colors
POST   /api/v1/admin/colors
PATCH  /api/v1/admin/colors/{id}
POST   /api/v1/admin/index/rebuild
GET    /api/v1/admin/audit-logs
```

---

## 演示素材与版权

- **附近页门店与地图**：定位取自设备，门店由 FastAPI 查询高德周边搜索。评分、人均和电话仅在高德返回时显示，查询使用的坐标不写入 MySQL。
- **社区演示内容**：8 篇来自小红书的公开美甲分享，封面仅保存在 `frontend/src/static/community/` 内用于内部演示；每张卡片和详情页均展示原作者昵称、`小红书` 标识和原帖链接。原作者包括 Cistusaa、G88818、yao瑶摇、辣炒小蚬子、江南甲铺中式美甲、小梨花。、一杯苹果茶、漫游世界。
- 这些内容**不是**平台自有内容，公开上线前必须逐篇取得授权或替换为已授权内容；不做自动抓取、不绕过登录或风控。

---

## 第一版的边界

这一版的目标是**把产品、界面和运营闭环先跑起来**，不是完整生产版本。当前明确边界：

### 前端

- 已接入 FastAPI 的社区流、作品详情、点赞、收藏、评论、发布、AI 会话和设计同步。
- 后端不可达时回退到本地种子数据，因此仍可离线展示和操作。
- 设计草稿、当前 Look 和 AI 本地历史仍主要保存在本地。
- 用户端支持手机号验证码登录和自动注册，本地作品与草稿按账号缓存。
- AI 对话使用百炼模型生成文本，社区作品仍通过关键词检索。
- 附近页支持高德网页地图和微信小程序原生地图，网页位置授权需要安全上下文。
- 社区里的 8 篇小红书内容仅用于内部视觉演示，已标注作者与来源，公开上线前需要替换为授权内容。

### 后端

- 本地已使用 MySQL 8.4.9 联调；生产 Compose 使用 MySQL 8.0；SQLite 仍保留为无依赖回退。
- Qdrant 已预留，但当前检索使用 SQL + 关键词演示，没有 embedding/index worker。
- 图片上传和对象存储签名接口尚未实现。
- 试戴/工作台相关 API 仍保留在后端作为历史兼容，但用户端已不再展示入口。
- 管理后台第一版只有一个超级管理员，无角色体系、无 TOTP。

### 已经打通的链路

```text
用户端社区加载  → FastAPI /posts
点赞 / 收藏 / 评论 → FastAPI → SQLite/MySQL
发布十指作品 → FastAPI /posts + /looks
AI 文字咨询 → FastAPI RAG → 返回作品卡片
保存设计 → FastAPI /looks
附近页 → 设备定位或手动选区 → FastAPI → 高德周边美甲门店
管理后台审核作品 / 修改颜色 → FastAPI → 用户端下一次加载生效
```

### 上线前必须补

1. 使用实际手机号验收短信送达和首次注册，完善个人资料及账号绑定。
2. 补充 embedding 和 reranker，并验收生产环境的模型调用。
3. 实现完整上传、对象存储、内容审核和异步 Worker。
4. 从 `create_all` 迁移到 Alembic，并做 MySQL 正式备份演练。
5. 增加微信登录、用户协议、隐私政策和内容安全。
6. 补 TOTP、多管理员、角色权限或至少后台 IP 白名单。
7. 微信小程序真机调试和 App 打包验收。

---

## 已验证

- `frontend/npm run type-check`：通过
- `frontend/npm run build:h5`：通过
- `frontend/npm run build:mp-weixin`：通过
- `admin/npm run build`：通过
- 单甲精修：打开、放大画布、线条面板、复制此指/其余九指、toast：Playwright 通过
- 社区：8 篇小红书演示内容、真实封面、作者/来源 badge、详情原帖链接：390×844 截图通过
- 用户端关键流程自动化：社区点赞、作品详情、同款创作、AI 推荐、十指编辑、发布、我的页状态，**全部通过**
- 前后端联调自动化：云端同步标识、后端作品流、点赞写入、评论写入、AI RAG 卡、远程发布、发布结果回读，**全部通过**
- 断网回退自动化：阻断 API 后社区/艺术卡/AI 仍能使用本地数据，**通过**
- 管理后台关键流程自动化：登录、用户额度、作品下架/恢复、颜色新增、审计日志，**全部通过**
- MySQL 8.4.9 本地联调：建表、种子、社区/AI/发布/评论/点赞读写，**通过**
- 管理后台 ↔ 用户端联动：新增颜色后用户创作台出现该色号；下架作品后用户社区不再展示，**通过**
- 后端 smoke test：健康检查、demo 登录、社区列表、`post.cover_url`、AI 消息，**通过**

---

## 下一步建议

按优先级：

1. 把社区作品的关键词检索升级为 Qdrant 向量检索
2. 附近真机定位联调、门店分页与详情
3. 补正式登录、对象存储上传、内容审核
4. 创建 Alembic 迁移并完成云 MySQL 预发部署
5. 微信小程序真机适配与内容安全
6. App 打包与上架
7. 管理后台补充 TOTP 与固定 IP 保护

---

## 文档

- [全模块产品与技术方案](docs/甲语NAILTALE-全模块产品与技术方案.md)
- [视觉方向 A 概念稿](design/甲语-视觉方向A.png)
