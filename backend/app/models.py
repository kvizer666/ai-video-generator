from sqlalchemy import Column, String, Integer, Float, Text, DateTime, JSON, Enum
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
import enum

Base = declarative_base()


class ProjectStatus(str, enum.Enum):
    """项目状态枚举"""
    DRAFT = "draft"
    SCRIPT_GENERATING = "script_generating"
    ASSETS_GENERATING = "assets_generating"
    VIDEO_COMPOSING = "video_composing"
    COMPLETED = "completed"
    FAILED = "failed"


class VideoStyle(str, enum.Enum):
    """视频风格枚举"""
    EDUCATIONAL = "educational"
    ENTERTAINMENT = "entertainment"
    MARKETING = "marketing"
    STORYTELLING = "storytelling"


class User(Base):
    """用户表"""
    __tablename__ = "users"

    id = Column(String(36), primary_key=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Project(Base):
    """项目表"""
    __tablename__ = "projects"

    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    topic = Column(Text, nullable=False)
    status = Column(Enum(ProjectStatus), default=ProjectStatus.DRAFT)
    style = Column(Enum(VideoStyle), nullable=False)
    duration = Column(Integer)  # 目标时长(秒)

    # JSON存储
    config = Column(JSON)  # 配置参数
    script = Column(JSON)  # 生成的脚本
    assets = Column(JSON)  # 资源路径

    # 输出
    output_video_path = Column(String(500))
    thumbnail_path = Column(String(500))

    # 进度
    progress = Column(Integer, default=0)  # 0-100
    current_stage = Column(String(50))
    error_message = Column(Text)

    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)


class MediaAsset(Base):
    """媒体资源表"""
    __tablename__ = "media_assets"

    id = Column(String(36), primary_key=True)
    project_id = Column(String(36), nullable=False, index=True)
    asset_type = Column(String(20), nullable=False)  # image/audio/music/video
    scene_id = Column(Integer)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer)  # bytes
    duration = Column(Float)  # 秒 (音频/视频)
    metadata = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
