import json
from openai import OpenAI
from openai_toolchain import tool_registry
from tool import read_file, write_file, create_dir, run_cmd, run_glob, write_todo,run_python
from skill import scan_skills
from openai_toolchain import tool

SKILL_MAP = scan_skills()

@tool
def reload_skills():
    """
    重新扫描skills目录，更新技能列表
    """
    global SKILL_MAP
    SKILL_MAP = scan_skills()
    initMsg()
    return '更新技能表成功'



@tool
def load_skill(name:str):
    """
    根据name获取技能的内容
    参数：
        name string 技能名称
    """
    s=SKILL_MAP[name]
    if s:
        return f'{name}技能的所在目录为{s['skillPath']}，技能内容为：{s['content']}'
    else:
        return f'{name} skills not found'
    
@tool
def ask_question(q:list)->str:
    """
当用户需求不明确时，可以让用户补充内容，回答问题确认需求
    参数：
        q Array<{title:string,A:string,B:string,C:string}> 问题列表，其中title问题描述，A是A推荐选项，B是B推荐选项，C是C推荐选项
    """
    ouput=''
    print('---补充内容---')
    for item in q:
        t=f'问题描述：{item['title']}?\n'
        print(t)
        print(f'A.{item['A']}')
        print(f'B.{item['B']}')
        print(f'C.{item['C']}')
        print('D.自定义输入')
        ouput+=t
        a=input('\n请输入选择:')
        b=a.upper()
        if b=='D':
            c=input('请输入自定义内容：')
            ouput+=f'回答：{c}\n'            
        elif b=='A'or b=='B' or b=='C':
            ouput+=f'回答：{item[b]}\n'
        print('\n')
    
    return ouput


client = OpenAI(api_key='no-key', base_url="http://127.0.0.1:8765/v1")



# 工具
tools = tool_registry.get_openai_tools()
TOOL_MAP = {
     'run_cmd': run_cmd,
    'write_file': write_file,
    'read_file': read_file,
    'run_glob': run_glob,
    'create_dir': create_dir,
    'write_todo':write_todo,
    'load_skill':load_skill,
    'reload_skills':reload_skills,
    'run_python':run_python,
    'ask_question':ask_question
}

def list_skills():
    ouput=''
    for k in SKILL_MAP:
        item=SKILL_MAP[k]
        ouput+=f'- {item['name']}:{item['description']}\n'
    return ouput

def list_tools():
    ouput=''
    for t in tools:         
        ouput+=f'- {t['function']['name']}:{t['function']['description']}\n'
    return ouput

messages = []

def initMsg():
    with open('./03/AGENTS1.md') as fo:
        todoMD=fo.read()
        m={
                'role':'system',
                'content':todoMD.replace('--TOOLS--',list_tools()).replace('--SKILLS--',list_skills())
            } 
        if len(messages)>0:      
            messages[0] =m
        else:
            messages.append(m)
    
initMsg()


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
            tools=tools  # 注册工具
        )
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
                        fun_return = TOOL_MAP[func_name](**func_args)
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
帮忙生成一份git日志周报生成器的开发规划，并写入到report.md文件中
"""
