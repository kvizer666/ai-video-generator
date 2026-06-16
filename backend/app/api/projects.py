"""
项目管理 API
"""
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid
import asyncio

from app.database import get_db
from app.models import User, Project, ProjectStatus, VideoStyle, MediaAsset
from app.api.auth import get_current_user
from app.services.script_generator import ScriptGenerator
from app.services.image_generator import ImageGenerator
from app.services.tts_service import TTSService
from app.services.video_composer import VideoComposer

router = APIRouter()


# Pydantic 模型
class ProjectCreate(BaseModel):
    topic: str
    style: VideoStyle
    duration: int  # 秒
    config: Optional[Dict[str, Any]] = None


class ProjectResponse(BaseModel):
    id: str
    user_id: str
    title: str
    topic: str
    status: ProjectStatus
    style: VideoStyle
    duration: Optional[int]
    script: Optional[Dict[str, Any]]
    progress: int
    current_stage: Optional[str]
    output_video_path: Optional[str]
    thumbnail_path: Optional[str]
    created_at: datetime
    updated_at: datetime


class ScriptUpdate(BaseModel):
    scene_id: int
    updates: Dict[str, Any]


# 服务实例
script_generator = ScriptGenerator()
image_generator = ImageGenerator()
tts_service = TTSService()
video_composer = VideoComposer()


async def generate_video_task(project_id: str, db: Session):
    """
    后台任务：生成视频完整流程

    流程：
    1. 生成脚本
    2. 生成图片（并行）
    3. 生成音频（并行）
    4. 合成视频
    """
    try:
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            return

        # 1. 生成脚本
        project.status = ProjectStatus.SCRIPT_GENERATING
        project.current_stage = "生成脚本"
        project.progress = 10
        db.commit()

        script = await script_generator.generate_script(
            topic=project.topic,
            style=project.style.value,
            duration=project.duration,
            language=project.config.get("language", "zh-CN") if project.config else "zh-CN",
        )

        project.script = script
        project.title = script["title"]
        project.progress = 30
        db.commit()

        # 2. 生成图片和音频（并行）
        project.status = ProjectStatus.ASSETS_GENERATING
        project.current_stage = "生成素材"
        project.progress = 40
        db.commit()

        scenes = script["scenes"]
        image_paths = []
        audio_paths = []

        # 并行生成图片
        for i, scene in enumerate(scenes):
            image_path = await image_generator.generate_scene_image(
                visual_description=scene["visual_description"],
                style_preset=project.config.get("image_style", "realistic") if project.config else "realistic",
                project_id=project_id,
            )
            image_paths.append(image_path)

            # 保存资源记录
            asset = MediaAsset(
                id=str(uuid.uuid4()),
                project_id=project_id,
                asset_type="image",
                scene_id=i,
                file_path=image_path,
            )
            db.add(asset)

            project.progress = 40 + int((i + 1) / len(scenes) * 20)
            db.commit()

        # 并行生成音频
        for i, scene in enumerate(scenes):
            audio_path = await tts_service.synthesize_narration(
                text=scene["narration"],
                language=project.config.get("language", "zh-CN") if project.config else "zh-CN",
                voice_type=project.config.get("voice_type", "male") if project.config else "male",
            )
            audio_paths.append(audio_path)

            # 保存资源记录
            asset = MediaAsset(
                id=str(uuid.uuid4()),
                project_id=project_id,
                asset_type="audio",
                scene_id=i,
                file_path=audio_path,
            )
            db.add(asset)

            project.progress = 60 + int((i + 1) / len(scenes) * 20)
            db.commit()

        # 3. 合成视频
        project.status = ProjectStatus.VIDEO_COMPOSING
        project.current_stage = "合成视频"
        project.progress = 80
        db.commit()

        video_path = await video_composer.compose_video(
            script=script,
            image_paths=image_paths,
            audio_paths=audio_paths,
            config=project.config or {},
        )

        # 生成缩略图
        thumbnail_path = await video_composer.generate_thumbnail(video_path)

        # 4. 完成
        project.status = ProjectStatus.COMPLETED
        project.output_video_path = video_path
        project.thumbnail_path = thumbnail_path
        project.progress = 100
        project.current_stage = "完成"
        project.completed_at = datetime.utcnow()
        db.commit()

    except Exception as e:
        # 失败处理
        project = db.query(Project).filter(Project.id == project_id).first()
        if project:
            project.status = ProjectStatus.FAILED
            project.error_message = str(e)
            db.commit()
        print(f"视频生成失败: {e}")


@router.post("/", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(
    project_data: ProjectCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """创建视频项目"""

    # 创建项目记录
    project = Project(
        id=str(uuid.uuid4()),
        user_id=current_user.id,
        title=f"视频项目 - {project_data.topic[:20]}",
        topic=project_data.topic,
        status=ProjectStatus.DRAFT,
        style=project_data.style,
        duration=project_data.duration,
        config=project_data.config or {},
        progress=0,
    )

    db.add(project)
    db.commit()
    db.refresh(project)

    # 添加后台任务生成视频
    background_tasks.add_task(generate_video_task, project.id, db)

    return project


@router.get("/", response_model=List[ProjectResponse])
async def list_projects(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 20,
):
    """获取项目列表"""

    projects = (
        db.query(Project)
        .filter(Project.user_id == current_user.id)
        .order_by(Project.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    return projects


@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """获取项目详情"""

    project = (
        db.query(Project)
        .filter(Project.id == project_id, Project.user_id == current_user.id)
        .first()
    )

    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    return project


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """删除项目"""

    project = (
        db.query(Project)
        .filter(Project.id == project_id, Project.user_id == current_user.id)
        .first()
    )

    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    db.delete(project)
    db.commit()

    return None


@router.patch("/{project_id}/script", response_model=ProjectResponse)
async def update_script(
    project_id: str,
    script_update: ScriptUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """修改脚本中的某个场景"""

    project = (
        db.query(Project)
        .filter(Project.id == project_id, Project.user_id == current_user.id)
        .first()
    )

    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    if not project.script:
        raise HTTPException(status_code=400, detail="脚本尚未生成")

    # 更新场景
    scenes = project.script["scenes"]
    for scene in scenes:
        if scene["scene_id"] == script_update.scene_id:
            scene.update(script_update.updates)
            break

    project.script = project.script  # 触发 SQLAlchemy 更新
    db.commit()
    db.refresh(project)

    return project
