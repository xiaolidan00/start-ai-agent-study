import os
import subprocess
import json
from pathlib import Path
import glob
from openai import OpenAI  
from openai_toolchain import tool, tool_registry
from pydantic import BaseModel, Field
from typing import  Iterable
# LLM
client = OpenAI(api_key='no-key', base_url="http://127.0.0.1:8765/v1")

WORK_DIR = Path('workspace')
MAX_LOOP=5
loop_count=0


def checkPermission(p: str) -> Path:
    newPath = Path(p)
    if newPath.is_absolute():
        if not newPath.is_relative_to(WORK_DIR):
            yn = input(f'是否允许访问{newPath.absolute()}?(Y/N)：')
            if yn.lower() == 'y':
                return newPath
            else:
                return False
        else:
            return newPath
    else:
        path = (WORK_DIR).joinpath(p)
        if not path.is_relative_to(WORK_DIR):
            yn = input(f'是否允许访问{path.absolute()}?(Y/N)：')
            if yn.lower() == 'y':
                return path
            else:
                return False
        else:
            return path


@tool
def read_file(filePath: str) -> str:
    """
    读取filePath文件的内容
    参数：
        filePath string 文件路径
    """
    try:
        p = checkPermission(filePath)
        if p:
            with open(p, "r+") as fo:
                txt = fo.read()
                return f'读取成功，内容为:\n{txt}'
        else:
            print('no permission')
            return '(no permission)'
    except FileNotFoundError:
        print("File is not found.")
        return '(File is not found)'


@tool
def write_file(filePath: str, content: str) -> bool:
    """
    给filePath文件写入content内容
    参数：
        filePath string 文件路径
        content  string 需写入的内容
    """
    try:
        p = checkPermission(filePath)
        if p:
            with open(p, "w") as fo:
                fo.write(content)
                return '写入成功'
        else:
            print('no permission')
            return '(no permission)'
    except OSError as e:
        return f"Error: {e}"


@tool
def create_dir(filePath: str) -> bool:
    """
    创建路径为filePath的文件夹
    参数：
        filePath string 文件路径         
    """
    try:
        p = checkPermission(filePath)
        if p:
            if not p.exists():
                os.mkdir(p)
                return f'创建文件夹{p}成功'
            else:
                return f'文件夹{p}已存在，无需创建'
        else:
            print('no permission')
            return '(no permission)'
    except OSError as e:
        return f"Error: {e}"


@tool
def run_cmd(cmd: str) -> str:
    """
    执行cmd命令
    参数：
        cmd  string 命令,如`dir`查看目录下文件和文件夹
    """
    try:
        r = subprocess.run(cmd,
                           shell=True,
                           cwd=WORK_DIR,
                           capture_output=True,
                           text=True,
                           timeout=120)
        out = (r.stdout + r.stderr).strip()
        return out[:50000] if out else "(no output)"
    except subprocess.TimeoutExpired:
        return "Error: Timeout (120s)"
    except (FileNotFoundError, OSError) as e:
        return f"Error: {e}"


@tool
def run_glob(pattern: str) -> str:
    """
    使用glob模式批量查找文件
    参数：
        pattern string 文件路径通配符
    """
    try:
        results = []
        for path in glob.glob(pattern, root_dir=WORK_DIR):
            if (WORK_DIR / path).resolve().is_relative_to(WORK_DIR):
                results.append(path)
        if len(results) > 0:
            return '\n'.join(results)
        return '(no matches)'
    except Exception as e:
        return f"Error: {e}"


 
@tool
def write_todo(todos: list) -> str:
    """
    生成或更新任务清单列表
    参数:
        todos Array<{todo:str,status:str}> 任务清单列表,todo是任务事项描述，status是任务状态，可选'待开始', '进行中', '已完成'，默认'待开始'
    """
    content = ''
    okcount=0
    for item in todos:
        content += f'- [{item['status']}]{item['todo']}\n'
        if item['status']=='已完成':
            okcount+=1
    if len(todos)==okcount:
        return '全部任务已完成，退出循环'
    return content


# 工具
tools = tool_registry.get_openai_tools()
# 记忆
messages= [{
    "role":
    "system",
    "content":
    '''
    你是AI助手，
    
    可以使用以下工具：
    ## 生成或更新任务清单列表可以使用write_todo工具
    根据任务情况，将任务进行分解细化，生成任务清单列表，根据任务清单列表依次执行任务，并在执行任务过程中不断更新任务清单每项的状态，直至全部完成
    如：讲一个关于仓鼠的睡前故事并写入到`hello/仓鼠.txt`文件中
    任务清单列表如下
    - [已完成]生成关于仓鼠的睡前故事
    - [进行中]创建文件夹'hello'
    - [待开始]写入到`hello/仓鼠.txt`

    第一轮：
    1. 生成关于仓鼠的睡前故事并输出
    2. write_todo更新任务清单状态
    第二轮：
    1. 创建文件夹'hello'
    2. write_todo更新任务清单状态
    第三轮：
    1. 写入到`hello/仓鼠.txt`
    2. write_todo更新任务清单状态
    全部任务已完成，退出循环

   
    ## 读取文件可以使用read_file工具
    ## 给文件修改或写入内容可以使用write_file工具
    ##  执行命令可以使用run_cmd工具
    ## 查找文件可以使用run_glob工具
    ## 创建文件夹可以使用create_dir工具
    注意：
    写入文件前先判断文件夹是否存在，若不存在请创建对应文件夹再写入文件
    '''
}]
TOOL_MAP = {
    'run_cmd': run_cmd,
    'write_file': write_file,
    'read_file': read_file,
    'run_glob': run_glob,
    'create_dir': create_dir,
    'write_todo': write_todo
}
 

# 循环
def agent_loop():
    global messages
    global loop_count
    while True :
        if(loop_count>=MAX_LOOP):
            print('超过最大循环次数，退出循环')             
            return
        response = client.chat.completions.create(
            model="qwen",
            messages=messages,
            stream=False,
            tools=tools  # 注册工具
        )
        loop_count+=1
       
        for msg in response.choices:
            result=msg.message
            if result.tool_calls:
                for tool_call in result.tool_calls:
                    func_name = tool_call.function.name
                    # 执行本地函数
                    if func_name in TOOL_MAP:
                        print(f'tool_call.fun={func_name}')
                        print(
                            f'tool_call.func_args={ tool_call.function.arguments}')
                        # 注意：arguments 是 JSON 字符串，必须解析
                        func_args = json.loads(tool_call.function.arguments)
                        result = TOOL_MAP[func_name](**func_args)
                        print(f'return={ json.dumps(result, ensure_ascii=False)}')
                        if func_name=='write_todo':
                            # 过滤掉todo，只保留最新的todo清单
                            msgList=[]                            
                            for msg in messages:
                                if msg['role']=='tool' and msg['tool_call_fun']== 'write_todo':
                                    continue
                                msgList.append(msg)
                            messages=msgList                        
                        if result=='全部任务已完成，退出循环':
                            return
                        messages.append({
                                "role":
                                "tool",
                                'tool_call_fun':func_name,
                                "tool_call_id":
                                tool_call.id,
                                "content":
                                json.dumps(result, ensure_ascii=False)
                            })
                print("\n---------")
            else:
                # 助手回答加入到历史消息中
                messages.append({"role": "assistant", "content": result.content})
                # 输出助手的回复
                print(result.content)
                print("\n---------")
                if result.content.find('全部任务已完成，退出循环'):
                    return
            


# 循环
while True:
    s = input('请输入你的任务：')
    if s == 'C':
        break
    messages.append({'role': "user", "content": s})
    loop_count=0
    agent_loop()
"""
生成一份ai agents的学习计划表，并写入到plan.md文件中
"""