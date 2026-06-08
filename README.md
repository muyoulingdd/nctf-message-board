# 留言板靶场渗透测试实训平台

南邮 CTF 留言板系统（NCTF）— 专为 Web 安全实训设计的教学靶场。

## 项目概述

本靶场是一个基于 PHP 5.6 + Apache + MariaDB 的留言板系统，**刻意保留了**多种常见 Web 漏洞，适用于网络安全课程实训、CTF 竞赛训练和渗透测试教学。

### 内置漏洞

| 漏洞类型 | 位置 | 说明 |
|---------|------|------|
| SQL 注入 | `so.php` (POST soid) | antiinject 双写绕过，数字型注入 |
| SQL 注入 | `function.php` (Cookie ant[uname]) | 无过滤注入 |
| 文件包含 | `about.php` (GET file) | file_get_contents 任意文件读取 |
| 敏感信息泄露 | `sm.txt` | CMS 文件结构和表结构泄露 |
| 备份文件泄露 | `*.bak` | PHP 源码备份可下载 |
| 一句话木马 | `xlcteam.php` (pass=wtf) | preg_replace /e 代码执行 |
| 弱密码算法 | `passencode.php` | ASCII 码空格分隔编码 |
| XSS（有限） | 留言内容 | antiXSS 过滤可绕过 |

### 完整攻击链

```
sm.txt 泄露
  → about.php 伪协议读源码
    → so.php SQL注入（双写绕过）
      → 登录后台（admin/admin）
        → xlcteam.php 一句话木马
          → 读取 flag
```

---

## 快速开始

### 方式一：Docker 一键部署

```bash
cd docker-students
python deploy.py
```

按提示输入虚拟机 IP、SSH 凭据、学号和姓名，自动完成：
- SSH 连接 → Docker 安装检查
- 源码传输 → 配置文件生成
- 镜像构建 → 容器启动
- 访问验证

### 方式二：手动部署

```bash
# 克隆到 Web 服务器目录
cp -r say/ /var/www/html/say/

# 导入数据库
mysql -u root -p < say/nctf.sql

# 配置数据库连接
# 编辑 say/config.inc.php 和 say/config.php 中的 DB 参数
```

---

## 学生容器管理

### 批量部署（多学生）

```bash
cd docker-students
# 编辑 students.json 添加学生信息，然后运行：
python generate.py
# 启动所有容器：
docker compose build --network host
docker compose up -d
```

### 访问映射

每个学生通过独立端口访问，端口 = 2 + 学号后三位：

| 学生 | 端口 | 访问地址 |
|------|------|---------|
| 杨智文 | 20105 | `http://<host>:20105/say/` |
| 马童妍 | 20123 | `http://<host>:20123/say/` |
| 王怡璇 | 20225 | `http://<host>:20225/say/` |

默认后台账号：`admin` / `admin`

---

## 渗透测试工具

```bash
# Python 自动注入（推荐）
python sqli_auto.py

# Bash 版本
./sqli_attack.sh

# sqlmap + tamper
sqlmap -u "http://<target>/say/so.php" \
  --method=POST --data="soid=1" \
  --headers="User-Agent: Xlcteam Browser" \
  --tamper=./doublewrite.py \
  --batch --technique=U -D nctf -T admin --dump
```

---

## 技术栈

- **服务端**: Ubuntu 22.04 + Apache 2.4 + PHP 5.6
- **数据库**: MariaDB 10.x（兼容 MySQL）
- **容器化**: Docker + docker-compose
- **构建系统**: Python 3 自动化脚本

---

## 许可证

MIT License — 详见 [LICENSE](LICENSE)

## 免责声明

本项目仅用于**授权测试和教育训练**。请勿用于非法用途。
