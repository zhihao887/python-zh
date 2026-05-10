# 多智能体教育服务

基于 FastAPI + LangChain + LangGraph 构建的 Python 多智能体微服务，用于教育和编程辅助。

## 架构设计

### 智能体系统
- **1 个分析智能体** - 意图识别和智能体路由
- **4 个专用智能体**：
  - QA 智能体 - 学习问答
  - Debug 智能体 - 代码错误分析与修复
  - Hint 智能体 - 渐进式练习提示
  - Personalized 智能体 - 跨会话检索增强总结

### 存储设计
- **原始层** - 存储完整交互单元（query、code、error、answer 分开存储）
- **结构化层** - 提取的业务信息，通过 `raw_id` 关联原始层
- **向量索引** - 基于结构化字段构建，用于语义搜索

### 个性化智能体两阶段检索
1. **第一阶段**：结构化粗检索（按 topic、agent_type、error_type）
2. **第二阶段**：候选集内向量细粒度检索 + 加权重排序

## 项目结构

```
multi_agent_service/
├── app/
│   ├── main.py              # FastAPI 入口
│   ├── config.py            # 配置
│   ├── api/routes.py        # API 路由
│   ├── schemas/             # Pydantic 模型
│   ├── graph/
│   │   ├── builder.py       # LangGraph 构建器
│   │   ├── router.py        # 智能体路由
│   │   └── nodes/           # 图节点
│   ├── agents/              # 智能体实现
│   ├── prompts/             # 提示词模板
│   ├── services/            # 业务逻辑
│   ├── repositories/        # 数据访问层
│   └── utils/               # 工具函数
├── tests/
├── requirements.txt
└── README.md
```

## 安装部署

### 1. 创建虚拟环境

```bash
cd multi_agent_service
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置环境变量

创建 `.env` 文件：

```env
DEEPSEEK_API_KEY=your_api_key
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
DATABASE_URL=sqlite+aiosqlite:///./data/multi_agent.db
```

### 4. 启动服务

```bash
python -m app.main
```

或使用 uvicorn：

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## API 使用

### POST /agent/chat

```bash
curl -X POST http://localhost:8000/agent/chat \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "u001",
    "message": "我这个for循环为什么报错？",
    "code": "for i in range(5)\nprint(i)",
    "error_message": "SyntaxError: expected \"'\""
  }'
```

### 响应格式

```json
{
  "status": "success",
  "agent_type": "debug",
  "intent": "code_debug",
  "answer": "你的for语句后面少了一个冒号...",
  "detail": {
    "error_type": "SyntaxError",
    "root_cause": "...",
    "fix_suggestion": "...",
    "fixed_code": "for i in range(5):\n    print(i)",
    "prevention_tip": "..."
  },
  "trace": {
    "used_agents": ["analyzer", "debug"]
  }
}
```

## 测试

```bash
pytest tests/ -v
```

## 重排评分公式

个性化智能体使用加权评分公式：

```
Score = 0.50 * S_sem      # 向量余弦相似度
      + 0.20 * S_topic    # 主题匹配
      + 0.10 * S_error    # 错误类型匹配
      + 0.05 * S_agent    # 智能体类型匹配
      + 0.05 * S_time     # 时间衰减
      + 0.10 * S_status   # 问题状态/薄弱点信号
```

## 意图类型
- `learning_qa` - 学习问答
- `code_debug` - 代码调试
- `exercise_hint` - 练习提示
- `personalized_summary` - 个性化总结

## 智能体类型
- `qa` - QA 智能体
- `debug` - Debug 智能体
- `hint` - Hint 智能体
- `personalized` - 个性化智能体