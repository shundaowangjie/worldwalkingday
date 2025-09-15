# World Walking Day — Jinan Subsite (独立可部署包)

这是一个最小可运行的 Flask 应用，作为 www.worldwalkingday.org 的中国济南分站示例。
功能：
- 前台：活动列表、报名表单、联系信息
- 后台：简单的管理页面（查看报名），使用基础认证（环境变量 ADMIN_USER / ADMIN_PASS）
- 数据库：SQLite，文件`data/site.db`

部署（简单）：
1. 安装 Python 3.10+，创建虚拟环境：
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
2. 初始化数据库（第一次运行）：
   ```bash
   flask --app app init-db
   ```
3. 本地开发运行：
   ```bash
   export FLASK_APP=app
   export FLASK_ENV=development
   export ADMIN_USER=admin
   export ADMIN_PASS=changeme
   flask run --host=0.0.0.0 --port=5000
   ```
4. 生产部署示例（Gunicorn + systemd）：
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:8000 app:app
   ```

文件说明：
- app.py：主 Flask 程序
- requirements.txt：依赖
- templates/：Jinja2 模板
- static/：静态资源（CSS）
- data/site.db：SQLite 数据库（运行后生成）
- run.sh：一键运行脚本（开发用）

说明：
- 该示例为轻量可扩展骨架，便于在云主机或 PaaS（如 Render、Heroku、云主机）中部署。
