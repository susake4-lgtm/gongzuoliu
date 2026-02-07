"""
简单的文件下载服务
启动后可以通过浏览器访问 http://localhost:8888/video_workflow_文件名.md 下载
"""

from http.server import HTTPServer, SimpleHTTPRequestHandler
import os
import socket

class FileDownloadHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        # 添加CORS头，允许跨域下载
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()
    
    def log_message(self, format, *args):
        # 禁用默认日志
        pass

def start_server(port=8888, directory="/tmp"):
    """启动HTTP服务器"""
    os.chdir(directory)
    server = HTTPServer(('0.0.0.0', port), FileDownloadHandler)
    print(f"文件下载服务已启动!")
    print(f"访问地址: http://localhost:{port}")
    print(f"文件目录: {directory}")
    print(f"\n可用文件:")
    
    # 列出所有Markdown文件
    for file in os.listdir(directory):
        if file.endswith('.md'):
            print(f"  - http://localhost:{port}/{file}")
    
    print("\n按 Ctrl+C 停止服务")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n服务已停止")
        server.shutdown()

if __name__ == "__main__":
    start_server()
