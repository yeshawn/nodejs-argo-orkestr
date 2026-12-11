"""
Back4App Containers 免费层探针服务

只做三件事：
  1. 返回自身启动时间 —— 用来判断容器是否被平台重启过
  2. 返回当前内存占用 —— 用来判断 256 MB 是否够
  3. 返回请求计数器 —— 用来判断进程是否被重置

不需要任何依赖，只用标准库，镜像最小。
"""

import os
import sys
import time
import json
import socket
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# 进程启动时刻，硬编码在内存里
BOOT_TS = time.time()
BOOT_ISO = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(BOOT_TS))
BOOT_MONO = time.monotonic()

# 请求计数，进程重启会归零
HITS = 0

HOSTNAME = socket.gethostname()
PORT = int(os.environ.get("PORT", "8080"))


def mem_info():
    """读 /proc/meminfo 拿内存数据（Linux 容器内可用）"""
    out = {}
    try:
        with open("/proc/meminfo") as f:
            for line in f:
                k, _, rest = line.partition(":")
                parts = rest.strip().split()
                if len(parts) >= 1 and parts[0].isdigit():
                    out[k] = int(parts[0]) // 1024  # KB -> MB
    except Exception as e:
        out["error"] = str(e)
    return out


def proc_rss():
    """当前进程实际占用内存（MB）"""
    try:
        with open("/proc/self/status") as f:
            for line in f:
                if line.startswith("VmRSS:"):
                    return int(line.split()[1]) // 1024
    except Exception:
        pass
    return -1


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        global HITS
        HITS += 1

        mem = mem_info()
        payload = {
            # 核心：判断是否被重启
            "boot_iso": BOOT_ISO,
            "uptime_sec": round(time.monotonic() - BOOT_MONO, 1),
            "hits": HITS,
            "hostname": HOSTNAME,

            # 内存情况
            "proc_rss_mb": proc_rss(),
            "mem_total_mb": mem.get("MemTotal"),
            "mem_available_mb": mem.get("MemAvailable"),
            "swap_total_mb": mem.get("SwapTotal"),

            # 环境
            "python": sys.version.split()[0],
            "port": PORT,
            "path": self.path,
        }

        body = json.dumps(payload, ensure_ascii=False, indent=2).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        # 打到自己 stdout，B4A 的日志面板能看到
        sys.stderr.write("[%s] %s\n" % (self.log_date_time_string(), fmt % args))


if __name__ == "__main__":
    print(f"=== b4a-probe booted at {BOOT_ISO} ===", flush=True)
    print(f"=== hostname={HOSTNAME} port={PORT} ===", flush=True)
    print(f"=== mem={mem_info()} ===", flush=True)
    srv = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    srv.serve_forever()
