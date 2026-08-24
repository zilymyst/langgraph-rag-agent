FROM python:3.11-slim

WORKDIR /app

# 安装 uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /usr/local/bin/

# 复制依赖文件并安装
COPY requirements.txt .
RUN uv pip install --system --no-cache-dir -r requirements.txt

# 复制项目代码
COPY . .

# 创建 workspace 目录
RUN mkdir -p workspace

# 入口
CMD ["python", "agent_main.py"]