import json
from openai import OpenAI
from openai_toolchain import tool, tool_registry
from tool import read_file, write_file, create_dir, run_cmd, run_glob, write_todo
# LLM
client = OpenAI(api_key='no-key', base_url="http://127.0.0.1:8765/v1")


@tool
def subagent_task(task: str) -> str:
    """
    AI任务助手    
    可以使用以下工具：
    ## 读取文件可以使用read_file工具
    ## 给文件修改或写入内容可以使用write_file工具
    ##  执行命令可以使用run_cmd工具
    ## 查找文件可以使用run_glob工具
    ## 创建文件夹可以使用create_dir工具
    注意：
    写入文件前先判断文件夹是否存在，若不存在请创建对应文件夹再写入文件

    参数：
        task string 任务描述
    """
    msgList = [{
        "role":
        'system',
        'content':
        '''
你是AI任务助手，如果任务完成，请返回：已完成任务
    可以使用以下工具：
    ## 读取文件可以使用read_file工具
    ## 给文件修改或写入内容可以使用write_file工具
    ##  执行命令可以使用run_cmd工具
    ## 查找文件可以使用run_glob工具
    ## 创建文件夹可以使用create_dir工具
    注意：
    写入文件前先判断文件夹是否存在，若不存在请创建对应文件夹再写入文件    
'''
    }, {
        'role': 'user',
        'content': task
    }]
    ouput = ''
    print('-----subagent_task start-----\n')
    for _ in range(10):  # 限制循环次数
        response = client.chat.completions.create(
            model="qwen",
            messages=msgList,
            stream=False,
            tools=subTools  # 注册工具
        )
        for msg in response.choices:
            result = msg.message
            if result.tool_calls:
                for tool_call in result.tool_calls:
                    func_name = tool_call.function.name
                    # 执行本地函数
                    if func_name in SUB_TOOL_MAP:
                        print(f'subagent_task tool_call.fun={func_name}')
                        print(
                            f'subagent_task tool_call.func_args={ tool_call.function.arguments}'
                        )
                        # 注意：arguments 是 JSON 字符串，必须解析
                        func_args = json.loads(tool_call.function.arguments)
                        result = SUB_TOOL_MAP[func_name](**func_args)
                        resultstr = json.dumps(result, ensure_ascii=False)
                        print(f'subagent_task return={ resultstr}')
                        msgList.append({
                            "role":
                            "tool",
                            'tool_call_fun':
                            func_name,
                            "tool_call_id":
                            tool_call.id,
                            "content":
                            json.dumps(result, ensure_ascii=False)
                        })
                        ouput += f'tool_call.fun={func_name}\ntool_call.func_args={ tool_call.function.arguments}\nreturn={resultstr}\n'
                print("\n---------")
            else:
                # 助手回答加入到历史消息中
                msgList.append({
                    "role": "assistant",
                    "content": result.content
                })
                ouput += f'AI回答：{result.content}\n'
                # 输出助手的回复
                print(result.content)
                if '已完成任务' in result.content:
                    print('-----subagent_task end-----\n')
                    return f'{ouput}'
                print("\n---------")

    print('-----subagent_task end-----\n')
    return f'{ouput}超出任务循环次数,退出循环'


TOOL_MAP = {'write_todo': write_todo, 'subagent_task': subagent_task}

SUB_TOOL_MAP = {
    'run_cmd': run_cmd,
    'write_file': write_file,
    'read_file': read_file,
    'run_glob': run_glob,
    'create_dir': create_dir,
}

# 工具
tools = tool_registry.get_openai_tools()
toolList = {}
for t in tools:
    toolList[t['function']['name']] = t

mainTools = [toolList['write_todo'], toolList['subagent_task']]
subTools = [
    toolList['read_file'], toolList['write_file'], toolList['create_dir'],
    toolList['run_cmd'], toolList['run_glob']
]
# 记忆
messages = [{
    "role":
    "system",
    "content":
    '''
    你是AI助手，如果全部任务已完成，请返回：全部任务已完成，退出循环

    执行流程：根据用户输入任务使用write_todo工具进行任务拆解，生成任务清单，然后调用subagent_task工具执行任务
    
    可以使用以下工具：
    ## 生成或更新任务清单列表可以使用write_todo工具
    根据任务情况，将任务进行分解细化，生成任务清单列表，根据任务清单列表依次执行任务，并在执行任务过程中不断更新任务清单每项的状态，直至全部完成

    如：讲一个关于仓鼠的睡前故事并写入到`hello/仓鼠.txt`文件中
    任务清单列表如下
    - [已完成]生成关于仓鼠的睡前故事
    - [进行中]生成关于仓鼠的睡前故事    
    - [已完成]写入到`仓鼠.txt`

    第一轮：
    1. 生成关于仓鼠的睡前故事并输出
    2. write_todo更新任务清单状态   
    第二轮：
    1. 检查hello文件夹是否存在，不存在则创建hello文件夹
    2. write_todo更新任务清单状态
    第三轮：
    2. 将上面生成的内容写入到`hello/仓鼠.txt`
    3. write_todo更新任务清单状态
    全部任务已完成，退出循环

    ## 调用子agent去执行任务可以使用subagent_task工具
    '''
}]


def filter_todo():
    global messages
    msgList = []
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
            tools=mainTools,  # 注册工具
            tool_choice='auto')
        for msg in response.choices:
            result = msg.message
            if result.tool_calls:
                for tool_call in result.tool_calls:
                    func_name = tool_call.function.name
                    # 执行本地函数
                    if func_name in TOOL_MAP:
                        print(f'tool_call.fun={func_name}')
                        print(
                            f'tool_call.func_args={ tool_call.function.arguments}'
                        )
                        # 注意：arguments 是 JSON 字符串，必须解析
                        func_args = json.loads(tool_call.function.arguments)
                        result = TOOL_MAP[func_name](**func_args)
                        print(
                            f'return={ json.dumps(result, ensure_ascii=False)}'
                        )
                        if func_name == 'write_todo':
                            if result == '全部任务已完成，退出循环':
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
                            json.dumps(result, ensure_ascii=False)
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
