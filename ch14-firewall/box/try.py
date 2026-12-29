"""usage: try.py <주소> <포트>   접속되면 상대가 본 내 주소를, 안 되면 이유를 출력한다."""
import socket, sys
try:
    s = socket.create_connection((sys.argv[1], int(sys.argv[2])), 1.5)
    print('연결됨:', s.recv(100).decode().strip())
except TimeoutError:
    print('응답 없음 (drop)')
except ConnectionRefusedError:
    print('거부됨 (reject)')
