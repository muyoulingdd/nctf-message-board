#!/usr/bin/env python3
import json, os, shutil

BASE_DIR = "/home/muyouling/docker-lab"
SAY_SRC = os.path.join(BASE_DIR, "say")

students = json.load(open(os.path.join(BASE_DIR, "students.json")))

for stu in students:
    cid = stu["id"][-3:]
    sid = stu["id"]
    sname = stu["name"]
    pinyin = stu["pinyin"]
    say_content = stu["say"]
    dst = os.path.join(BASE_DIR, f"student_{cid}")
    say_dst = os.path.join(dst, "say")

    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(SAY_SRC, say_dst)

    # 1. arlogined.php
    ar_path = os.path.join(say_dst, "loginxlcteam", "arlogined.php")
    data = open(ar_path, "r", encoding="utf-8").read()
    data = data.replace("恭喜你已拿下后台", f"恭喜({sid}{sname}),已拿下后台")
    open(ar_path, "w", encoding="utf-8").write(data)
    print(f"  [OK] arlogined.php: {sname}")

    # 2. init.sql - read original nctf.sql as base
    nctf_sql_path = os.path.join(say_dst, "nctf.sql")
    lines = open(nctf_sql_path, "r", encoding="utf-8").readlines()
    # Find the last liuyanban INSERT line and append student row
    new_lines = []
    for line in lines:
        new_lines.append(line)
        if line.strip().startswith("INSERT INTO `liuyanban`"):
            # Add student row at the end
            new_lines.append(f"INSERT INTO `liuyanban` VALUES (6,1,'{pinyin}','{say_content}');\n")

    # Write init.sql to student dir
    sql_path = os.path.join(dst, "init.sql")
    with open(sql_path, "w", encoding="utf-8") as f:
        f.writelines(new_lines)
    print(f"  [OK] init.sql: {pinyin} -> {say_content}")

    # 3. entrypoint.sh
    ep = f"""#!/bin/bash
# Auto-start for {sname} ({sid})
echo "=== Starting container for {sname}({sid}) ==="

mysqld --user=mysql --datadir=/var/lib/mysql &
sleep 4

mysql -u root -e "USE nctf" 2>/dev/null || {{
    echo "Initializing database..."
    mysql -u root -e "CREATE DATABASE IF NOT EXISTS nctf CHARACTER SET utf8 COLLATE utf8_unicode_ci;"
    mysql -u root nctf < /init.sql
    mysql -u root -e "ALTER USER 'root'@'localhost' IDENTIFIED WITH mysql_native_password BY 'root123'; FLUSH PRIVILEGES;"
}}

echo "=== {sname} container ready ==="
exec apache2-foreground
"""
    ep_path = os.path.join(dst, "entrypoint.sh")
    with open(ep_path, "w", encoding="utf-8") as f:
        f.write(ep)
    os.chmod(ep_path, 0o755)

    # 4. supervisord.conf
    sup = """[supervisord]
nodaemon=true
logfile=/tmp/supervisord.log

[program:apache2]
command=apache2-foreground
autorestart=true
stdout_logfile=/tmp/apache2.log
stderr_logfile=/tmp/apache2.err
"""
    sup_path = os.path.join(dst, "supervisord.conf")
    with open(sup_path, "w", encoding="utf-8") as f:
        f.write(sup)

    # 5. Dockerfile
    df = """FROM ubuntu:22.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && \
    apt-get install -y software-properties-common gnupg ca-certificates && \
    add-apt-repository -y ppa:ondrej/php && \
    apt-get update && \
    apt-get install -y \
        apache2 \
        libapache2-mod-php5.6 \
        php5.6 \
        php5.6-mysql \
        mysql-server \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*
COPY ./say/ /var/www/html/say/
COPY init.sql /init.sql
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
EXPOSE 80
ENTRYPOINT ["/bin/bash", "/entrypoint.sh"]
"""
    df_path = os.path.join(dst, "Dockerfile")
    with open(df_path, "w", encoding="utf-8") as f:
        f.write(df)

    print(f"  [DONE] student_{cid} ({sname})")
    print()

# docker-compose.yml
compose = "services:\n"
for stu in students:
    cid = stu["id"][-3:]
    port = 20000 + int(cid)
    compose += f"""  web_{cid}:
    build: ./student_{cid}
    container_name: say_{cid}
    ports:
      - "{port}:80"
    restart: unless-stopped
    hostname: say{cid}

"""

yml_path = os.path.join(BASE_DIR, "docker-compose.yml")
with open(yml_path, "w", encoding="utf-8") as f:
    f.write(compose)

print(f"[OK] docker-compose.yml 生成 ({len(students)} 个服务)")
print()
print("=" * 50)
print("运行: cd ~/docker-lab && docker compose build && docker compose up -d")
print("=" * 50)
