# Python 初学者智能辅助系统

这是一个 Vue + Spring Boot + MySQL + Python Agent HTTP 服务的 MVP 实现。Spring Boot 负责账号、JWT、角色权限和 agent 代理；聊天历史与学习画像由 agent 服务保存。

## 目录

- `frontend/`：Vue 3 + Vite 前端
- `backend/`：Spring Boot 3 后端
- `docker-compose.yml`：本地 MySQL 8

## 后端配置

默认配置在 `backend/src/main/resources/application.yml`：

- 后端端口：`8080`
- MySQL：`localhost:3306/python_ai_assistant`，默认账号密码 `root / 1234`
- Agent 地址：`AGENT_BASE_URL`，默认 `http://localhost:8000`
- 默认管理员：`admin / admin123456`

可通过环境变量覆盖：

```powershell
$env:MYSQL_USERNAME="root"
$env:MYSQL_PASSWORD="1234"
$env:AGENT_BASE_URL="http://localhost:8000"
$env:JWT_SECRET="replace-with-a-long-random-secret"
```

Agent 侧默认接口约定：

- `POST /chat`
- `GET /users/{userId}/sessions`
- `GET /users/{userId}/sessions/{sessionId}`
- `GET /users/{userId}/profile`

如果现有 agent 路径不同，修改 `AGENT_CHAT_PATH`、`AGENT_SESSIONS_PATH`、`AGENT_SESSION_DETAIL_PATH`、`AGENT_PROFILE_PATH` 即可。

## 运行

启动 MySQL：

```powershell
docker compose up -d mysql
```

如果使用你本地已有的 MySQL，可以直接执行建库建表脚本：

```powershell
mysql -h127.0.0.1 -P3306 -uroot -p1234 < database/schema.sql
```

启动后端：

```powershell
cd backend
mvn spring-boot:run
```

启动前端：

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

前端地址：`http://localhost:5173`

## API

前端只访问 Spring Boot：

- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/auth/me`
- `POST /api/chat`
- `GET /api/chat/sessions`
- `GET /api/chat/sessions/{sessionId}`
- `GET /api/profile/me`
- `GET /api/admin/users`
- `PATCH /api/admin/users/{userId}/status`

`POST /api/chat` 请求体：

```json
{
  "sessionId": "optional-session-id",
  "mode": "CHAT",
  "naturalLanguage": "请解释 Python 列表推导式",
  "code": "",
  "errorMessage": ""
}
```

代码纠错时 `mode` 使用 `CODE_REVIEW`，并填写 `code` 与可选 `errorMessage`。
