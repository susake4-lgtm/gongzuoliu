## 项目概述
- **名称**: vibe-coding
- **功能**: 基于 LangGraph 的工作流框架，提供完整的视频创作工作流支持，包含故事线分析、大纲生成、剧本创作、片段分析、分镜设计等功能

### 节点清单
| 节点名 | 文件位置 | 类型 | 功能描述 | 分支逻辑 | 配置文件 |
|-------|---------|------|---------|---------|---------|
| story_analyst | `src/graphs/nodes/story_analyst_node.py` | agent | 分析小说章节，生成结构化的故事线 | - | `config/story_analyst_llm_cfg.json` |
| outline_writer | `src/graphs/nodes/outline_writer_node.py` | agent | 基于故事线生成详细的故事大纲 | - | `config/outline_writer_llm_cfg.json` |
| script_generator | `src/graphs/nodes/script_generator_node.py` | agent | 根据大纲创作完整的剧本内容 | - | `config/script_generator_llm_cfg.json` |
| segment_analyst | `src/graphs/nodes/segment_analyst_node.py` | agent | 分析剧本中的关键片段，提取重要信息 | - | `config/segment_analyst_llm_cfg.json` |
| shot_designer | `src/graphs/nodes/shot_designer_node.py` | agent | 设计每个片段的分镜方案，生成详细的分镜提示词 | - | `config/shot_designer_llm_cfg.json` |
| markdown_generator | `src/graphs/nodes/markdown_generator_node.py` | task | 将工作流输出格式化为 Markdown 文档并保存到本地 | - | - |

**类型说明**: task(task节点) / agent(大模型) / condition(条件分支) / looparray(列表循环) / loopcond(条件循环)

## 子图清单
| 子图名 | 文件位置 | 功能描述 | 被调用节点 |
|-------|---------|------|---------|-----------|
| - | - | - | - |

## 技能使用
- 所有 Agent 节点使用 `coze_coding_dev_sdk` 的大语言模型技能
- 支持 OpenAI 兼容接口的模型调用

## 核心模块说明

### 1. 错误处理系统 (`src/utils/error/`)
- **功能**: 提供 6 位错误码体系、错误分类、错误统计功能
- **核心组件**:
  - `codes.py`: 错误码定义 (ErrorCode, ErrorCategory)
  - `exceptions.py`: 自定义异常类 (VibeCodingError)
  - `patterns.py`: 错误模式匹配表
  - `classifier.py`: 错误分类器 (ErrorClassifier)

### 2. 工作流核心 (`src/graphs/`)
- **功能**: 定义和编排工作流图
- **核心组件**:
  - `state.py`: 全局状态、图输入输出、节点输入输出定义
  - `graph.py`: 工作流图编排
  - `nodes/`: 节点实现

### 3. 工具类 (`src/utils/`)
- **`file/`**: 文件处理工具
  - `file.py`: File 类型定义、文件操作 (FileOps)
- **`helper/`**: 辅助函数
  - `agent_helper.py`: Agent 消息转换、流式响应
  - `graph_helper.py`: 图辅助函数
- **`log/`**: 日志系统
  - `common.py`: 通用日志
  - `config.py`: 日志配置
  - `err_trace.py`: 错误追踪
  - `loop_trace.py`: 循环追踪
  - `node_log.py`: 节点日志
  - `parser.py`: 日志解析
  - `write_log.py`: 日志写入
- **`messages/`**: 消息处理
  - `client.py`: 客户端消息定义
  - `server.py`: 服务端消息定义
- **`openai/`**: OpenAI 兼容接口
  - `handler.py`: 请求处理器
  - `converter/`: 消息转换器
  - `types/`: 类型定义
- **`runnable/`**: Runnable 包装器
  - `wrapper.py`: 函数转 RunnableLambda

### 4. 存储层 (`src/storage/`)
- **`database/`**: 数据库集成
  - `db.py`: 数据库操作
  - `shared/model.py`: 共享数据模型
- **`memory/`**: 内存存储
  - `memory_saver.py`: LangGraph 内存检查点保存器
- **`s3/`**: S3 对象存储
  - `s3_storage.py`: S3 存储操作

## 工作流流程

```
输入: novel_chapters (小说章节内容)
  ↓
[story_analyst] → storyline (故事线)
  ↓
[outline_writer] → outline (故事大纲)
  ↓
[script_generator] → script (剧本)
  ↓
[segment_analyst] → segments (片段列表)
  ↓
[shot_designer] → shot_designs (分镜设计)
  ↓
[markdown_generator] → markdown_file_path (Markdown 文档路径)
  ↓
输出: GraphOutput
```

## 配置文件清单

| 配置文件 | 节点 | 说明 |
|---------|------|------|
| `config/story_analyst_llm_cfg.json` | story_analyst | 故事师节点的大模型配置 |
| `config/outline_writer_llm_cfg.json` | outline_writer | 大纲生成节点的大模型配置 |
| `config/script_generator_llm_cfg.json` | script_generator | 剧本生成节点的大模型配置 |
| `config/segment_analyst_llm_cfg.json` | segment_analyst | 片段分析节点的大模型配置 |
| `config/shot_designer_llm_cfg.json` | shot_designer | 分镜设计节点的大模型配置 |

每个配置文件包含以下字段：
- `config`: 模型配置 (model, temperature, top_p, max_completion_tokens, thinking, api_key, base_url)
- `tools`: 工具列表
- `sp`: 系统提示词 (支持 Jinja2 模板)
- `up`: 用户提示词 (支持 Jinja2 模板)

## 脚本清单

| 脚本文件 | 功能 | 使用方法 |
|---------|------|---------|
| `scripts/download_server.py` | 下载服务 | `python scripts/download_server.py` |
| `scripts/download_to_desktop.py` | 下载到桌面 | `python scripts/download_to_desktop.py` |
| `scripts/auto_download_server.py` | 自动下载服务 | `python scripts/auto_download_server.py` |

## 测试文件

| 测试文件 | 功能 |
|---------|------|
| `src/utils/error/test_classifier.py` | 错误分类器测试 |

## 资源文件

| 目录 | 用途 |
|-----|------|
| `assets/mock/` | 存放测试用的模拟数据文件 |

## 环境变量

| 变量名 | 说明 | 默认值 |
|-------|------|-------|
| `COZE_WORKSPACE_PATH` | 项目工作目录路径 | - |
| `OPENAI_API_KEY` | OpenAI API 密钥 | - |
| `OPENAI_BASE_URL` | OpenAI API 端点 | - |

## 关键依赖

| 包名 | 版本 | 用途 |
|-----|------|------|
| langgraph | 1.0 | 工作流编排 |
| langchain | 1.0 | LLM 集成 |
| pydantic | 2.x | 数据验证 |
| jinja2 | - | 模板渲染 |

## 常见操作

### 1. 添加新节点
参考 `README.md` 中的"开发指南"章节

### 2. 修改节点配置
编辑对应节点的 JSON 配置文件

### 3. 调试错误
查看日志文件：`/app/work/logs/bypass/app.log`

### 4. 测试工作流
```bash
python -m src.main --test
```

### 5. 启动下载服务
```bash
python scripts/auto_download_server.py
# 访问 http://localhost:9999
```

## 注意事项

1. **导入规范**:
   - 所有 import 语句必须放在文件最顶部
   - 禁止在函数内部 import
   - 禁止使用 `src.` 前缀导入

2. **节点函数签名**:
   - 必须使用三个参数: (state, config, runtime)
   - runtime 类型必须是 `Runtime[Context]`
   - 禁止使用 GlobalState 作为节点入参/出参

3. **错误处理**:
   - 使用 try-except 捕获异常
   - 使用错误分类器分类错误
   - 记录详细错误日志

4. **类型注解**:
   - 所有变量必须显式类型标注
   - 函数参数和返回值必须标注类型
   - Optional 类型使用前必须判空

## 版本历史

### v1.0.0
- 初始版本
- 实现视频创作工作流
- 实现错误处理系统
- 实现 OpenAI 兼容接口
