"""
导演审核节点 - 审核故事线和大纲
"""
import os
import json
from typing import Dict, Any
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import SystemMessage, HumanMessage
from graphs.utils import load_env_file

from graphs.state import DirectorReviewInput, DirectorReviewOutput, GlobalState

def _director_review_logic(
    content: str,
    content_type: str,
    revision_count: int,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> DirectorReviewOutput:
    """
    内部逻辑：审核内容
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
        "content": content,
        "content_type": content_type,
        "revision_count": revision_count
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
        model=llm_config.get("model", "gemini-3-pro-preview"),
        temperature=llm_config.get("temperature", 0.3),
        top_p=llm_config.get("top_p", 0.9),
        max_completion_tokens=llm_config.get("max_completion_tokens", 8192),
        thinking=llm_config.get("thinking", "disabled"),
        response_format={"type": "json_object"}
    )
    
    # 解析响应
    content_resp = str(response.content).strip()
    # 去除可能存在的 markdown 代码块标记
    if content_resp.startswith("```json"):
        content_resp = content_resp[7:]
    if content_resp.startswith("```"):
        content_resp = content_resp[3:]
    if content_resp.endswith("```"):
        content_resp = content_resp[:-3]
    
    try:
        result = json.loads(content_resp)
        approved = result.get("approved", False)
        feedback = result.get("feedback", "")
    except Exception as e:
        # 如果解析失败，默认为不通过，并返回原始文本
        approved = False
        feedback = f"解析审核结果失败: {str(e)}\n原始响应: {content_resp}"
        
    return DirectorReviewOutput(approved=approved, feedback=feedback)


def story_director_node(
    state: GlobalState,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> Dict[str, Any]:
    """
    title: 故事线审核
    desc: 审核故事线，提供修改意见
    integrations: 大语言模型
    """
    result = _director_review_logic(
        content=state.storyline,
        content_type="storyline",
        revision_count=state.revision_count,
        config=config,
        runtime=runtime
    )
    
    return {
        "director_approved": result.approved,
        "director_feedback": result.feedback
    }


def outline_director_node(
    state: GlobalState,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> Dict[str, Any]:
    """
    title: 大纲审核
    desc: 审核大纲，提供修改意见
    integrations: 大语言模型
    """
    # 将 outline_data 转换为字符串供审核
    outline_str = json.dumps(state.outline_data, ensure_ascii=False, indent=2)
    
    result = _director_review_logic(
        content=outline_str,
        content_type="outline",
        revision_count=state.revision_count,
        config=config,
        runtime=runtime
    )
    
    return {
        "director_approved": result.approved,
        "director_feedback": result.feedback
    }
