# 本地部署指南

这个项目是从 Coze 下载的工作流，已经为您配置好了本地运行环境。

## 1. 环境准备

确保您的电脑上已经安装了 Python 3.8 或以上版本。

## 2. 安装依赖

双击运行 `install_deps.bat` 脚本，或者在命令行中运行：

```bash
pip install -r requirements.txt
```

## 3. 配置环境

项目根目录下已经为您创建了 `.env` 文件，其中配置了 `COZE_WORKSPACE_PATH`。

如果需要修改 LLM 的配置（如 API Key），请修改 `config/` 目录下的 JSON 配置文件，或者在 `.env` 中添加相应的环境变量（如果代码支持）。
目前的配置文件中已经包含了一个默认的 API Key 和 Base URL。

## 4. 运行工作流

双击运行 `run_local.bat` 脚本。它会提示您输入文本内容。

或者在命令行中运行：

```bash
python src/main.py -m flow -i "您的输入内容"
```

## 常见问题

- 如果提示 `python` 不是内部或外部命令，请确保 Python 已安装并添加到系统 PATH 环境变量中。
- 如果运行时报错缺少模块，请重新运行安装依赖步骤。
