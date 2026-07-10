# 后端说明

## 技术栈

- Python 3.10+
- FastAPI
- SQLAlchemy 2.0
- SQLite（本地开发）/ PostgreSQL（生产部署）
- DeepSeek API

## 本地运行

### 1. 配置环境变量

```bash
cp .env.example .env.local
```

编辑 `.env.local`，填入你的 DeepSeek API Key：

```env
DEEPSEEK_API_KEY=sk-你的Key
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
```

### 2. 安装依赖并启动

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

### PyCharm 中运行

1. 用 PyCharm 打开 `backend` 文件夹。
2. 在 Settings → Project → Python Interpreter 中选择或创建虚拟环境。
3. 安装 `requirements.txt` 中的包。
4. 右键 `app/main.py` → Run，或配置 Uvicorn 运行参数。

## 数据库

- 本地默认使用 SQLite，数据库文件位于项目根目录 `data/medical_ai.db`。
- 生产环境通过环境变量 `DATABASE_URL` 自动切换为 PostgreSQL。
- 首次启动会自动建表（生产环境建议后续引入 Alembic 管理迁移）。

## API 文档

启动后访问：http://localhost:8000/docs

## 生产部署

参考项目根目录 `README.md` 中的 Render 部署说明。
