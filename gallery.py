"""网页浏览模块 - 手机浏览器查看截图"""

import os
import socket
from http.server import HTTPServer, SimpleHTTPRequestHandler
import threading

from config import SNAPSHOT_DIR


def get_local_ip():
    """获取本机局域网 IP"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


class GalleryHandler(SimpleHTTPRequestHandler):
    """自定义 HTTP 处理器，自动列出截图"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=SNAPSHOT_DIR, **kwargs)

    def do_GET(self):
        # 访问根路径时，显示截图列表页面
        if self.path == "/" or self.path == "/index.html":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()

            snapshots = sorted(
                [f for f in os.listdir(SNAPSHOT_DIR) if f.endswith(".jpg")],
                reverse=True
            )

            html = """<!DOCTYPE html>
<html><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>监控截图</title>
<style>
body{font-family:sans-serif;max-width:900px;margin:0 auto;padding:16px;background:#f5f5f5}
h1{text-align:center;color:#333}
.img-card{background:#fff;border-radius:8px;margin:12px 0;padding:12px;box-shadow:0 2px 4px rgba(0,0,0,0.1)}
.img-card img{width:100%;border-radius:4px}
.img-card p{text-align:center;color:#666;margin:8px 0 0}
.empty{text-align:center;color:#999;margin-top:40px}
a.refresh{display:block;text-align:center;margin:16px 0;color:#1890ff}
</style>
</head><body>
<h1>实验室监控截图</h1>
<a class="refresh" href="/">刷新页面</a>"""

            if not snapshots:
                html += '<p class="empty">暂无截图</p>'
            else:
                for f in snapshots:
                    time_str = f.replace(".jpg", "").replace("_", " ")
                    html += f"""
<div class="img-card">
  <img src="/{f}" loading="lazy">
  <p>{time_str}</p>
</div>"""

            html += "</body></html>"
            self.wfile.write(html.encode("utf-8"))
        else:
            super().do_GET()


def start_gallery_server(port=8888):
    """启动截图浏览服务器（后台线程）"""
    os.makedirs(SNAPSHOT_DIR, exist_ok=True)
    server = HTTPServer(("0.0.0.0", port), GalleryHandler)
    ip = get_local_ip()

    print(f"\n{'='*50}")
    print(f"📸 截图浏览服务已启动")
    print(f"📱 手机浏览器打开: http://{ip}:{port}")
    print(f"💻 电脑浏览器打开: http://localhost:{port}")
    print(f"{'='*50}\n")

    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server
