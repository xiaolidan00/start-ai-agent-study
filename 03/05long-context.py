import json
from openai import OpenAI
from openai_toolchain import tool, tool_registry
from tool import read_file, write_file, create_dir, run_cmd, run_glob, write_todo
# LLM
client = OpenAI(api_key='no-key', base_url="http://127.0.0.1:8765/v1")

# 工具
tools = tool_registry.get_openai_tools()

def list_tools():
    ouput=''
    for t in tools:         
        ouput+=f'- {t['function']['name']}:{t['function']['description'].strip()}\n'
    return ouput
# 记忆
messages: list[dict] = []

def initMsg():
    with open('./03/AGENTS2.md') as fo:
        todoMD=fo.read()
        m={
                'role':'system',
                'content':todoMD 
            } 
        if len(messages)>0:      
            messages[0] =m
        else:
            messages.append(m)
initMsg()

MAX_CONTENT=100
MAX_MSG_LEN=10
MAX_TOKEN=8192

msg_map:dict[str,str]={}

def get_detail_msg(s:str)->str:
    """通过压缩后内容："""

def summarizeMsg(s: str):
    """压缩内容"""
    if len(s) > MAX_CONTENT:
        response = client.responses.create(
            model="qwen",
            instructions="你是AI助手,将给出内容总结成100字以内的摘要",
            input=s,
        )
        # 缓存压缩前的内容，方便搜索
        msg_map[response.output_text]=s
        return '压缩后内容：'+response.output_text
    else:
        return s

def handle_msg():
    """处理消息对话"""
    global messages
    msgList=messages.copy()
    # 截取前三条和后七条，限制长度为10,忽略中间的部分
    l=len(msgList)
    if l>MAX_MSG_LEN:
       msgList=msgList[:3]+msgList[l-7:]
    
    # 压缩对话内容
    i=1
    while i<len(messages):
        item=messages[i]         
        item['content']=summarizeMsg(item['content'])
    


def filter_todo():
    global messages
    msgList: list[dict] = []
    for msg in messages:
        if (msg['role'] == 'tool' and msg['tool_call_fun'] == 'write_todo'):
            continue
        msgList.append(msg)
    messages = msgList


# 循环
def agent_loop():
    global messages
    while True:
        response = client.chat.completions.create(
            model="qwen",
            messages=messages,
            stream=False,
            tools=tools  # 注册工具
        )
        for msg in response.choices:
            result = msg.message
            if result.tool_calls:
                for tool_call in result.tool_calls:
                    func_name = tool_call.function.name
                    # 执行本地函数
                    if tool_registry.get_tool(func_name):
                        print(f'tool_call.fun={func_name}')
                        print(
                            f'tool_call.func_args={ tool_call.function.arguments}'
                        )
                        # 注意：arguments 是 JSON 字符串，必须解析
                        func_args = json.loads(tool_call.function.arguments)
                        fun_return = tool_registry.call_tool(func_name,func_args)
                        print(
                            f'return={ json.dumps(fun_return, ensure_ascii=False)}'
                        )
                        if func_name == 'write_todo':
                            if fun_return == '全部任务已完成，退出循环':
                                return
                            # 过滤掉todo，只保留最新的todo清单
                            filter_todo()

                        messages.append({
                            "role":
                            "tool",
                            'tool_call_fun':
                            func_name,
                            "tool_call_id":
                            tool_call.id,
                            "content":
                            json.dumps(fun_return, ensure_ascii=False)
                        })

                print("\n---------")
            else:
                # 助手回答加入到历史消息中
                messages.append({
                    "role": "assistant",
                    "content": result.content
                })
                # 输出助手的回复
                print(result.content)
                print("\n---------")
                if '全部任务已完成，退出循环' in result.content:
                    return


# 循环
while True:
    s = input('请输入你的任务：')
    if s == 'C':
        break
    messages.append({'role': "user", "content": s})
    agent_loop()
"""
生成一份ai agents的学习计划表，并写入到plan.md文件中
制定一份python的学习计划，并写入到plan/python.md文件中
"""
