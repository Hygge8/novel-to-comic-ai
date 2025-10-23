FROM python:3.11-slim

WORKDIR /app

# 安装系统依赖和中文字体
RUN apt-get update && apt-get install -y \
    libpq-dev \
    fonts-noto-cjk \
    fonts-liberation \
    && rm -rf /var/lib/apt/lists/*

# 复制requirements文件
COPY requirements.txt .

# 安装Python依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY . .

# 创建必要的目录
RUN mkdir -p data uploads outputs temp

# 暴露端口
EXPOSE 8000

# 启动应用
CMD ["python", "app.py"]

