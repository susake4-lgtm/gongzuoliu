"""
故事师节点 - 分析小说章节生成故事线
"""
import os
import json
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import SystemMessage, HumanMessage
from typing import Union, List, Dict
from graphs.utils import load_env_file

from graphs.state import StoryAnalystInput, StoryAnalystOutput


def story_analyst_node(
    state: StoryAnalystInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> StoryAnalystOutput:
    """
    title: 故事师分析
    desc: 分析小说章节内容，生成结构化的故事线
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
        "novel_chapters": state.novel_chapters,
        "feedback": getattr(state, 'director_feedback', "")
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
    storyline = ""
    if isinstance(response.content, str):
        storyline = response.content
    elif isinstance(response.content, list):
        if response.content and isinstance(response.content[0], str):
            storyline = " ".join(response.content)
        else:
            text_parts = []
            for item in response.content:
                if isinstance(item, dict) and item.get("type") == "text":
                    text_parts.append(item.get("text", ""))
            storyline = " ".join(text_parts)
    else:
        storyline = str(response.content)
    
    return StoryAnalystOutput(storyline=storyline.strip())
