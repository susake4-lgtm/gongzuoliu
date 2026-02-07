"""
视频创作工作流状态定义
包含全局状态、工作流输入输出、以及各节点的输入输出定义
"""
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field


class GlobalState(BaseModel):
    """全局状态定义"""
    # 输入数据
    novel_chapters: List[str] = Field(default=[], description="小说章节内容列表")
    target_episodes: int = Field(default=1, description="目标集数")
    episode_duration: int = Field(default=60, description="单集时长（秒）")
    
    # 审核反馈
    director_feedback: str = Field(default="", description="导演审核意见")
    director_approved: bool = Field(default=False, description="导演审核是否通过")
    revision_count: int = Field(default=0, description="当前修改轮次")
    
    # 大纲阶段输出
    storyline: str = Field(default="", description="故事线内容")
    outline_data: List[Dict[str, Any]] = Field(default=[], description="大纲数据列表")
    
    # 剧本阶段输出
    script_content: str = Field(default="", description="分镜剧本内容")
    
    # 分镜阶段输出
    segments: List[Dict[str, Any]] = Field(default=[], description="片段列表")
    shots: List[Dict[str, Any]] = Field(default=[], description="分镜提示词列表")
    
    # 资产生成输出
    scene_images: List[Dict[str, str]] = Field(default=[], description="场景图片列表")
    prop_images: List[Dict[str, str]] = Field(default=[], description="道具图片列表")
    shot_images: List[Dict[str, str]] = Field(default=[], description="分镜图片列表")
    
    # 视频生成输出
    video_urls: List[str] = Field(default=[], description="生成的视频URL列表")


# 工作流输入输出
class GraphInput(BaseModel):
    """工作流输入"""
    novel_chapters: List[str] = Field(..., description="小说章节内容列表")
    target_episodes: int = Field(default=1, description="目标集数")
    episode_duration: int = Field(default=60, description="单集时长（秒）")


class GraphOutput(BaseModel):
    """工作流输出"""
    storyline: str = Field(..., description="故事线内容")
    outline_data: List[Dict[str, Any]] = Field(..., description="大纲数据列表")
    script_content: str = Field(..., description="分镜剧本内容")
    shots: List[Dict[str, Any]] = Field(..., description="分镜提示词列表")
    segments: List[Dict[str, Any]] = Field(..., description="片段列表")


# ========== 节点输入输出定义 ==========

# 故事师节点
class StoryAnalystInput(BaseModel):
    """故事师节点输入"""
    novel_chapters: List[str] = Field(..., description="小说章节内容列表")
    director_feedback: str = Field(default="", description="导演审核意见")
    revision_count: int = Field(default=0, description="当前修改轮次")


class StoryAnalystOutput(BaseModel):
    """故事师节点输出"""
    storyline: str = Field(..., description="故事线内容")


# 大纲师节点
class OutlineWriterInput(BaseModel):
    """大纲师节点输入"""
    storyline: str = Field(..., description="故事线内容")
    novel_chapters: List[str] = Field(..., description="小说章节内容列表")
    target_episodes: int = Field(..., description="目标集数")
    episode_duration: int = Field(..., description="单集时长（秒）")
    director_feedback: str = Field(default="", description="导演审核意见")
    revision_count: int = Field(default=0, description="当前修改轮次")


class OutlineWriterOutput(BaseModel):
    """大纲师节点输出"""
    outline_data: List[Dict[str, Any]] = Field(..., description="大纲数据列表")


# 导演审核节点
class DirectorReviewInput(BaseModel):
    """导演审核节点输入"""
    content: str = Field(..., description="待审核内容")
    content_type: str = Field(..., description="内容类型（storyline/outline）")
    revision_count: int = Field(default=0, description="当前修改轮次")


class DirectorReviewOutput(BaseModel):
    """导演审核节点输出"""
    approved: bool = Field(..., description="是否通过审核")
    feedback: str = Field(default="", description="审核意见")


# 剧本生成节点
class ScriptGeneratorInput(BaseModel):
    """剧本生成节点输入"""
    outline_data: List[Dict[str, Any]] = Field(..., description="大纲数据列表")


class ScriptGeneratorOutput(BaseModel):
    """剧本生成节点输出"""
    script_content: str = Field(..., description="分镜剧本内容")


# 片段分析师节点
class SegmentAnalystInput(BaseModel):
    """片段分析师节点输入"""
    script_content: str = Field(..., description="分镜剧本内容")


class SegmentAnalystOutput(BaseModel):
    """片段分析师节点输出"""
    segments: List[Dict[str, Any]] = Field(..., description="片段列表")


# 分镜师节点
class ShotDesignerInput(BaseModel):
    """分镜师节点输入"""
    segments: List[Dict[str, Any]] = Field(..., description="片段列表")
    script_content: str = Field(..., description="分镜剧本内容")
    grid_count: int = Field(default=4, description="宫格数量（默认4宫格）")


class ShotDesignerOutput(BaseModel):
    """分镜师节点输出"""
    shots: List[Dict[str, Any]] = Field(..., description="分镜提示词列表")


# 场景提示词润色节点
class ScenePromptPolishInput(BaseModel):
    """场景提示词润色节点输入"""
    scene_info: Dict[str, Any] = Field(..., description="场景信息")


class ScenePromptPolishOutput(BaseModel):
    """场景提示词润色节点输出"""
    polished_prompt: str = Field(..., description="润色后的提示词")


# 场景图片生成节点
class SceneImageGenerateInput(BaseModel):
    """场景图片生成节点输入"""
    prompt: str = Field(..., description="场景提示词")
    scene_name: str = Field(..., description="场景名称")


class SceneImageGenerateOutput(BaseModel):
    """场景图片生成节点输出"""
    image_url: str = Field(..., description="生成的图片URL")


# 道具提示词润色节点
class PropPromptPolishInput(BaseModel):
    """道具提示词润色节点输入"""
    prop_info: Dict[str, Any] = Field(..., description="道具信息")


class PropPromptPolishOutput(BaseModel):
    """道具提示词润色节点输出"""
    polished_prompt: str = Field(..., description="润色后的提示词")


# 道具图片生成节点
class PropImageGenerateInput(BaseModel):
    """道具图片生成节点输入"""
    prompt: str = Field(..., description="道具提示词")
    prop_name: str = Field(..., description="道具名称")


class PropImageGenerateOutput(BaseModel):
    """道具图片生成节点输出"""
    image_url: str = Field(..., description="生成的图片URL")


# 分镜提示词润色节点
class ShotPromptPolishInput(BaseModel):
    """分镜提示词润色节点输入"""
    shot_info: Dict[str, Any] = Field(..., description="分镜信息")


class ShotPromptPolishOutput(BaseModel):
    """分镜提示词润色节点输出"""
    polished_prompt: str = Field(..., description="润色后的提示词")


# 分镜图片生成节点
class ShotImageGenerateInput(BaseModel):
    """分镜图片生成节点输入"""
    prompt: str = Field(..., description="分镜提示词")
    shot_id: str = Field(..., description="分镜ID")


class ShotImageGenerateOutput(BaseModel):
    """分镜图片生成节点输出"""
    image_url: str = Field(..., description="生成的图片URL")


# 视频生成节点
class VideoGeneratorInput(BaseModel):
    """视频生成节点输入"""
    shots: List[Dict[str, Any]] = Field(..., description="分镜提示词列表")
    episode_duration: int = Field(default=60, description="单集时长（秒）")


class VideoGeneratorOutput(BaseModel):
    """视频生成节点输出"""
    video_url: str = Field(..., description="生成的视频URL")
    last_frame_url: Optional[str] = Field(default=None, description="尾帧图片URL")


# Markdown文档生成节点
class MarkdownGeneratorInput(BaseModel):
    """Markdown文档生成节点输入"""
    storyline: str = Field(..., description="故事线内容")
    outline_data: List[Dict[str, Any]] = Field(..., description="大纲数据列表")
    script_content: str = Field(..., description="分镜剧本内容")
    segments: List[Dict[str, Any]] = Field(..., description="片段列表")
    shots: List[Dict[str, Any]] = Field(..., description="分镜提示词列表")
    target_episodes: int = Field(default=1, description="目标集数")
    episode_duration: int = Field(default=60, description="单集时长（秒）")


class MarkdownGeneratorOutput(BaseModel):
    """Markdown文档生成节点输出"""
    markdown_file_path: str = Field(..., description="生成的Markdown文件路径")
