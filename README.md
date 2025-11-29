# tg_learning_bot

一个使用 **aiogram v3 + FastAPI + SQLAlchemy async + Alembic** 的 Telegram 学习/订阅机器人后端示例，实现基础的用户、订阅、内容浏览与阅读进度。

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 配置环境变量

复制 `.env.example` 为 `.env` 并填写自己的配置：

```
cp .env.example .env
# 填写 TELEGRAM_BOT_TOKEN 与 DATABASE_URL 等
```

### 初始化数据库

确保 PostgreSQL 已创建数据库（与 `DATABASE_URL` 对应），然后运行迁移：

```bash
alembic upgrade head
```

### 本地长轮询启动

用于本地调试，无需配置 webhook：

```bash
python -m tg_learning_bot
```
或
```bash
python tg_learning_bot/run_polling.py
```

### 部署 webhook（FastAPI）

1. 在环境中设置 `USE_WEBHOOK=true` 并配置 `WEBHOOK_URL`
2. 启动 FastAPI 应用，例如：

```bash
uvicorn tg_learning_bot.app.api.main:app --host 0.0.0.0 --port 8000
```

3. 配置 Telegram webhook 指向 `/webhook`（路径可在 `api/main.py` 中调整）。

### 目录结构

```
tg_learning_bot/
  app/
    config.py
    logging_config.py
    db/
      base.py
      session.py
      models.py
      migrations/
    core/
      schemas.py
      repositories/
      services/
    telegram_bot/
      bot.py
      router.py
      handlers/
      keyboards/
      middlewares/
    api/
      main.py
  requirements.txt
  alembic.ini
  .env.example
```

## 功能概览

- `/start` 记录用户并展示主菜单
- `/status` 查看订阅状态
- `/redeem <CODE>` 使用兑换码开通订阅
- `/content` 浏览系列/内容（分页，使用 inline keyboard 编辑消息）
- `/continue` 继续阅读上次内容

### 备注

该项目以单 project 为主，但数据模型与中间件已预留 `project_id` 扩展位，未来可支持多项目/多租户。
