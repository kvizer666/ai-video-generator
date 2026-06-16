"""
文字转语音服务 - 使用免费的 Edge TTS
"""
import edge_tts
from pathlib import Path
import uuid
from app.config import get_settings

settings = get_settings()


class TTSService:
    """文字转语音服务"""

    def __init__(self):
        self.storage_path = Path(settings.storage_path) / "audio"
        self.storage_path.mkdir(parents=True, exist_ok=True)

        # 可用的声音列表
        self.voices = {
            "zh-CN": {
                "male": "zh-CN-YunxiNeural",  # 男声（云希）
                "female": "zh-CN-XiaoxiaoNeural",  # 女声（晓晓）
                "male_professional": "zh-CN-YunyangNeural",  # 专业男声
                "female_warm": "zh-CN-XiaoyiNeural",  # 温暖女声
            },
            "en-US": {
                "male": "en-US-GuyNeural",
                "female": "en-US-JennyNeural",
            },
        }

    async def synthesize_narration(
        self,
        text: str,
        language: str = "zh-CN",
        voice_type: str = "male",
        rate: str = "+0%",
        pitch: str = "+0Hz",
    ) -> str:
        """
        合成旁白音频

        Args:
            text: 文本内容
            language: 语言
            voice_type: 声音类型
            rate: 语速 (例如: +10% 加快, -10% 减慢)
            pitch: 音调

        Returns:
            音频文件路径
        """
        # 获取声音
        voice_name = self.voices.get(language, {}).get(
            voice_type, "zh-CN-YunxiNeural"
        )

        # 生成文件名
        filename = f"{uuid.uuid4()}.mp3"
        file_path = self.storage_path / filename

        # 调用 Edge TTS
        communicate = edge_tts.Communicate(text, voice_name, rate=rate, pitch=pitch)
        await communicate.save(str(file_path))

        return str(file_path)

    async def get_audio_duration(self, file_path: str) -> float:
        """获取音频时长（秒）"""
        from pydub import AudioSegment

        audio = AudioSegment.from_file(file_path)
        return len(audio) / 1000.0  # 毫秒转秒

    @staticmethod
    def list_available_voices() -> dict:
        """列出所有可用声音"""
        return {
            "zh-CN": [
                {"id": "male", "name": "云希（男声）", "gender": "male"},
                {"id": "female", "name": "晓晓（女声）", "gender": "female"},
                {"id": "male_professional", "name": "云扬（专业男声）", "gender": "male"},
                {"id": "female_warm", "name": "晓伊（温暖女声）", "gender": "female"},
            ],
            "en-US": [
                {"id": "male", "name": "Guy (Male)", "gender": "male"},
                {"id": "female", "name": "Jenny (Female)", "gender": "female"},
            ],
        }
