# start-ai-agent-study

AI Agent开发入门学习笔记

## 搭建环境

下载llama.cpp

https://llama.app/

命令文档：https://github.com/ggml-org/llama.cpp/blob/master/tools/cli/README.md

下载地址：https://github.com/ggml-org/llama.cpp/releases

在`llama.cpp`安装路径下新建文件夹`models`

到Hugging Face下载小模型

国内地址：https://hf-mirror.com/，选择GGUF

```sh
# 运行一个本地 GGUF 模型文件
llama cli -m ./models/Qwen3-VL-4B-Instruct-Q4_K_M.gguf -p "你是什么大模型？"

# 启动服务
llama serve -m ./models/Qwen3-VL-4B-Instruct-Q4_K_M.gguf --port 8765
# openai接口格式的地址 http://localhost:8765/v1
```

```sh
python -m venv venv
pip install -r requirements.txt
```

## 01

- `01hello`简单调用模型
- `02role`多角色调用模型
- `03history`多轮历史对话
- `04param`配置参数:temperature、max_tokens
- `05stream`SSE流式输出
- `06tool_calling`工具调用
- `07format`结构化输出：JSON提示词
- `08json`结构化输出：JSON Schema
- `09json-strict`结构化输出：强制JSON Schema
- `10json-pydantic`结构化输出pydantic
- `11token`token使用情况
- `demo`用fastapi搭建简单的AI对话

## 02

- `01agent_loop`ReAct模式
- `02tool_decorator`工具注册机制：装饰器注册
- `03tool_schema`工具注册机制：Schema 自动生成
- `04history-n`上下文管理：历史裁剪策略保留最近n条
- `05history-summarize`上下文管理：摘要压缩
- `06history-store`长期记忆存储
- `07permission`操作授权
- `08todo-list`任务清单
- `09limit_loop`终止条件：最大循环次数
- `10terminal-stream`python手动中断SSE
- `11stop-chat`js fetch手动中断会话
- `12stop-sse-chat`js fetch手动中断SSE会话
- `13subagent`:主 Agent 分发任务给子 Agent

## 03

- `01use-skills`扫描skill并加载
- `02ask-question`发起补充内容问题
- `03use-mcp`搭建MCP服务
- `04use-mcp-agent`搭建MCP服务
- `04hook`生命周期注入hook
- `05long-context`长上下文管理
- `06Cembeding`嵌入模型embeding
