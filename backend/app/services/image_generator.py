"""
图像生成服务 - 使用 Replicate API (Stable Diffusion)
"""
import replicate
from app.config import get_settings
from PIL import Image
import requests
from io import BytesIO
from pathlib import Path
import uuid

settings = get_settings()


class ImageGenerator:
    """图像生成器"""

    def __init__(self):
        self.replicate_client = replicate.Client(api_token=settings.replicate_api_token)
        self.storage_path = Path(settings.storage_path) / "images"
        self.storage_path.mkdir(parents=True, exist_ok=True)

    async def generate_scene_image(
        self,
        visual_description: str,
        style_preset: str = "realistic",
        aspect_ratio: str = "16:9",
        project_id: str = None,
    ) -> str:
        """
        生成单个场景图像

        Args:
            visual_description: 场景视觉描述
            style_preset: 风格预设
            aspect_ratio: 宽高比
            project_id: 项目ID（用于一致性种子）

        Returns:
            图片本地保存路径
        """
        # 构建完整 prompt
        full_prompt = self._build_prompt(visual_description, style_preset)

        # 计算尺寸
        width, height = self._get_dimensions(aspect_ratio)

        # 一致性种子
        seed = self._get_consistent_seed(project_id) if project_id else None

        # 调用 Replicate API (SDXL)
        output = self.replicate_client.run(
            "stability-ai/sdxl:39ed52f2a78e934b3ba6e2a89f5b1c712de7dfea535525255b1aa35c5565e08b",
            input={
                "prompt": full_prompt,
                "negative_prompt": self._get_negative_prompt(style_preset),
                "width": width,
                "height": height,
                "num_outputs": 1,
                "num_inference_steps": 30,
                "guidance_scale": 7.5,
                "seed": seed,
            },
        )

        # 下载并保存图片
        image_url = output[0] if isinstance(output, list) else output
        image_path = await self._download_and_save(image_url)

        return str(image_path)

    def _build_prompt(self, description: str, style: str) -> str:
        """构建完整 prompt"""

        style_tags = {
            "realistic": "photorealistic, 8k uhd, high quality, detailed, professional photography",
            "anime": "anime style, studio quality, vibrant colors, clean lines, manga art",
            "cinematic": "cinematic lighting, film grain, dramatic shadows, movie scene, anamorphic lens",
            "cartoon": "cartoon style, colorful, playful, animated illustration",
            "watercolor": "watercolor painting, soft colors, artistic, hand-painted",
        }

        style_tag = style_tags.get(style, style_tags["realistic"])

        return f"{description}, {style_tag}"

    def _get_negative_prompt(self, style: str) -> str:
        """获取负面提示词"""

        negative_prompts = {
            "realistic": "cartoon, painting, illustration, anime, low quality, blurry, distorted",
            "anime": "realistic, photograph, 3d render, low quality, blurry",
            "cinematic": "flat lighting, amateur, low quality, snapshot",
            "cartoon": "realistic, photograph, complex details",
            "watercolor": "digital art, 3d render, photograph",
        }

        return negative_prompts.get(
            style, "low quality, worst quality, blurry, distorted, ugly"
        )

    def _get_dimensions(self, aspect_ratio: str) -> tuple[int, int]:
        """根据宽高比计算尺寸"""

        dimensions = {
            "16:9": (1024, 576),
            "9:16": (576, 1024),  # 竖屏
            "1:1": (768, 768),
            "4:3": (896, 672),
        }

        return dimensions.get(aspect_ratio, dimensions["16:9"])

    def _get_consistent_seed(self, project_id: str) -> int:
        """为项目生成一致的种子（保证风格统一）"""
        if not project_id:
            return None
        return hash(project_id) % (2**32)

    async def _download_and_save(self, image_url: str) -> Path:
        """下载并保存图片"""

        # 下载图片
        response = requests.get(image_url)
        response.raise_for_status()

        image = Image.open(BytesIO(response.content))

        # 生成唯一文件名
        filename = f"{uuid.uuid4()}.png"
        file_path = self.storage_path / filename

        # 保存图片
        image.save(file_path, format="PNG")

        return file_path
