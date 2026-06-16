from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from pathlib import Path
import uvicorn

from app.config import get_settings
from app.database import get_db, init_db
from app.api import projects, auth

settings = get_settings()

# 创建 FastAPI 应用
app = FastAPI(
    title="AI Video Generator API",
    description="智能视频内容创作助手 API",
    version="1.0.0",
    debug=settings.debug,
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化存储目录
storage_path = Path(settings.storage_path)
storage_path.mkdir(parents=True, exist_ok=True)
(storage_path / "videos").mkdir(exist_ok=True)
(storage_path / "images").mkdir(exist_ok=True)
(storage_path / "audio").mkdir(exist_ok=True)

# 挂载静态文件（用于访问生成的视频）
app.mount("/storage", StaticFiles(directory=settings.storage_path), name="storage")


# 启动事件
@app.on_event("startup")
async def startup_event():
    """应用启动时初始化数据库"""
    init_db()
    print("✅ 数据库初始化完成")
    print(f"✅ 存储路径: {settings.storage_path}")


# 健康检查
@app.get("/health")
async def health_check():
    """健康检查接口"""
    return {"status": "healthy", "version": "1.0.0"}


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "AI Video Generator API",
        "docs": "/docs",
        "health": "/health",
    }


# 注册路由
app.include_router(auth.router, prefix="/api/v1/auth", tags=["认证"])
app.include_router(projects.router, prefix="/api/v1/projects", tags=["项目"])


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )
