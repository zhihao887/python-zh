# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

Python 初学者智能辅助系统。Vue 3 前端 + Spring Boot 后端 + Python Agent 服务 + MySQL。

- `frontend/`：Vue 3 + Vite 前端，运行在 5173 端口
- `backend/`：Spring Boot 3 后端，运行在 8080 端口
- Python Agent 服务：FastAPI，在 8000 端口（由 docker-compose 管理）
- `database/schema.sql`：建库建表脚本

## 常用命令

### 前端

```powershell
cd frontend
npm.cmd install
npm.cmd run dev      # 开发服务器
npm.cmd run build    # 生产构建
```

### 后端

```powershell
cd backend
mvn spring-boot:run  # 开发运行
mvn package          # 打包
```

### Docker

```powershell
docker compose up -d mysql          # 启动 MySQL
docker compose up -d                # 启动全部服务
docker compose down                 # 停止全部服务
```

### 数据库初始化

```powershell
mysql -h127.0.0.1 -P3306 -uroot -p1234 < database/schema.sql
```

## 架构说明

### 前端技术栈

- Vue 3 + Pinia（状态管理）+ Vue Router
- Python 代码执行：使用 Pyodide（WebAssembly Python）在浏览器端运行 Python
- 代码编辑器：CodeMirror 6 with Python 语言支持
- UI 组件：自定义 CSS（无 UI 框架）

### 前端路由

路由文件：`frontend/src/router/index.js`

- `/` - MainHome（公开）
- `/login` - LoginView（公开）
- `/learn` - LearnView（需登录）
- `/practice` - PracticeView（需登录）
- `/chat` - StudentHome（需登录）
- `/resources` - ResourcesView（需登录）
- `/admin/users` - AdminUsers（需管理员角色）
- `/admin/learning` - AdminLearningView（需管理员角色）

### 后端技术栈

- Spring Boot 3.3.5 + Spring Security + JPA
- JWT 认证（有效期可通过 `JWT_EXPIRATION_MINUTES` 配置）
- MySQL 数据库

### 后端 API 设计

- 认证：`/api/auth/*`（登录、注册、当前用户）
- 聊天：`/api/chat/*`（聊天会话、消息历史）
- 学习：`/api/learning/*`（学习模块、任务进度、成就）
- 管理：`/api/admin/*`（用户管理、学习数据管理）
- 个人信息：`/api/profile/*`

### Agent 代理模式

后端作为代理，前端不直接访问 Agent 服务。后端转发请求到 Python Agent：
- `POST /agent/chat` - 聊天
- `GET /users/{userId}/sessions` - 会话列表
- `GET /users/{userId}/sessions/{sessionId}` - 会话详情
- `GET /users/{userId}/profile` - 学习画像

### 数据流

```
前端 → Spring Boot → Python Agent Service
              ↓
           MySQL
```

学习数据（模块、任务、成就）和账号信息存在 MySQL；聊天历史和学习画像由 Agent 服务保存。

## 配置说明

### 后端环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `MYSQL_USERNAME` | root | MySQL 用户名 |
| `MYSQL_PASSWORD` | 1234 | MySQL 密码 |
| `AGENT_BASE_URL` | http://localhost:8000 | Agent 服务地址 |
| `JWT_SECRET` | - | JWT 密钥（必须设置） |
| `DEFAULT_ADMIN_PASSWORD` | admin123456 | 默认管理员密码 |

### 前端环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `VITE_API_BASE_URL` | '' | API 基础 URL |

## 数据库

- `backend/src/main/resources/application.yml` 中 `ddl-auto: update`，启动时自动更新表结构
- 初始管理员账号：`admin / admin123456`