#!/usr/bin/env python3
"""
一键新增学生 Docker 靶场容器
用法: python add_student.py
"""

import json
import os
import re
import subprocess
import sys
import tempfile

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STUDENTS_FILE = os.path.join(BASE_DIR, "students.json")
COMPOSE_FILE = os.path.join(BASE_DIR, "docker-compose.yml")
REMOTE_DIR = "/home/muyouling/docker-lab"

# pinyin 映射（覆盖常见汉字，可按需扩展）
PINYIN_MAP = {
    '杨':'yang', '智':'zhi', '文':'wen',
    '马':'ma', '童':'tong', '妍':'yan',
    '吴':'wu', '佳':'jia', '一':'yi',
    '李':'li', '鑫':'xin', '洋':'yang',
    '周':'zhou', '志':'zhi', '恒':'heng',
    '王':'wang', '怡':'yi', '璇':'xuan',
    '张':'zhang', '诗':'shi', '曼':'man',
    '侯':'hou', '禹':'yu', '驰':'chi',
    '刘':'liu', '赵':'zhao', '陈':'chen',
    '孙':'sun', '黄':'huang', '朱':'zhu',
}


def get_pinyin(name: str) -> str:
    return "".join(PINYIN_MAP.get(c, c.lower()) for c in name)


def run(cmd: str, timeout=120, input_data=None) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd, shell=True, capture_output=True, text=True,
        timeout=timeout, input=input_data
    )


def main():
    print("=" * 50)
    print("  新增学生 Docker 靶场容器")
    print("=" * 50)

    host = input("虚拟机 IP: ").strip()
    sid = input("学号: ").strip()
    name = input("姓名: ").strip()

    if not host or not sid or not name:
        print("[!] 所有字段不能为空"); sys.exit(1)

    cid = sid[-3:]
    port = 20000 + int(cid)
    pinyin = get_pinyin(name)
    say_content = f"{sid}-{name}的留言"

    print(f"\n  学号后三位: {cid}")
    print(f"  端口:       {port}")
    print(f"  姓名全拼:   {pinyin}")
    print(f"  留言内容:   {say_content}")
    print(f"  访问地址:   http://{host}:{port}/say/")

    if input("\n确认创建? (y/N): ").strip().lower() != 'y':
        print("[*] 已取消"); sys.exit(0)

    # === Step 1: SSH 连通性检查 ===
    print("\n[*] 连接虚拟机...")
    r = run(f'ssh -o StrictHostKeyChecking=no muyouling@{host} echo OK', 10)
    if r.stdout.strip() != "OK":
        print(f"[!] SSH 连接失败: {r.stderr}"); sys.exit(1)
    print("   OK")

    # === Step 2: 远程执行构建 ===
    print("[*] 创建并构建镜像（约 30s-2min）...")
    remote_script = (
        f"set -e\n"
        f"cd {REMOTE_DIR}\n"
        f"rm -rf student_{cid}\n"
        f"cp -r student_225 student_{cid}\n"
        f"sed -i 's/wangyixuan/{pinyin}/g' student_{cid}/init.sql\n"
        f"sed -i 's/24001450225/{sid}/g' student_{cid}/init.sql\n"
        f"sed -i 's/王怡璇/{name}/g' student_{cid}/init.sql\n"
        f"sed -i 's/24001450225王怡璇/{sid}{name}/g' student_{cid}/say/loginxlcteam/arlogined.php\n"
        f"grep '恭喜' student_{cid}/say/loginxlcteam/arlogined.php\n"
        f"grep '{pinyin}' student_{cid}/init.sql | tail -1\n"
        f"docker build --network host -t say-{cid} student_{cid}/\n"
    )
    r = run(f'ssh muyouling@{host} bash -s', 600, remote_script)
    print(r.stdout[-300:] if len(r.stdout) > 300 else r.stdout)
    if r.returncode != 0:
        print(f"[!] 构建失败"); sys.exit(1)

    # === Step 3: 更新 docker-compose.yml ===
    print("[*] 更新 docker-compose.yml...")
    # Read current compose from remote
    r = run(f'ssh muyouling@{host} cat {REMOTE_DIR}/docker-compose.yml', 10)
    compose_content = r.stdout
    # Insert new service block before the first "web_XXX:" line
    new_block = (
        f"  web_{cid}:\n"
        f"    image: say-{cid}\n"
        f"    container_name: say_{cid}\n"
        f"    ports:\n"
        f"      - \"{port}:80\"\n"
        f"    restart: unless-stopped\n"
        f"    hostname: say{cid}\n"
    )
    lines = compose_content.split('\n')
    insert_pos = -1
    for i, line in enumerate(lines):
        if re.match(r'^\s+web_\d+:', line):
            insert_pos = i
            break
    if insert_pos < 0:
        # Fallback: insert after "services:"
        for i, line in enumerate(lines):
            if line.strip() == 'services:':
                insert_pos = i + 1
                new_block = "\n" + new_block
                break
    if insert_pos >= 0:
        lines.insert(insert_pos, new_block)
    else:
        print("[!] 无法解析 docker-compose.yml 格式"); sys.exit(1)

    new_compose = '\n'.join(lines)
    # Write to temp file and scp to remote
    tmp = tempfile.NamedTemporaryFile(mode='w', suffix='.yml', delete=False, encoding='utf-8')
    tmp.write(new_compose)
    tmp.close()
    r = run(f'scp {tmp.name} muyouling@{host}:{REMOTE_DIR}/docker-compose.yml', 30)
    os.unlink(tmp.name)
    if r.returncode != 0:
        print(f"[!] 上传 docker-compose.yml 失败"); sys.exit(1)

    # === Step 4: 重启容器 ===
    print("[*] 重启所有容器...")
    r = run(f'ssh muyouling@{host} "cd {REMOTE_DIR} && docker compose down && docker compose up -d"', 120)
    if r.returncode != 0:
        # Down may fail if no containers running, try up -d
        r = run(f'ssh muyouling@{host} "cd {REMOTE_DIR} && docker compose up -d"', 120)

    # === Step 5: 验证 ===
    print("[*] 等待容器就绪...")
    run(f'ssh muyouling@{host} "sleep 8"', 15)
    r = run(f'ssh muyouling@{host} "curl -s --connect-timeout 5 -o /dev/null -w \'%{{http_code}}\' \'http://127.0.0.1:{port}/say/\'"', 15)
    if r.stdout.strip() == "200":
        print(f"[OK] 端口 {port} HTTP 200")
    else:
        print(f"[!] 端口 {port} 返回 {r.stdout.strip()}，稍后手动检查")

    # === Step 6: 同步回本地工作区 ===
    print("[*] 同步到本地工作区...")
    run(f'scp -r muyouling@{host}:{REMOTE_DIR}/student_{cid} "{BASE_DIR}/"', 30)
    run(f'scp muyouling@{host}:{REMOTE_DIR}/docker-compose.yml "{COMPOSE_FILE}"', 30)
    print("   完成")

    # === Step 7: 更新 students.json ===
    students = []
    if os.path.exists(STUDENTS_FILE):
        with open(STUDENTS_FILE, "r", encoding="utf-8") as f:
            students = json.load(f)
    students.append({"id": sid, "name": name, "pinyin": pinyin, "say": say_content})
    with open(STUDENTS_FILE, "w", encoding="utf-8") as f:
        json.dump(students, f, ensure_ascii=False, indent=2)

    print("\n" + "=" * 50)
    print(f"  [{name}] 创建成功!")
    print("=" * 50)
    print(f"  访问: http://{host}:{port}/say/")
    print(f"  后台: http://{host}:{port}/say/loginxlcteam/")
    print(f"  账号: admin / admin")
    print("=" * 50)


if __name__ == "__main__":
    main()
