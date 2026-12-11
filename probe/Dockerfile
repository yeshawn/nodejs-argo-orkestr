# Back4App Containers 免费层探针
#
# 目的：只测三件事，不做别的
#   1. 免费容器是否真的「60 分钟重启一次」
#   2. 256 MB RAM 能不能撑住一个常驻进程
#   3. 免费层的 *.b4a.run 域名是否稳定可访问
#
# 为什么用 python 而不是 nginx：
#   nginx 太轻，测不出内存压力；python 能顺便报出当前内存占用，
#   而且能主动写日志，方便反推它有没有被重启过。

FROM python:3.12-alpine

WORKDIR /app

# 记录进程自身启动时间，用于判断容器是否被重启
COPY server.py /app/server.py

ENV PORT=8080
EXPOSE 8080

# 用 unbuffered 模式，日志能立刻出来
CMD ["python3", "-u", "/app/server.py"]
