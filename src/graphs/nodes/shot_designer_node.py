"""
分镜师节点 - 为片段生成分镜提示词
"""
import os
import json
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import SystemMessage, HumanMessage
import re
from graphs.utils import load_env_file

from graphs.state import ShotDesignerInput, ShotDesignerOutput


def shot_designer_node(
    state: ShotDesignerInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ShotDesignerOutput:
    """
    title: 分镜设计
    desc: 为剧本片段生成电影感的分镜提示词
    integrations: 大语言模型
    """
    ctx = runtime.context
    load_env_file() # Load .env if exists
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH"), 
        config['metadata']['llm_cfg']
    )
    with open(cfg_file, 'r', encoding='utf-8') as fd:
        _cfg = json.load(fd)
    
    llm_config = _cfg.get("config", {})
    sp = _cfg.get("sp", "")
    up = _cfg.get("up", "")
    
    # 渲染用户提示词
    up_tpl = Template(up)
    user_prompt_content = up_tpl.render({
        "segments": state.segments,
        "script_content": state.script_content,
        "grid_count": state.grid_count
    })
    
    # 创建Config对象
    from coze_coding_dev_sdk import Config
    
    # Priority: Env Var > Config File
    api_key = os.getenv("API_KEY") or llm_config.get("api_key")
    base_url = os.getenv("BASE_URL") or llm_config.get("base_url")
    
    llm_client_config = Config(
        api_key=api_key,
        base_url=base_url,
        base_model_url=base_url
    )
    
    # 初始化LLM客户端
    client = LLMClient(config=llm_client_config, ctx=ctx)
    
    # 调用大模型
    messages = [
        SystemMessage(content=sp),
        HumanMessage(content=user_prompt_content)
    ]
    
    response = client.invoke(
        messages=messages,
        model=llm_config.get("model", "doubao-seed-1-8-251228"),
        temperature=llm_config.get("temperature", 0.7),
        top_p=llm_config.get("top_p", 0.9),
        max_completion_tokens=llm_config.get("max_completion_tokens", 8192),
        thinking=llm_config.get("thinking", "disabled")
    )
    
    # 安全提取文本内容
    content = ""
    if isinstance(response.content, str):
        content = response.content
    elif isinstance(response.content, list):
        if response.content and isinstance(response.content[0], str):
            content = " ".join(response.content)
        else:
            text_parts = []
            for item in response.content:
                if isinstance(item, dict) and item.get("type") == "text":
                    text_parts.append(item.get("text", ""))
            content = " ".join(text_parts)
    else:
        content = str(response.content)
    
    # 解析分镜列表 - 支持JSON格式
    shots = []
    try:
        # 尝试从内容中提取JSON
        json_match = re.search(r'\[.*\]', content, re.DOTALL)
        if json_match:
            json_str = json_match.group(0)
            parsed_data = json.loads(json_str)
            if isinstance(parsed_data, list):
                # 展开所有片段的所有镜头
                for segment_data in parsed_data:
                    if isinstance(segment_data, dict) and "shots" in segment_data:
                        segment_shots = segment_data["shots"]
                        if isinstance(segment_shots, list):
                            shots.extend(segment_shots)
    except (json.JSONDecodeError, Exception) as e:
        # JSON解析失败
        print(f"Failed to parse shots: {e}")
    
    # 如果没有解析到镜头，根据segments生成电影感镜头
    if not shots and state.segments:
        shot_id = 1
        for segment in state.segments:
            segment_title = segment.get("title", "片段")
            content_desc = segment.get("content", "")
            
            # 为每个片段生成4个镜头
            for i in range(4):
                position_map = ["左上", "右上", "左下", "右下"]
                position = position_map[i]
                
                # 根据位置生成不同的镜头描述
                if i == 0:
                    desc = f"{segment_title}开场镜头，确立场景氛围"
                    eng = f"Opening shot, establishing scene atmosphere, {content_desc}, cinematic composition"
                elif i == 1:
                    desc = f"{segment_title}关键人物动作特写"
                    eng = f"Close-up of key character action, {content_desc}, dramatic lighting"
                elif i == 2:
                    desc = f"{segment_title}情感细节特写"
                    eng = f"Emotional detail close-up, {content_desc}, shallow depth of field"
                else:
                    desc = f"{segment_title}高潮或收尾镜头"
                    eng = f"Climax or ending shot, {content_desc}, wide angle, 8K, cinematic"
                
                shots.append({
                    "shot_id": shot_id,
                    "position": position,
                    "type": "特写" if i % 2 == 0 else "中景",
                    "angle": "平视",
                    "chinese_description": desc,
                    "english_prompt": eng,
                    "visual_style": "电影感"
                })
                shot_id += 1
    
    # 如果还是没有镜头（segments为空），生成默认镜头
    if not shots:
        for i in range(state.grid_count):
            shots.append({
                "shot_id": i + 1,
                "position": ["左上", "右上", "左下", "右下"][i % 4],
                "type": "特写",
                "angle": "平视",
                "chinese_description": f"废弃仓库场景镜头{i+1}",
                "english_prompt": f"Warehouse scene shot {i+1}, cinematic, dramatic lighting, 8K, photorealistic",
                "visual_style": "电影感"
            })
    
    return ShotDesignerOutput(shots=shots)
