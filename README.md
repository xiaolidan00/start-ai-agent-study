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
llama serve -m ./models/Qwen3-VL-4B-Instruct-Q4_K_M.gguf --port 8765 --ctx-size 8192
# openai接口格式的地址 http://localhost:8765/v1
```

```sh
python -m venv venv
pip install -r requirements.txt
```

## embeding模型

https://www.modelscope.cn/models/BAAI/bge-large-zh-v1.5

https://hf-mirror.com/CompendiumLabs/bge-large-zh-v1.5-gguf
https://hf-mirror.com/BAAI/bge-large-zh-v1.5

```sh

llama serve -m ./models/bge-large-zh-v1.5-q4_k_m.gguf --port 8766 --embedding
llama serve -m ./models/bge-reranker-large-q4_k_m.gguf --port 8777 --reranking
# 下载embeding模型
git clone https://www.modelscope.cn/BAAI/bge-large-zh-v1.5.git

# 下载重排序embeding模型
git clone https://www.modelscope.cn/BAAI/bge-reranker-large.git
```

https://hf-mirror.com/hedao/bge-reranker-large-Q4_K_M-GGUF/

https://hf-mirror.com/BAAI/bge-reranker-large/

https://www.modelscope.cn/models/BAAI/bge-reranker-large

https://public.ukp.informatik.tu-darmstadt.de/reimers/sentence-transformers/v0.2/

`all-minilm-l6-v2/onnx.tar.gz`

解压放到用户目录下
`.cache\chroma\onnx_models\all-MiniLM-L6-v2`

## 01

- [x] `01hello`简单调用模型
- [x] `02role`多角色调用模型
- [x] `03history`多轮历史对话
- [x] `04param`配置参数:temperature、max_tokens
- [x] `05stream`SSE流式输出
- [x] `06tool_calling`工具调用
- [x] `07format`结构化输出：JSON提示词
- [x] `08json`结构化输出：JSON Schema
- [x] `09json-strict`结构化输出：强制JSON Schema
- [x] `10json-pydantic`结构化输出pydantic
- [x] `11token`token使用情况
- [x] `demo`用fastapi搭建简单的AI对话

## 02

- [x] `01agent_loop`ReAct模式
- [x] `02tool_decorator`工具注册机制：装饰器注册
- [x] `03tool_schema`工具注册机制：Schema 自动生成
- [x] `04history-n`上下文管理：历史裁剪策略保留最近n条
- [x] `05history-summarize`上下文管理：摘要压缩
- [x] `06history-store`长期记忆存储
- [x] `07permission`操作授权
- [x] `08todo-list`任务清单
- [x] `09limit_loop`终止条件：最大循环次数
- [x] `10terminal-stream`python手动中断SSE
- [x] `11stop-chat`js fetch手动中断会话
- [x] `12stop-sse-chat`js fetch手动中断SSE会话
- [x] `13subagent`:主 Agent 分发任务给子 Agent

## 03

- [x] `01use-skills`扫描skill并加载
- [x] `02ask-question`发起补充内容问题
- [x] `03use-mcp`搭建MCP服务
- [x] `04use-mcp-agent`搭建MCP服务

## 04 langGraph

- [x] `01langGraph-first`节点
- [x] `02langGraph-pydantic`校验字段
- [x] `03langGraph-interrupt`人工审批后继续
- [x] `04langGraph-supervisor`主管模式
- [x] `05langGraph-swarn`群体协作模式
- [x] `06langGraph-checkpointer`持久化、会话与断点续跑
- [x] `07langGraph-route`条件路由
- [x] `08langGraph-chat`多轮对话
- [x] `09langGraph-ReAct` ReAct
- [x] `10langGraph-stream`流式输出工具调用过程
- [x] `09langGraph-sqlite`记忆持久化存储，查看历史记录

### 05 embedding RAG

- [x] `01flag-embedding`嵌入模型embeding
- [x] `02sentence_transformers`嵌入模型embeding
- [x] `03sentence_transformers`
- [x] `04transformers`加载模型
- [x] `05flag-reranker`重排序
- [x] `06transformers-reranker`重排序
- [x] `07relate`历史内容相关性
- [x] `08chroma`向量数据库历史内容相关性
- [x] `09token-count`计算token
- [x] `10embeding-api`embedding接口调用
- [x] `11memory`记忆管理
- [x] `12importance`重要性评分
- [x] `13kmean`记忆聚类压缩
- [x] `14reranker-api`reranker接口调用
- [x] `15rag-base`rag基础相关性搜索
- [x] `16rag-reranking`rag重排序搜索

### 06

、超时、限流错误

- [x] `01read_file`读取文档内容
- [x] `02web_search`网络关键词搜索
- [x] `03split_chunk`内容分块
- [x] `04stream_interrupt`流式输出中断处理
- [ ] 错误恢复：断点续传、断点续跑、服务熔断降级、超时控制

langChain
