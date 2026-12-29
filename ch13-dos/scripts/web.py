"""연결 대기열이 16칸뿐인 웹 서버. 적은 수의 SYN으로도 대기열이 차는 모습을 보려고 일부러 작게 만들었다"""
import http.server
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(b'haneul market\n')
    def log_message(self, *a): pass
class S(http.server.ThreadingHTTPServer): request_queue_size = 16
S(('', 80), H).serve_forever()
