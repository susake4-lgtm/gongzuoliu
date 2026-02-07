"""
视频创作工作流主图
从小说章节到分镜提示词生成的完整工作流
"""
from langgraph.graph import StateGraph, END
from typing import Dict, Any, Literal

from graphs.state import (
    GlobalState,
    GraphInput,
    GraphOutput,
)

# 导入节点函数
from graphs.nodes.story_analyst_node import story_analyst_node
from graphs.nodes.outline_writer_node import outline_writer_node
from graphs.nodes.script_generator_node import script_generator_node
from graphs.nodes.segment_analyst_node import segment_analyst_node
from graphs.nodes.shot_designer_node import shot_designer_node
from graphs.nodes.director_review_node import story_director_node, outline_director_node


# 辅助节点：重置修改轮次和反馈
def reset_revision_node(state: GlobalState) -> Dict[str, Any]:
    return {
        "revision_count": 0,
        "director_feedback": "",
        "director_approved": False
    }

# 辅助节点：增加修改轮次
def increment_revision_node(state: GlobalState) -> Dict[str, Any]:
    return {
        "revision_count": state.revision_count + 1
    }

# 条件路由逻辑
def route_review(state: GlobalState) -> Literal["retry", "next"]:
    if state.director_approved:
        return "next"
    if state.revision_count >= 2:
        return "next"
    return "retry"


# 创建状态图，指定工作流的入参和出参
builder = StateGraph(GlobalState, input_schema=GraphInput, output_schema=GraphOutput)

# 添加主要功能节点
builder.add_node(
    "story_analyst", 
    story_analyst_node, 
    metadata={"type": "agent", "llm_cfg": "config/story_analyst_cfg.json"}
)

builder.add_node(
    "story_director", 
    story_director_node,
    metadata={"type": "agent", "llm_cfg": "config/director_review_cfg.json"}
)

builder.add_node(
    "outline_writer", 
    outline_writer_node, 
    metadata={"type": "agent", "llm_cfg": "config/outline_writer_cfg.json"}
)

builder.add_node(
    "outline_director", 
    outline_director_node,
    metadata={"type": "agent", "llm_cfg": "config/director_review_cfg.json"}
)

builder.add_node(
    "script_generator", 
    script_generator_node, 
    metadata={"type": "agent", "llm_cfg": "config/script_generator_cfg.json"}
)

builder.add_node(
    "segment_analyst", 
    segment_analyst_node, 
    metadata={"type": "agent", "llm_cfg": "config/segment_analyst_cfg.json"}
)

builder.add_node(
    "shot_designer", 
    shot_designer_node, 
    metadata={"type": "agent", "llm_cfg": "config/shot_designer_cfg.json"}
)

# 添加辅助节点
builder.add_node("reset_revision_story", reset_revision_node)
builder.add_node("increment_revision_story", increment_revision_node)
builder.add_node("reset_revision_outline", reset_revision_node)
builder.add_node("increment_revision_outline", increment_revision_node)

# 设置入口点 (先重置状态)
builder.set_entry_point("reset_revision_story")

# 故事线阶段
builder.add_edge("reset_revision_story", "story_analyst")
builder.add_edge("story_analyst", "story_director")

builder.add_conditional_edges(
    "story_director",
    route_review,
    {
        "retry": "increment_revision_story",
        "next": "reset_revision_outline"
    }
)

builder.add_edge("increment_revision_story", "story_analyst")

# 大纲阶段
builder.add_edge("reset_revision_outline", "outline_writer")
builder.add_edge("outline_writer", "outline_director")

builder.add_conditional_edges(
    "outline_director",
    route_review,
    {
        "retry": "increment_revision_outline",
        "next": "script_generator"
    }
)

builder.add_edge("increment_revision_outline", "outline_writer")

# 后续阶段 (线性)
builder.add_edge("script_generator", "segment_analyst")
builder.add_edge("segment_analyst", "shot_designer")
builder.add_edge("shot_designer", END)

# 编译图
main_graph = builder.compile()
