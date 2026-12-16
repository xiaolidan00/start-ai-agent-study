from pathlib import Path
import os
import yaml

SKILLS_DIR = Path('workspace/skills')
SKILLS_DIR_A = SKILLS_DIR.absolute()
print(f'SKILLS_DIR={SKILLS_DIR_A}')


def parse_skills(txt: str, skillPath: str):
    t = txt[3:len(txt)]
    idx = t.find('---')
    if idx >= 0:
        t = t[0:idx]
    content = txt[idx + 6:len(txt)]
    config = yaml.safe_load(t)
    return {
        'skillPath': skillPath,
        'name': config['name'],
        'description': config['description'],
        'content': content
    }


def scan_skills():

    if not SKILLS_DIR.exists():
        print('skills path not exist')
        return {}
    # 获取skill路径下的所有目录
    skillList = sorted(SKILLS_DIR.iterdir())
    result = {}
    for d in skillList:
        # 排除掉非文件夹的
        if not d.is_dir():
            continue
        # 检查文件夹是否包含SKILL.md文件
        skillFile = d.joinpath('SKILL.md')
        if skillFile.exists():
            skillcontent = skillFile.read_text()
            config = parse_skills(skillcontent, d.absolute())
            result[config['name']] = config
    return result
