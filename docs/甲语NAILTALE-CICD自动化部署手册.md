# 甲语 NAILTALE · CI/CD 自动化部署手册

面向本项目当前实现：GitHub Actions 负责 CI，SSH 推包 + 服务器侧 `release.sh` 负责发布，nginx 负责公网入口。

> 手册里的密码、密钥一律用占位符，实际值只存在两处：服务器 `~/nailtale-deploy/.env` 和 GitHub 仓库 Secrets。不要提交进 Git。

---

## 0. 整体链路

```
本地 git push main
      │
      ▼
GitHub Actions ──┬─ frontend：type-check + 单测 + build:h5 + build:mp-weixin
                 ├─ admin   ：build
                 └─ backend ：依赖 + unittest + 部署脚本语法/compose 校验
      │ 三者全绿 + CD_ENABLED=true
      ▼
deploy job：git archive 打包 → ssh 推给服务器
      │
      ▼
服务器 receive-ci.sh（强制命令）→ releases/<sha>.xxxxxx
      │
      ▼
release.sh：build → up --wait → smoke 探针 → 软链切换（失败自动回滚）
      │
      ▼
nginx 80 → web:8080 / 8081 → admin:18081
```

关键设计：**构建在服务器上做，产物不落地到 Git**；**每次发布一个新目录，软链指向当前版本**；**失败自动回滚**。

---

## 1. 云端一次性配置

### 1.1 服务器选型与基础

- 阿里云 ECS，Alibaba Cloud Linux 3，2 核 4G 起步（本项目实测 3.5G 内存可跑六个容器）
- 系统盘 40G 够用，但 `releases/` 会累积，需要定期清理
- 记录公网 IP，后面 CI 的 `DEPLOY_HOST` 要用

### 1.2 安装 Docker

```bash
sudo dnf install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin
sudo systemctl enable --now docker
docker --version && docker compose version
```

### 1.3 建部署目录与环境变量

```bash
mkdir -p /root/nailtale-deploy/releases
chmod 700 /root/nailtale-deploy
cd /root/nailtale-deploy
vi .env          # 参考 .env.docker.example
chmod 600 .env
```

`.env` 必填项（缺一个容器就起不来，compose 里是 `:?` 强校验）：

```bash
MYSQL_PASSWORD=...
MYSQL_ROOT_PASSWORD=...
SECRET_KEY=...            # production 下要求足够长，建议 64 位随机串
ADMIN_PASSWORD=...        # 只影响首次建号，见 §5 第 3 条
PUBLIC_BASE_URL=http://<公网IP>
CORS_ORIGINS=http://<公网IP>,http://<公网IP>:8081
```

可选项（缺则为空，相关功能降级）：

```bash
SPUG_SMS_URL=...                    # 短信验证码
QWEN_API_KEY / QWEN_BASE_URL / QWEN_MODEL
JIMENG_API_KEY / JIMENG_BASE_URL / JIMENG_MODEL
AMAP_WEB_SERVICE_KEY=...            # 服务端查附近门店（Web服务类型 key）
VITE_AMAP_KEY=...                   # 前端画地图（Web端 JS API 类型 key）
VITE_AMAP_SECURITY_CODE=...         # 与上一个 key 配套的安全密钥
```

> 两种高德 key 类型不能互换：JS API key 调不了 Web 服务接口，Web 服务 key 画不了地图。

### 1.4 配置 CI 专用的 SSH 入口

生成一对专供 CI 的密钥（本地生成，公钥放服务器）：

```bash
ssh-keygen -t ed25519 -f ~/.ssh/deploy_ci -N ""
cat deploy_ci.pub
```

服务器侧写进 `authorized_keys`，并**锁死为只能执行一个脚本**：

```
restrict,command="/root/nailtale-deploy/receive-ci.sh" ssh-ed25519 AAAA... ci@github
```

`restrict` 关掉端口转发/X11/agent 转发，`command=` 让这把钥匙拿不到 shell。脚本内部还会校验 `SSH_ORIGINAL_COMMAND` 必须是 `deploy <40位sha>`。

同时准备 `known_hosts` 内容（防止 CI 连到假服务器）：

```bash
ssh-keyscan -p 22 <公网IP> 2>/dev/null
```

### 1.5 入口 nginx（宿主层，不是容器里的）

```nginx
# /etc/nginx/nginx.conf 的 http 块内 server
server {
    listen 80;
    server_name _;
    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

```nginx
# /etc/nginx/conf.d/nailtale-admin.conf
server {
    listen 8081;
    server_name _;
    client_max_body_size 32m;
    location / {
        proxy_pass http://127.0.0.1:18081;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

管理端已有后台 JWT 登录，nginx 层不要再叠 Basic 认证，否则每次访问要输两遍密码。

```bash
nginx -t && systemctl reload nginx
```

### 1.6 安全组 / 域名

- 入方向放行：`80`（必须）、`8081`（管理端，建议只放自己的 IP）
- `3306 / 6379 / 6333` 绝对不要放行，只走容器内网
- 大陆 ECS 用域名访问 80/443 **必须备案**，否则被拦截；纯 IP 访问不受影响
- 用域名后 `PUBLIC_BASE_URL`、`CORS_ORIGINS` 要同步改，并重启 api

---

## 2. 本地配置

### 2.1 环境版本对齐 CI

| 组件 | CI 用的版本 | 说明 |
|---|---|---|
| Node | 22 | `frontend`、`admin` 都用它构建 |
| Python | 3.12 | `backend` 依赖按 3.12 编译 |
| Docker | 任意近期版本 | 只有服务器需要，本地可选 |

本机装 Python 3.14 也能跑，但和 CI 不一致时可能出现依赖差异，建议对齐。

### 2.2 远程地址与凭据

仓库里的 **deploy key 是只读的**，用它 push 会报：

```
Permission to xxx.git denied to deploy key
```

所以本地推送走 HTTPS + gh 凭据：

```bash
git remote set-url origin https://github.com/<owner>/<repo>.git
gh auth login            # 已登录过可跳过
gh auth setup-git
git push origin main
```

推送时若需要代理，先设置环境变量：

```powershell
$env:HTTPS_PROXY="http://127.0.0.1:7897"
```

### 2.3 GitHub 仓库配置

**Secrets（Settings → Secrets and variables → Actions）**

| 名称 | 内容 |
|---|---|
| `DEPLOY_HOST` | 服务器公网 IP |
| `DEPLOY_USER` | `root` |
| `DEPLOY_PORT` | 可选，默认 22 |
| `DEPLOY_SSH_KEY` | `deploy_ci` **私钥全文** |
| `DEPLOY_KNOWN_HOSTS` | `ssh-keyscan` 的输出 |

**Variables**

| 名称 | 值 | 作用 |
|---|---|---|
| `CD_ENABLED` | `true` | 自动发布总开关；改 `false` 后 push 只跑 CI |

`send.sh` 会强校验前四项非空，缺任何一个 deploy 直接失败。

---

## 3. 流水线原理

### 3.1 触发

`.github/workflows/ci-cd.yml`

- `pull_request`：只跑 CI
- `push` 到 `main`：CI + 部署（需 `CD_ENABLED=true`）
- `workflow_dispatch`：手动发布，可指定分支

部署 job 的并发组 `nailtale-production` 且 `cancel-in-progress: false`，保证不会两个发布同时写同一套容器。

### 3.2 传输

`deploy/send.sh`：

```bash
git archive --format=tar.gz "$GITHUB_SHA" \
  docker-compose.yml backend frontend admin deploy |
ssh ... "deploy $GITHUB_SHA"
```

含义：

- 用 `git archive`，**只打包已提交内容**，未 commit 的改动不会被部署
- 只带 5 个路径，`.git`、`node_modules`、`.env` 都不进包
- 私钥写到临时目录、`umask 077`、脚本退出即删除

### 3.3 服务器发布

`receive.sh` 解包到 `releases/<sha>.随机后缀`，再调 `release.sh`：

1. `flock` 加锁，串行发布
2. `docker compose config --quiet` 校验
3. `build --pull api / web / admin` —— 此时旧容器仍在服务，用户无感
4. `up -d --no-build --wait --timeout 180` —— 等健康检查通过
5. smoke 三个探针：`web /`、`web /api/v1/colors`、`admin /`，每个最多重试 8 次、间隔 2 秒
6. `mv -Tf` 原子切换 `current` 软链
7. 任一步失败：把上一个 releases 目录重新 `up` 起来并复测；没有上一个版本则停掉服务，宁可不可用也不留半残

---

## 4. 日常操作

### 4.1 发版（最常用）

```bash
git add -A
git commit -m "feat: xxx"
git push origin main
```

去 Actions 看三个 CI 是否绿，绿了自动进 deploy。全程约 4-8 分钟。

### 4.2 只改了 `.env`

不需要走 CI，`.env` 不在包里。改完在服务器执行：

```bash
cd /root/nailtale-deploy
docker compose --project-name nailtale --env-file .env \
  --file current/docker-compose.yml up -d
```

### 4.3 改了前端构建期变量（`VITE_*`）

这类变量是**编译进产物**的，不是运行时读取。改完 `.env` 后必须重建镜像：

```bash
cd /root/nailtale-deploy
docker compose --project-name nailtale --env-file .env \
  --file current/docker-compose.yml build web
docker compose --project-name nailtale --env-file .env \
  --file current/docker-compose.yml up -d --no-build web
```

重启容器不算，必须 `build`。

### 4.4 回滚

```bash
cd /root/nailtale-deploy
ls -1 releases/                     # 找上一个版本
ln -sfn /root/nailtale-deploy/releases/<上一个sha>.xxxx current-new
mv -Tf current-new current
docker compose --project-name nailtale --env-file .env --file current/docker-compose.yml up -d
```

镜像还在本地，所以是秒级，不用重新 build。

### 4.5 健康检查

```bash
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8080/
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8080/api/v1/colors
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:18081/
docker ps --format '{{.Names}}|{{.Status}}|{{.Ports}}'
```

---

## 5. 常见故障对照表

| 现象 | 原因 | 处理 |
|---|---|---|
| `Permission ... denied to deploy key` | 本地 SSH 用的是只读 deploy key | 改 HTTPS + `gh auth setup-git` |
| CI 报 `ssh-private-key argument is empty` | 缺 `DEPLOY_SSH_KEY` | 补 Secrets |
| push 了但服务器没更新 | 改动没 commit，或 `CD_ENABLED≠true` | 提交后重推；检查 Variables |
| 后台密码不对 | `ADMIN_PASSWORD` 只在建号时生效 | 见下方重置命令 |
| 前端地图空白 | 缺 `VITE_AMAP_KEY`，或 key 类型/白名单不对 | 见 §5.2 |
| 短信 502 | Spug 返回 IP 不在白名单（HTTP 200 + code 403） | Spug 后台加服务器 IP，等 60 秒 |
| 8081 公网打不开 | 阿里云安全组没放行 | 加入方向规则 TCP 8081 |
| 定位一直失败 | 纯 HTTP 非安全上下文，浏览器禁用 geolocation | 换 HTTPS，或改为手动搜索地区 |

### 5.1 重置管理员密码

```bash
docker exec -i nailtale-api python - <<'PY'
from app.db import SessionLocal
from app.models import AdminUser
from app.security import hash_password
db = SessionLocal()
a = db.query(AdminUser).filter(AdminUser.username == "admin").first()
a.password_hash = hash_password("新密码")
a.status = "active"
db.commit()
print("ok")
PY
```

### 5.2 地图不显示的三步排查

1. 看地址栏：`v-if="mapCenter"`，**必须先搜索地区或定位成功，地图才会创建**
2. 看控制台报错：`INVALID_USER_DOMAIN`（白名单）、`INVALID_USER_SCODE`（安全密钥不匹配）、`INVALID_USER_KEY`（key 失效）
3. 确认 key 平台是「Web端(JS API)」，域名白名单填纯 IP 或纯域名（不带 `http://`、端口、路径）

---

## 6. 维护与安全清单

- [ ] `releases/` 保留最近 2-3 个版本，其余删除（每个都含完整代码）
- [ ] `.env` 权限保持 `600`，且永远不在 Git 里（`git log --all -- "*.env"` 应为空）
- [ ] 仓库建议设为 private；当前是 public，任何 key 泄露都会被公开检索
- [ ] 所有出现在聊天/文档里的 key 都应轮换，并在控制台绑定 IP 与额度
- [ ] `deploy_ci` 私钥只存在本机 `~/.ssh` 与 GitHub Secrets，不要复制到别处
- [ ] 管理端 8081 尽量只放自己的 IP，或改用 SSH 隧道：`ssh -L 18081:127.0.0.1:8081 root@<公网IP>`
- [ ] 数据库不要做公网端口映射，备份用 `docker exec nailtale-mysql mysqldump`

---

## 7. 首次上线检查单

按顺序核对，全部通过即为可交付状态：

1. `docker ps` 六个容器 Up（mysql healthy）
2. 公网 `http://IP/` 返回 200 且是 H5 首页
3. `http://IP/api/v1/colors` 返回 JSON
4. 管理端能登录，能读到数据
5. 短信能发出（Spug 白名单已配）
6. 附近搜索能返回门店（`POST /api/v1/nearby/salons` 200）
7. AI 试穿能出图（`JIMENG_API_KEY` 有效）
8. 推一次空提交，确认 CI 自动跑到服务器
