"""初始化脚本 - 创建必要的目录和数据库"""
from pathlib import Path
from app.database import init_db
from app.config import get_settings

settings = get_settings()

def initialize():
    """初始化应用"""
    print("🚀 初始化 AI 视频生成器...")

    # 创建存储目录
    storage_path = Path(settings.storage_path)
    storage_path.mkdir(parents=True, exist_ok=True)
    (storage_path / "videos").mkdir(exist_ok=True)
    (storage_path / "images").mkdir(exist_ok=True)
    (storage_path / "audio").mkdir(exist_ok=True)
    print(f"✅ 创建存储目录: {storage_path}")

    # 初始化数据库
    init_db()
    print("✅ 初始化数据库完成")

    print("\n🎉 初始化完成！")
    print("\n下一步:")
    print("1. 确保已配置 .env 文件中的 API Keys")
    print("2. 启动后端: uvicorn app.main:app --reload")
    print("3. 启动前端: cd ../frontend && npm run dev")

if __name__ == "__main__":
    initialize()
