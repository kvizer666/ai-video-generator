"""
视频合成服务 - 使用 MoviePy
"""
from moviepy.editor import (
    ImageClip,
    concatenate_videoclips,
    CompositeVideoClip,
    AudioFileClip,
    TextClip,
    CompositeAudioClip,
)
from pathlib import Path
import uuid
from app.config import get_settings
from typing import List, Dict, Any

settings = get_settings()


class VideoComposer:
    """视频合成器"""

    def __init__(self):
        self.storage_path = Path(settings.storage_path) / "videos"
        self.storage_path.mkdir(parents=True, exist_ok=True)

    async def compose_video(
        self,
        script: Dict[str, Any],
        image_paths: List[str],
        audio_paths: List[str],
        config: Dict[str, Any] = None,
    ) -> str:
        """
        合成最终视频

        Args:
            script: 视频脚本
            image_paths: 场景图片路径列表
            audio_paths: 旁白音频路径列表
            config: 合成配置

        Returns:
            视频文件路径
        """
        if config is None:
            config = {}

        scenes = script["scenes"]
        clips = []

        # 1. 为每个场景创建视频片段
        for i, scene in enumerate(scenes):
            # 加载图片
            image_clip = ImageClip(image_paths[i])

            # 设置时长
            duration = scene["duration"]
            image_clip = image_clip.set_duration(duration)

            # 添加运动效果（Ken Burns 效果）
            if config.get("enable_motion", True):
                image_clip = self._add_ken_burns_effect(image_clip, duration)

            # 添加字幕
            if config.get("enable_subtitles", True):
                subtitle_clip = self._create_subtitle(
                    text=scene["narration"],
                    duration=duration,
                    video_size=image_clip.size,
                )
                # 合成图片和字幕
                scene_clip = CompositeVideoClip([image_clip, subtitle_clip])
            else:
                scene_clip = image_clip

            # 添加转场效果
            if i > 0 and config.get("enable_transitions", True):
                scene_clip = scene_clip.crossfadein(0.5)

            clips.append(scene_clip)

        # 2. 拼接所有场景
        final_video = concatenate_videoclips(clips, method="compose")

        # 3. 添加音频
        audio_clips = [AudioFileClip(path) for path in audio_paths]
        narration_audio = concatenate_audioclips(audio_clips)

        # TODO: 添加背景音乐（暂时省略）
        # if background_music_path:
        #     bg_music = AudioFileClip(background_music_path).volumex(0.2)
        #     final_audio = CompositeAudioClip([narration_audio, bg_music])
        # else:
        #     final_audio = narration_audio

        final_audio = narration_audio
        final_video = final_video.set_audio(final_audio)

        # 4. 导出视频
        output_filename = f"{uuid.uuid4()}.mp4"
        output_path = self.storage_path / output_filename

        fps = config.get("fps", 24)
        bitrate = config.get("bitrate", "5000k")

        final_video.write_videofile(
            str(output_path),
            fps=fps,
            codec="libx264",
            audio_codec="aac",
            bitrate=bitrate,
            preset="medium",
            threads=4,
        )

        # 关闭所有clips
        final_video.close()
        for clip in clips:
            clip.close()
        for audio_clip in audio_clips:
            audio_clip.close()

        return str(output_path)

    def _add_ken_burns_effect(self, clip: ImageClip, duration: float) -> ImageClip:
        """
        添加 Ken Burns 运动效果（缓慢放大）

        Args:
            clip: 图像片段
            duration: 时长

        Returns:
            添加效果后的片段
        """

        def make_frame(t):
            # 缩放因子：从1.0缓慢放大到1.1
            zoom_factor = 1 + (t / duration) * 0.1
            return clip.resize(zoom_factor).get_frame(0)

        from moviepy.video.VideoClip import VideoClip

        return VideoClip(make_frame, duration=duration)

    def _create_subtitle(
        self, text: str, duration: float, video_size: tuple
    ) -> TextClip:
        """
        创建字幕片段

        Args:
            text: 字幕文本
            duration: 时长
            video_size: 视频尺寸 (width, height)

        Returns:
            字幕片段
        """
        width, height = video_size

        # 创建文本片段
        txt_clip = TextClip(
            text,
            fontsize=40,
            color="white",
            font="Arial",  # 如果有中文字体可以改为 "SimHei" 或其他
            stroke_color="black",
            stroke_width=2,
            method="caption",
            size=(width * 0.8, None),  # 宽度为视频宽度的80%
        )

        # 设置位置（底部居中）
        txt_clip = txt_clip.set_position(("center", height * 0.75))
        txt_clip = txt_clip.set_duration(duration)

        return txt_clip

    async def generate_thumbnail(self, video_path: str, time: float = 1.0) -> str:
        """
        从视频中生成缩略图

        Args:
            video_path: 视频路径
            time: 截取时间点（秒）

        Returns:
            缩略图路径
        """
        from moviepy.editor import VideoFileClip

        video = VideoFileClip(video_path)

        # 截取帧
        frame = video.get_frame(time)

        # 保存为图片
        from PIL import Image

        thumbnail_filename = f"{uuid.uuid4()}_thumb.jpg"
        thumbnail_path = self.storage_path / thumbnail_filename

        Image.fromarray(frame).save(thumbnail_path, quality=85)

        video.close()

        return str(thumbnail_path)
