# 智慧医疗辅助决策系统

一个基于 DeepSeek 大模型的智慧医疗辅助决策系统，支持本地开发、免费部署到 Render，通过网页地址即可分享给他人使用。

## 项目特点

- **接入 DeepSeek API**：使用 DeepSeek 大模型（默认 `deepseek-chat`）生成结构化诊疗建议。
- **网页地址共享**：可一键部署到 Render，获得 `https://xxx.onrender.com` 地址分享给他人。
- **数据库可切换**：本地开发用 SQLite，生产部署自动使用 Render 免费 PostgreSQL。
- **PyCharm 友好**：前后端均为标准项目结构，可直接用 PyCharm 打开运行。
- **API Key 安全**：Key 保存在服务器环境变量中，前端只能看到掩码。

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | Vue 3 + Vite + Element Plus + Axios |
| 后端 | Python + FastAPI + SQLAlchemy 2.0 |
| 数据库 | SQLite（本地）/ PostgreSQL（生产） |
| 大模型 | DeepSeek API |
| 免费部署 | Render（Web Service + PostgreSQL） |

## 目录结构

```
medical-ai-assistant/
├── backend/              # FastAPI 后端
│   ├── app/
│   │   ├── main.py       # 应用入口
│   │   ├── models.py     # 数据库模型
│   │   ├── schemas.py    # Pydantic 数据校验
│   │   ├── routers/      # API 路由
│   │   └── services/     # DeepSeek 调用封装
│   ├── requirements.txt
│   ├── .env.example
│   ├── Procfile
│   └── runtime.txt
├── frontend/             # Vue3 前端
│   ├── src/
│   │   ├── views/        # 页面
│   │   ├── components/   # 组件
│   │   ├── api/          # 接口封装
│   │   └── router/       # 路由
│   ├── package.json
│   └── dist/             # 构建产物
├── data/                 # SQLite 数据库文件（本地运行后生成）
├── render.yaml           # Render 一键部署配置
├── PRODUCT.md            # 产品战略文档
├── DESIGN.md             # 设计系统文档
└── README.md             # 本文件
```

## 环境要求

1. Python 3.10 或更高版本
2. Node.js 18 或更高版本
3. DeepSeek API Key（在 https://platform.deepseek.com 申请）

## 本地运行

### 1. 配置环境变量

复制示例配置文件到项目根目录：

```bash
cp backend/.env.example .env.local
```

编辑项目根目录的 `.env.local`：

```env
# 认证
SECRET_KEY=任意一串随机字符用于JWT签名

# 数据加密（患者姓名、电话等敏感字段）
ENCRYPTION_KEY=另一串随机字符用于对称加密

# 本地模型（推荐，数据不出院）
LOCAL_MODEL_ENABLED=true
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:7b

# 云端模型（备用，数据会发送到公网）
CLOUD_MODEL_ENABLED=false
DEEPSEEK_API_KEY=sk-你的Key
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat

# 默认优先使用本地模型
DEFAULT_MODEL_SOURCE=local
```

> `SECRET_KEY` 用于用户登录 Token 签名，`ENCRYPTION_KEY` 用于患者敏感字段对称加密。生产环境请使用复杂随机字符串，且不要泄露。

### 2. 注册第一个账号

启动后端后，调用注册接口创建第一个用户：

```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"123456"}'
```

然后在登录页用 `admin / 123456` 登录。

### 3. 启动后端

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. 启动前端

另开一个终端：

```bash
cd frontend
npm install
npm run dev
```

浏览器访问 http://localhost:5173 即可使用。

## PyCharm 中运行

### 后端

1. 用 PyCharm 打开 `D:/demo/medical-ai-assistant/backend`。
2. 进入 **File → Settings → Project → Python Interpreter**，选择或创建虚拟环境。
3. 安装 `requirements.txt` 中的包。
4. 右键 `app/main.py` → **Run**，或配置 Uvicorn 运行参数。
5. 在项目根目录的 `.env.local` 中填入 `DEEPSEEK_API_KEY` 和 `SECRET_KEY`。

### 前端

1. 用 PyCharm 打开 `D:/demo/medical-ai-assistant/frontend`（或整个根目录）。
2. 在 Terminal 中执行 `npm install`。
3. 执行 `npm run dev` 启动开发服务器。

## 免费部署到 Render（获得网页地址）

### 方式一：GitHub + Render Blueprint（推荐）

1. 在 GitHub 新建一个仓库，把本项目代码推上去。
2. 注册/登录 [Render](https://render.com)，点击 **New + → Blueprint**。
3. 选择你的 GitHub 仓库，Render 会读取 `render.yaml` 自动创建：
   - 一个免费 Web Service
   - 一个免费 PostgreSQL 数据库
4. 部署完成后，进入 Web Service 的 **Environment** 标签页，添加环境变量：
   - `SECRET_KEY` = 一串随机字符（用于登录 Token 签名）
   - `ENCRYPTION_KEY` = 一串随机字符（用于患者敏感字段加密）
   - `DEEPSEEK_API_KEY` = 你的 DeepSeek Key（如启用云端模型）
5. 重新部署，等待完成后点击 Render 给出的 `https://xxx.onrender.com` 链接。
6. 第一次使用需要注册账号：访问 `https://xxx.onrender.com/api/auth/register`，用 curl 或 Postman 调用：
   ```bash
   curl -X POST https://xxx.onrender.com/api/auth/register \
     -H "Content-Type: application/json" \
     -d '{"username":"admin","password":"123456"}'
   ```
7. 用注册的账号登录后，即可使用系统。把这个链接发给任何人，对方都能打开并使用。

### 免费版限制

- Web Service：15 分钟无访问会进入休眠，首次访问需等待 30 秒左右唤醒。
- PostgreSQL：免费数据库 90 天后会过期，到期前需要导出/迁移数据。
- 如果需要 24 小时在线或更大数据库，需要升级到付费方案。

### 方式二：手动创建

1. 在 Render 创建 **PostgreSQL** 数据库，复制 `Internal Database URL`。
2. 创建 **Web Service**，选择 Python 运行时：
   - Build Command: `pip install -r backend/requirements.txt && cd frontend && npm install && npm run build`
   - Start Command: `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
3. 在 Environment 中设置：
   - `DATABASE_URL` = 数据库 Internal URL
   - `SECRET_KEY` = 一串随机字符
   - `ENCRYPTION_KEY` = 一串随机字符
   - `DEEPSEEK_API_KEY` = 你的 Key（如启用云端模型）
   - `DEEPSEEK_BASE_URL` = `https://api.deepseek.com`
   - `DEEPSEEK_MODEL` = `deepseek-chat`

## 核心功能

- **患者管理**：增删改查患者基本信息、过敏史、既往史。
- **病例管理**：为每位患者录入主诉、现病史、生命体征、体格检查、辅助检查。
- **AI 辅助诊断**：调用 DeepSeek 模型，生成结构化建议：
  - 鉴别诊断
  - 建议检查
  - 处理建议
  - 警示信号
- **系统设置**：配置 DeepSeek API Key、服务地址、模型名称。

## 重要声明

本系统所有 AI 输出均为**辅助建议**，不能替代执业医师的专业判断和最终诊疗决策。系统开发者不对基于本建议做出的医疗行为承担任何责任。

## 常见问题

**Q：前端提示 "Network Error"？**
A：请确认后端已启动（http://localhost:8000），且 vite.config.js 中的 proxy 配置正确。

**Q：AI 建议生成失败？**
A：请确认 `DEEPSEEK_API_KEY` 已正确配置；可在「系统设置」中查看掩码是否已保存。

**Q：如何换模型？**
A：在「系统设置」中修改模型名，如 `deepseek-reasoner`。

**Q：生产环境数据库如何迁移？**
A：首次部署时 FastAPI 会自动建表。后续如需变更表结构，建议引入 Alembic 迁移工具。
