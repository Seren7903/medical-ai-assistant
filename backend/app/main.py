import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path

from app.database import engine, Base
from app.routers import patients, cases, diagnosis, settings, auth


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时创建所有数据库表（开发环境便利，生产环境建议用 Alembic）
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="智慧医疗辅助决策系统",
    description="基于 DeepSeek 大模型的医疗辅助决策后端 API",
    version="1.1.0",
    lifespan=lifespan,
)

# 允许前端跨域访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(auth.router)
app.include_router(patients.router)
app.include_router(cases.router)
app.include_router(diagnosis.router)
app.include_router(settings.router)

# 生产环境：挂载前端构建产物
BASE_DIR = Path(__file__).resolve().parent.parent.parent
frontend_dist = BASE_DIR / "frontend" / "dist"
if frontend_dist.exists():
    app.mount("/assets", StaticFiles(directory=frontend_dist / "assets"), name="assets")

    @app.get("/{full_path:path}")
    async def serve_frontend(full_path: str):
        # API 路由已经在上面注册，这里只处理前端路由
        index_file = frontend_dist / "index.html"
        if index_file.exists():
            return FileResponse(index_file)
        return {"detail": "Frontend not built"}


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run("app.main:app", host="0.0.0.0", port=port, reload=True)
