"""
脚本生成服务 - 使用 Claude API
"""
from anthropic import Anthropic
from app.config import get_settings
from typing import Dict, Any, List
import json

settings = get_settings()


class ScriptGenerator:
    """视频脚本生成器"""

    def __init__(self):
        self.client = Anthropic(api_key=settings.anthropic_api_key)

    async def generate_script(
        self,
        topic: str,
        style: str,
        duration: int,
        language: str = "zh-CN",
    ) -> Dict[str, Any]:
        """
        生成视频脚本

        Args:
            topic: 视频主题
            style: 视频风格
            duration: 目标时长(秒)
            language: 语言

        Returns:
            结构化脚本数据
        """
        prompt = self._build_prompt(topic, style, duration, language)

        # 调用 Claude API
        message = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4096,
            temperature=0.7,
            messages=[{"role": "user", "content": prompt}],
        )

        # 解析响应
        content = message.content[0].text
        script_data = self._parse_response(content)

        return script_data

    def _build_prompt(
        self, topic: str, style: str, duration: int, language: str
    ) -> str:
        """构建 Claude 提示词"""

        style_guides = {
            "educational": "教育科普风格，专业但易懂，注重知识传递",
            "entertainment": "娱乐搞笑风格，轻松幽默，节奏明快",
            "marketing": "营销推广风格，突出卖点，激发购买欲",
            "storytelling": "故事叙述风格，情节跌宕，情感共鸣",
        }

        guide = style_guides.get(style, style_guides["educational"])

        return f"""你是一位专业的短视频脚本创作者。请根据以下信息创作一个 {duration} 秒的短视频脚本。

**主题**: {topic}
**风格**: {guide}
**时长**: {duration} 秒
**语言**: {language}

**创作要求**:
1. 开场3秒必须有强钩子（震惊信息/疑问/冲突/数据）吸引观众
2. 每个场景旁白字数与时长匹配（约 150 字/分钟，即 2.5 字/秒）
3. 视觉描述要详细具体，能直接用于 AI 图像生成，包含：构图、色调、风格、主体、背景
4. 保持节奏紧凑，无废话，每个场景都有明确目的
5. 结尾要有行动号召或总结升华

**输出格式** (严格遵循JSON格式):
```json
{{
  "title": "吸引人的标题（10字以内）",
  "hook": "前3秒的开场钩子文案",
  "scenes": [
    {{
      "scene_id": 1,
      "duration": 3,
      "narration": "旁白文本（口语化、有节奏感、字数与时长匹配）",
      "visual_description": "画面详细描述：构图方式，主体内容，色调风格，背景环境。例如：'特写镜头，一只手拿着手机，屏幕显示Python代码，背景是明亮的现代办公室，暖色调，科技感'",
      "subtitle_keywords": ["关键词1", "关键词2"],
      "transition": "转场效果（淡入淡出/擦除/缩放/切割）"
    }}
  ],
  "cta": "结尾行动号召或总结",
  "tags": ["相关标签1", "标签2", "标签3"]
}}
```

现在请开始创作，直接输出JSON，不要有其他文字说明。"""

    def _parse_response(self, content: str) -> Dict[str, Any]:
        """解析 Claude 返回的 JSON"""
        # 提取 JSON 内容
        content = content.strip()

        # 移除可能的 markdown 代码块标记
        if content.startswith("```json"):
            content = content[7:]
        if content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]

        content = content.strip()

        try:
            script_data = json.loads(content)
        except json.JSONDecodeError as e:
            # 如果解析失败，尝试修复常见问题
            print(f"JSON解析失败: {e}")
            print(f"原始内容: {content[:200]}...")
            raise ValueError(f"脚本解析失败: {str(e)}")

        # 验证必要字段
        required_fields = ["title", "scenes"]
        for field in required_fields:
            if field not in script_data:
                raise ValueError(f"脚本缺少必要字段: {field}")

        # 计算总时长
        total_duration = sum(scene["duration"] for scene in script_data["scenes"])
        script_data["total_duration"] = total_duration

        return script_data

    async def optimize_script(
        self, script: Dict[str, Any], feedback: str
    ) -> Dict[str, Any]:
        """
        根据用户反馈优化脚本

        Args:
            script: 原始脚本
            feedback: 用户反馈

        Returns:
            优化后的脚本
        """
        prompt = f"""你是一位专业的短视频脚本创作者。请根据用户的反馈优化以下脚本。

**原始脚本**:
```json
{json.dumps(script, ensure_ascii=False, indent=2)}
```

**用户反馈**:
{feedback}

请根据反馈修改脚本，保持相同的 JSON 格式，直接输出优化后的完整脚本。"""

        message = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4096,
            temperature=0.7,
            messages=[{"role": "user", "content": prompt}],
        )

        content = message.content[0].text
        optimized_script = self._parse_response(content)

        return optimized_script
