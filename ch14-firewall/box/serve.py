"""접속한 쪽의 주소를 한 줄로 알려 주는 작은 서버. 인자로 받은 포트를 모두 연다."""
import socketserver, sys, threading


class H(socketserver.BaseRequestHandler):
    def handle(self):
        self.request.sendall(f'hello {self.client_address[0]}\n'.encode())


class S(socketserver.ThreadingTCPServer):
    allow_reuse_address = True


for p in sys.argv[1:]:
    threading.Thread(target=S(('', int(p)), H).serve_forever).start()
