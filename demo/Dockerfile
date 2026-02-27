# 使用官方轻量级 Python 镜像
FROM python:3.10-slim

# 安装评测所需的第三方库
RUN pip install --no-cache-dir requests

# 设置工作目录
WORKDIR /eval

# 保持容器运行，或者在后续通过命令调用
CMD ["python3"]