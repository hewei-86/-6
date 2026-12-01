# AI 一键穿戴 · 即梦 / Seedream 4.0 接入说明

## 功能

创作页顶部「AI 一键穿戴」上传两张图：

1. 自己的手照；
2. 美甲或美甲手参考图。

后端把两张图作为参考图提交给火山方舟（Ark）的即梦 / Seedream 4.0，生成一张保留原手型、肤色、甲缘、首饰、袖口、背景和光线的 3:4 上手图。生成成功后可以：

- 保存到「我的作品」；
- 发布到社区。

## 服务端配置

在 `backend/.env` 中配置：

```env
JIMENG_API_KEY=你的火山方舟 API Key
JIMENG_BASE_URL=https://ark.cn-beijing.volces.com/api/v3
JIMENG_MODEL=doubao-seedream-4-0-20260415
PUBLIC_BASE_URL=http://127.0.0.1:8000
```

Key 只保存在后端，不要写进 `frontend/.env.local`。

## 接口

- 生成：`POST {JIMENG_BASE_URL}/images/generations`
- 鉴权：`Authorization: Bearer {JIMENG_API_KEY}`
- 请求体：

```json
{
  "model": "doubao-seedream-4-0-20260415",
  "prompt": "保持第一张手照的手型、肤色、背景和光线，只把甲面换成第二张参考款……",
  "image": ["data:image/jpeg;base64,...", "data:image/jpeg;base64,..."],
  "size": "1536x2048",
  "response_format": "url",
  "watermark": false
}
```

- 同步返回 `data[0].url`，服务端立即下载到 `backend/media/ai-tryon/results/`，因为 Ark 返回的 URL 有效期约 24 小时。

## 业务接口

- `POST /api/v1/ai-tryon/jobs`：上传两张图并创建任务，扣 1 次生成额度。
- `GET /api/v1/ai-tryon/jobs/{id}`：查询任务状态。
- `GET /api/v1/ai-tryon/jobs`：当前用户最近任务。
- `POST /api/v1/ai-tryon/jobs/{id}/save`：保存为我的作品。
- `POST /api/v1/ai-tryon/jobs/{id}/publish`：创建作品并发布社区。

任务失败会自动退回额度。

## 常见错误

| Ark 返回 | 前端提示 / 处理 |
|---|---|
| `ModelNotOpen` | 即梦 / Seedream 图片模型未开通：请到火山方舟控制台开通「即梦AI-图片生成4.0」后重试 |
| `InvalidEndpointOrModel` / 404 | 即梦模型不可用：检查 `JIMENG_MODEL` 是否已开通并有权限 |
| 401 / 403 / AuthenticationError | API Key 无效或没有图片生成权限 |
| 额度 / 欠费 | 即梦账户额度不足或已欠费，请充值后重试 |

## 开通模型

当前 Key 属于火山方舟账号 `2135137004`，已开通并真实验证 `doubao-seedream-4-0-20260415`。一次典型生成约 30–35 秒，结果为 1536×2048、3:4，可正常保存到我的作品并发布社区。若换用其他项目 Key 后再次出现 `ModelNotOpen`，请确认 Key 所属项目已开通同一模型，或改用控制台给出的 Endpoint ID。

## 代码位置

- `backend/app/config.py`：`JIMENG_*` 配置。
- `backend/app/ai_tryon_service.py`：Ark 同步生成、下载结果、额度退回。
- `backend/app/routers/ai_tryon.py`：任务 / 保存 / 发布接口。
- `frontend/src/components/views/AiTryOnSheet.vue`：上传、状态、结果、保存/发布。
- `frontend/src/components/views/StudioView.vue`：创作页入口。

## 限制

- 输入图目前保存在本地磁盘，生产应换对象存储并增加清理、内容安全审核。
- 小程序图片选择、上传和长任务轮询尚未真机验收。
- 生成的图仍需人工审核后才能作为公开社区内容。
