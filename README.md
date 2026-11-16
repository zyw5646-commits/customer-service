[README.md](https://github.com/user-attachments/files/34915078/README.md)
# 电商小二客服服务

电商小二的客服后端。服务接收买家端的客服消息，按用户管理会话和聊天记录，并将 AI 模式下的连续消息归入轮次，供后台 Worker 处理。

## 运行环境

- Python 3.12 或更高版本
- `uv` 用于管理 Python 环境和项目依赖
- PostgreSQL 用于保存会话、消息、轮次、工单和待推送事件

## 本地启动

在项目根目录安装依赖并生成本地配置。以下命令适用于 Windows PowerShell。

```powershell
uv sync
if (-not (Test-Path -LiteralPath '.env')) {
    Copy-Item -LiteralPath '.env.example' -Destination '.env'
}
```

如果已有 `.env`，直接编辑现有文件。配置项以 `.env.example` 为参考。

| 配置项 | 用途 |
| --- | --- |
| `DATABASE_URL` | PostgreSQL 连接地址。数据库部署在虚拟机时，使用实际的虚拟机 IP 和端口。 |
| `JWT_SECRET` | 校验电商服务签发的用户令牌。两边使用相同的签名密钥，算法为 `HS256`。 |
| `CORS_ORIGINS` | 允许访问客服 API 的前端来源，例如 `["http://localhost:5173"]`。 |
| `AI_SERVICE_URL` | Worker 调用的 AI 服务地址，例如 `http://127.0.0.1:8002`。 |
| `INTERNAL_SERVICE_TOKEN` | Worker 调用 AI 内部接口时使用的服务令牌。 |

数据库连接地址格式如下。将占位密码替换成实际值。

```dotenv
DATABASE_URL=postgresql+psycopg://customer_service:YOUR_PASSWORD@127.0.0.1:5432/customer_service
```

首次运行时，先在 PostgreSQL 中创建 `customer_service` 数据库。**只在新建的空数据库中运行下面的初始化脚本**，它会删除并重建已有的客服业务表。

```powershell
uv run python -m atguigu.infrastructure.init_db
```

启动客服服务后，在浏览器打开 [Swagger UI](http://127.0.0.1:8000/docs)。

```powershell
uv run python -m atguigu.main
```

## 接口

聊天接口要求普通用户身份。客户端在电商端登录后，把取得的访问令牌放进 `Authorization: Bearer <access_token>` 请求头。使用 Swagger 时，可通过 **Authorize** 输入令牌。

| 方法 | 路径 | 用途 |
| --- | --- | --- |
| `POST` | `/api/v1/chat/messages` | 接收用户消息，根据 `message_id` 去重。 |
| `GET` | `/api/v1/chat/history` | 查询当前用户的聊天记录，返回当前会话 ID、会话模式和消息列表。 |

发送文本消息时，请求体如下。每条新消息需要独立的 `message_id`，重试同一条消息时沿用原 ID。

```json
{
  "message_id": "msg_001",
  "type": "text",
  "content": { "text": "帮我查一下物流" }
}
```

## 代码结构

| 路径 | 职责 |
| --- | --- |
| `atguigu/main.py` | 启动 FastAPI 客服服务。 |
| `atguigu/app/routers/chat.py` | 接收发送消息和查询历史的请求。 |
| `atguigu/app/services/chat.py` | 处理消息去重、会话管理、历史查询和轮次。 |
| `atguigu/app/models/models.py` | 定义会话、消息、轮次、工单和发件箱的数据模型。 |
| `atguigu/infrastructure/db.py` | 创建异步数据库引擎和会话工厂。 |
| `atguigu/worker/ai.py` | AI Worker 的入口，包含轮次领取、AI 请求和结算的调用流程。 |
| `atguigu/mock_ai/app.py` | 提供本地联调用的模拟 AI 接口。 |

AI 模式下，用户消息会先入库。AI Worker 领取超过收集截止时间的轮次，记录消息快照，再把本轮输入和历史消息交给 AI 服务。结算时用快照检查用户是否在等待期间补发了消息。
