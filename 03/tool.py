import os
import subprocess
from pathlib import Path
import glob
from openai_toolchain import tool

WORK_DIR = Path('workspace')
WORK_DIR_A=WORK_DIR.absolute()
print(f'WORK_DIR={WORK_DIR_A}')
if not WORK_DIR.exists():
    os.mkdir(WORK_DIR)



# 判断路径是否允许访问
def checkPermission(p: str) -> Path:
    newPath = Path(p)
    if newPath.is_absolute():
        aPath = newPath.absolute()
        if not str(aPath).startswith(str(WORK_DIR_A)):
            yn = input(f'是否允许访问{aPath}?(Y/N)：')
            if yn.lower() == 'y':
                return newPath
            else:
                return False
        else:
            return newPath
    else:
        path1 = (WORK_DIR).joinpath(p)
        if not path1.is_relative_to(WORK_DIR):
            yn = input(f'是否允许访问{path1.absolute()}?(Y/N)：')
            if yn.lower() == 'y':
                return path1
            else:
                return False
        else:
            return path1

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
                return f'读取{filePath}成功，内容为:\n{txt}'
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
                return f'{filePath}写入成功'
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
def run_python(code: str) -> str:
    """
    执行python代码并返回结果
    参数：
        code  string python代码
    """
    try:
        # 使用 eval 进行计算，限制内置函数以保证安全
        result = eval(code, {"__builtins__": {}}, {})
        return f'python代码运行成功，运行结果为：\n{str(result)}'
    except Exception as e:
        return f"python代码运行失败: {str(e)}"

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
    生成任务清单列表或更新任务清单列表状态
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

