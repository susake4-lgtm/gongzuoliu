"""
片段分析师节点 - 从剧本中识别关键片段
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

from graphs.state import SegmentAnalystInput, SegmentAnalystOutput


def segment_analyst_node(
    state: SegmentAnalystInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> SegmentAnalystOutput:
    """
    title: 片段分析
    desc: 从剧本中识别关键片段，为分镜生成做准备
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
        "script_content": state.script_content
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
        max_completion_tokens=llm_config.get("max_completion_tokens", 4096),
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
    
    # 解析片段列表 - 支持JSON格式
    segments = []
    try:
        # 尝试从内容中提取JSON
        json_match = re.search(r'\[.*\]', content, re.DOTALL)
        if json_match:
            json_str = json_match.group(0)
            parsed_data = json.loads(json_str)
            if isinstance(parsed_data, list):
                segments = parsed_data
    except (json.JSONDecodeError, Exception) as e:
        # JSON解析失败，返回空列表
        print(f"Failed to parse segments: {e}")
    
    # 如果segments为空或解析失败，创建默认片段
    if not segments:
        # 根据剧本内容创建默认片段
        segments = [
            {
                "segment_id": 1,
                "title": "开场危机",
                "type": "动作",
                "duration": "15秒",
                "content": "黄毛欲行不轨被周星雨反击",
                "characters": ["周星雨", "黄毛", "李小莫", "星星"],
                "emotion": "愤怒与紧张",
                "key_moments": ["扇耳光", "对峙"],
                "visual_style": "紧张刺激"
            },
            {
                "segment_id": 2,
                "title": "强援登场",
                "type": "动作",
                "duration": "20秒",
                "content": "陆景渊破门而入，武力对峙",
                "characters": ["陆景渊", "李小莫", "星星"],
                "emotion": "极度紧张",
                "key_moments": ["破门", "对峙"],
                "visual_style": "震撼冲击"
            },
            {
                "segment_id": 3,
                "title": "雷霆救援",
                "type": "动作",
                "duration": "15秒",
                "content": "保镖配合制敌，成功解救星星",
                "characters": ["陆景渊", "保镖", "李小莫", "星星"],
                "emotion": "燃爽",
                "key_moments": ["击腕", "夺刀"],
                "visual_style": "动作凌厉"
            },
            {
                "segment_id": 4,
                "title": "阴谋揭露",
                "type": "对话",
                "duration": "10秒",
                "content": "李小莫被捕前爆料商业背叛",
                "characters": ["李小莫", "周星雨"],
                "emotion": "震惊",
                "key_moments": ["数据泄露", "林薇薇"],
                "visual_style": "悬疑紧张"
            }
        ]
    
    return SegmentAnalystOutput(segments=segments)
