#!/usr/bin/env python3
"""
一键部署：从零在虚拟机创建 Docker 靶场容器
定制化方案，适用于 留言板靶场 项目
"""

import json
import os
import re
import subprocess
import sys
import tempfile

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAY_SRC = os.path.normpath(os.path.join(BASE_DIR, "..", "say"))

PINYIN_MAP = {
    '杨':'yang','智':'zhi','文':'wen','马':'ma','童':'tong','妍':'yan',
    '吴':'wu','佳':'jia','一':'yi','李':'li','鑫':'xin','洋':'yang',
    '周':'zhou','志':'zhi','恒':'heng','王':'wang','怡':'yi','璇':'xuan',
    '张':'zhang','诗':'shi','曼':'man','侯':'hou','禹':'yu','驰':'chi',
}

def get_pinyin(name):
    return "".join(PINYIN_MAP.get(c, c) for c in name)

def ssh(host, user, pwd, cmd):
    return subprocess.run(
        f'sshpass -p {pwd} ssh -o StrictHostKeyChecking=no {user}@{host} {cmd}',
        shell=True, capture_output=True, text=True, timeout=300
    )

def scp(host, user, pwd, src, dst):
    subprocess.run(
        f'sshpass -p {pwd} scp -o StrictHostKeyChecking=no -r {src} {user}@{host}:{dst}',
        shell=True, check=True, timeout=120
    )

def main():
    print("=" * 60)
    print("  留言板靶场 - Docker 一键部署")
    print("=" * 60)

    host = input("虚拟机 IP: ").strip()
    user = input("SSH 用户: ").strip()
    pwd  = input("SSH 密码: ").strip()
    sid  = input("学号: ").strip()
    name = input("姓名: ").strip()

    if not all([host, user, pwd, sid, name]):
        print("[!] 所有字段必填"); sys.exit(1)

    cid = sid[-3:]
    port = 20000 + int(cid)
    pinyin = get_pinyin(name)
    say_content = f"{sid}-{name}的留言"
    tag = f"say-{cid}"
    container_name = f"say_{cid}"
    remote_ws = f"/home/{user}/say-{cid}"

    print(f"\n  学号后三位: {cid}")
    print(f"  端口:       {port}")
    print(f"  姓名全拼:   {pinyin}")
    print(f"  容器:       {container_name}")
    print(f"  访问:       http://{host}:{port}/say/")

    if input("\n确认部署? (y/N): ").strip().lower() != 'y':
        print("[*] 已取消"); sys.exit(0)

    # ============================================
    # Step 1: SSH 连通性
    # ============================================
    print(f"\n[1/7] 连接 {host}...")
    r = ssh(host, user, pwd, "echo OK")
    if r.stdout.strip() != "OK":
        print(f"[!] 连接失败: {r.stderr}"); sys.exit(1)
    print("   OK")

    # ============================================
    # Step 2: Docker 检查
    # ============================================
    print("[2/7] 检查 Docker...")
    r = ssh(host, user, pwd, "docker --version 2>/dev/null || echo MISSING")
    if "MISSING" in r.stdout:
        print("   安装 Docker...")
        r = ssh(host, user, pwd, "curl -fsSL https://get.docker.com | sh && sudo usermod -aG docker $USER")
        print(r.stdout[-200:])
    else:
        print(f"   {r.stdout.strip()}")

    # ============================================
    # Step 3: 传输 say/ 目录
    # ============================================
    print("[3/7] 传输靶场源码...")
    r = ssh(host, user, pwd, f"mkdir -p {remote_ws}")
    # 本地 tar → 远程解压
    tar_cmd = f'tar czf - -C "{os.path.dirname(SAY_SRC)}" "{os.path.basename(SAY_SRC)}"'
    untar_cmd = f'tar xzf - -C {remote_ws}'
    r = subprocess.run(
        f'{tar_cmd} | sshpass -p {pwd} ssh {user}@{host} "{untar_cmd}"',
        shell=True, capture_output=True, text=True, timeout=120
    )
    if r.returncode != 0:
        print(f"[!] 传输失败: {r.stderr}"); sys.exit(1)
    # 现在 say/ 在 remote_ws/say/
    print("   OK")

    # ============================================
    # Step 4: 生成配置文件
    # ============================================
    print("[4/7] 生成容器配置...")

    # 4a. init.sql
    init_sql = f"""-- nctf database init for {name} ({sid})
DROP TABLE IF EXISTS `admin`;
CREATE TABLE `admin` (
  `Id` int(11) NOT NULL AUTO_INCREMENT,
  `username` varchar(255) CHARACTER SET utf8 COLLATE utf8_unicode_ci DEFAULT NULL,
  `userpass` varchar(255) CHARACTER SET utf8 COLLATE utf8_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`Id`)
) ENGINE=MyISAM AUTO_INCREMENT=2 DEFAULT CHARSET=utf8 COLLATE=utf8_unicode_ci;
INSERT INTO `admin` VALUES (1,'admin','97 100 109 105 110');
DROP TABLE IF EXISTS `filename`;
CREATE TABLE `filename` (
  `Id` int(11) NOT NULL AUTO_INCREMENT,
  `path` varchar(255) CHARACTER SET utf8 COLLATE utf8_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`Id`)
) ENGINE=MyISAM AUTO_INCREMENT=3 DEFAULT CHARSET=utf8 COLLATE=utf8_unicode_ci;
INSERT INTO `filename` VALUES (2,'arlogined.php');
DROP TABLE IF EXISTS `liuyanban`;
CREATE TABLE `liuyanban` (
  `Id` int(11) NOT NULL AUTO_INCREMENT,
  `display` int(11) DEFAULT '1',
  `nice` varchar(255) CHARACTER SET utf8 COLLATE utf8_unicode_ci DEFAULT NULL,
  `say` varchar(255) CHARACTER SET utf8 COLLATE utf8_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`Id`)
) ENGINE=MyISAM AUTO_INCREMENT=2 DEFAULT CHARSET=utf8 COLLATE=utf8_unicode_ci;
INSERT INTO `liuyanban` VALUES (1,1,'danglina','你们好');
INSERT INTO `liuyanban` VALUES (2,1,'liujiannan','网络21级的同学们');
INSERT INTO `liuyanban` VALUES (3,1,'danglina','感谢大家上网络安全实训');
INSERT INTO `liuyanban` VALUES (4,1,'liujiannan','祝愿大家前程似锦，事事如意');
INSERT INTO `liuyanban` VALUES (5,1,'danglina','希望大家未来不悲伤、不犹豫、不彷徨');
INSERT INTO `liuyanban` VALUES (6,1,'{pinyin}','{say_content}');
"""

    # 4b. entrypoint.sh
    entrypoint_sh = """#!/bin/bash
echo "=== Starting container ==="
if [ ! -d "/var/lib/mysql/mysql" ]; then
    mysql_install_db --user=mysql --datadir=/var/lib/mysql >/dev/null 2>&1
fi
mysqld_safe --datadir=/var/lib/mysql --skip-grant-tables >/dev/null 2>&1 &
sleep 4
mysql -u root -e "USE nctf" 2>/dev/null || {
    echo "Initializing database..."
    mysql -u root -e "CREATE DATABASE IF NOT EXISTS nctf CHARACTER SET utf8 COLLATE utf8_unicode_ci;"
    mysql -u root nctf < /init.sql
    echo "Database initialized."
}
echo "=== Container ready ==="
exec apachectl -D FOREGROUND
"""

    # 4c. 修改 arlogined.php
    old_text = "恭喜你已拿下后台"
    new_text = f"恭喜（{sid}{name}）,已拿下后台"

    # 写临时文件并 scp
    tmp_dir = tempfile.mkdtemp()

    # init.sql
    with open(os.path.join(tmp_dir, "init.sql"), "w", encoding="utf-8") as f:
        f.write(init_sql)

    # entrypoint.sh
    ep_path = os.path.join(tmp_dir, "entrypoint.sh")
    with open(ep_path, "w", encoding="utf-8") as f:
        f.write(entrypoint_sh)
    os.chmod(ep_path, 0o755)

    # Dockerfile
    dockerfile = f"""FROM ubuntu:22.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && \\
    apt-get install -y software-properties-common gnupg ca-certificates && \\
    add-apt-repository -y ppa:ondrej/php && \\
    apt-get update && \\
    apt-get install -y \\
        apache2 \\
        libapache2-mod-php5.6 \\
        php5.6 \\
        php5.6-mysql \\
        mariadb-server \\
    && apt-get clean \\
    && rm -rf /var/lib/apt/lists/*
COPY ./say/ /var/www/html/say/
COPY init.sql /init.sql
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
EXPOSE 80
ENTRYPOINT ["/bin/bash", "/entrypoint.sh"]
"""
    with open(os.path.join(tmp_dir, "Dockerfile"), "w", encoding="utf-8") as f:
        f.write(dockerfile)

    # 修改 arlogined.php — 直接 sed 远程
    sed_cmd = f"sed -i 's/{old_text}/{new_text}/g' {remote_ws}/say/loginxlcteam/arlogined.php"
    r = ssh(host, user, pwd, sed_cmd)
    # 验证
    r = ssh(host, user, pwd, f"grep '恭喜' {remote_ws}/say/loginxlcteam/arlogined.php")
    print(f"   arlogined.php: {r.stdout.strip()}")

    # scp init.sql, entrypoint.sh, Dockerfile
    scp(host, user, pwd, os.path.join(tmp_dir, "init.sql"), f"{remote_ws}/")
    scp(host, user, pwd, os.path.join(tmp_dir, "entrypoint.sh"), f"{remote_ws}/")
    scp(host, user, pwd, os.path.join(tmp_dir, "Dockerfile"), f"{remote_ws}/")

    # 清理临时目录
    import shutil
    shutil.rmtree(tmp_dir)
    print("   配置文件已上传")

    # ============================================
    # Step 5: Docker 构建
    # ============================================
    print("[5/7] 构建镜像...")
    r = ssh(host, user, pwd, f"cd {remote_ws} && docker build --network host -t {tag} . 2>&1 | tail -5")
    print(r.stdout if r.stdout else "   构建完成")

    # ============================================
    # Step 6: 启动容器
    # ============================================
    print("[6/7] 启动容器...")
    # 先清理同名容器
    ssh(host, user, pwd, f"docker rm -f {container_name} 2>/dev/null || true")
    # 启动
    r = ssh(host, user, pwd, f"docker run -d --name {container_name} --restart unless-stopped -p {port}:80 {tag}")
    if r.returncode != 0:
        print(f"[!] 启动失败: {r.stderr}"); sys.exit(1)
    print(f"   容器 {container_name} 已启动 (端口 {port})")

    # ============================================
    # Step 7: 验证
    # ============================================
    print("[7/7] 验证...")
    r = ssh(host, user, pwd, f"sleep 8 && curl -s --connect-timeout 5 -o /dev/null -w '%{{http_code}}' 'http://127.0.0.1:{port}/say/'")
    if r.stdout.strip() == "200":
        print("   [OK] HTTP 200")
    else:
        print(f"   [!] 返回 {r.stdout.strip()}，稍后手动检查")

    # ============================================
    # 完成
    # ============================================
    print()
    print("=" * 60)
    print(f"  [{name}] 部署完成!")
    print("=" * 60)
    print(f"  访问:     http://{host}:{port}/say/")
    print(f"  后台:     http://{host}:{port}/say/loginxlcteam/")
    print(f"  账号:     admin")
    print(f"  密码:     admin")
    print(f"  Flag1:    登录后台 arlogined.php")
    print(f"  Flag2:    about.php?file=sflag2.txt")
    print(f"  Shell:    xlcteam.php?www=preg_replace (pass=wtf)")
    print("=" * 60)

    # 保存记录
    record = {"ip": host, "sid": sid, "name": name, "pinyin": pinyin, "port": port, "container": container_name}
    record_path = os.path.join(BASE_DIR, "deployments.json")
    records = []
    if os.path.exists(record_path):
        with open(record_path, "r", encoding="utf-8") as f:
            records = json.load(f)
    records.append(record)
    with open(record_path, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)
    print(f"\n记录已保存至 deploy.json")


if __name__ == "__main__":
    main()
