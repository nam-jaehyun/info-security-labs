# info-security-labs

「정보보안개론」 강의와 『정보보안 개론』 교재의 "따라 해 보기" 실습 파일 저장소입니다. 슬라이드와 교재에는 명령, 바꾸는 부분, 확인할 출력만 싣고, 전체 파일과 실행 순서는 이 저장소에 둡니다. 폴더 번호는 강의 번호이며 교재의 장 번호와 같습니다.

가상의 온라인 식품 쇼핑몰 하늘마켓(market.example.com)을 예로, 암호와 인증, 시스템 보안, 네트워크 보안, 웹 보안을 실습 VM 한 대 안의 격리된 실습 네트워크에서 직접 확인합니다. 공격 실습은 **내가 만든 격리된 실습 환경 안에서만** 실행합니다(아래 "주의").

실습 VM의 홈 디렉터리에서 받아 `~/info-security-labs`에 둡니다.

```bash
cd ~
git clone https://github.com/nam-jaehyun/info-security-labs
```

## 강의별 폴더

| 폴더 | 강의 | 내용 | 환경 |
|---|---|---|---|
| [ch01-lab-setup](ch01-lab-setup/) | 1강 정보보안의 목표와 위험 | 실습 VM 확인, Docker와 Compose 설치, 외부와 끊긴 실습 네트워크 `lab`(172.16.10.0/24)에 web·client·attacker 컨테이너 띄우기, 격리 확인, HTTP 평문 로그인을 tcpdump로 캡처(기밀성), SHA-256 해시로 쿠폰 파일 변조 탐지(무결성) | sec-1 |
| [ch02-symmetric-crypto](ch02-symmetric-crypto/) | 2강 대칭 키 암호 | 시저 암호와 25개 키 전수 공격(`caesar.py`), `openssl enc`와 PBKDF2로 백업 파일을 AES-256-CBC 암호화·복호화, 솔트·키·IV가 매번 다른 것 확인(`-P`), 15·16바이트 평문의 PKCS#7 패딩, 그림을 ECB·CBC로 암호화해 서로 다른 블록 수 비교(`make_logo.py`, `blocks.py`), CBC 암호문 1바이트 변조와 AES-GCM의 InvalidTag(`gcm_demo.py`), AES·ARIA·3DES 속도 비교 | sec-1 |
| [ch03-pubkey-hash](ch03-pubkey-hash/) | 3강 공개 키 암호와 해시 | 작은 수로 보는 Diffie-Hellman·RSA(`dh_small.py`, `rsa_small.py`), X25519 키 교환과 같은 공유 비밀, 2048비트 RSA 키 쌍과 OAEP로 세션 키 보내기, `data too large for key size`, SHA-256·MD5·SHA-1·SHA3 해시, 짧은 해시의 충돌 횟수로 보는 생일 문제(`birthday.py`), HMAC으로 금액 변조 확인 | sec-1 |
| [ch04-pki](ch04-pki/) | 4강 전자서명과 PKI | P-256 서명과 검증, 사설 루트 CA·중간 CA, SAN이 든 서버 인증서 발급, 체인 검증(OK, 중간 CA 누락, 만료), HTTPS 서버와 curl·s_client, 인증서 폐지와 CRL, OCSP 응답 | sec-1 |
| [ch05-auth-access](ch05-auth-access/) | 5강 인증과 접근 통제 | /etc/shadow의 yescrypt 형식, mkpasswd로 보는 솔트, 솔트 없는 해시에 사전 공격(`crack.py`), 키 스트레칭 속도 비교(`stretch.py`), 그룹과 640 권한, setfacl과 mask, sudoers로 역할에 명령 하나 허용 | sec-1 |
| [ch06-kerberos](ch06-kerberos/) | 6강 키 분배와 인증 프로토콜 | Kerberos KDC·클라이언트·서비스 컨테이너, Principal 등록, kinit으로 TGT, kvno로 서비스 티켓, KDC 로그(`kdclog.py`)와 KRB5_TRACE로 사전 인증 관찰, keytab | sec-1 (Docker) |
| [ch07-permission](ch07-permission/) | 7강 계정과 권한 | 계정 점검, umask, SetUID의 effective UID 확인(`showid.c`), SetUID 목록 비교(`suidcheck.sh`), Sticky Bit와 SetGID 공유 폴더 | sec-1 |
| [ch08-log-audit](ch08-log-audit/) | 8강 로그와 감사 | 로그인 기록과 실패 추적, logger, 표본 SSH 로그 분석(`failcount.py`), auditd 규칙과 auid 확인, 해시로 로그 변조 확인 | sec-1 |
| [ch09-memory](ch09-memory/) | 9강 메모리 공격 | 메모리 영역과 ASLR, 카나리가 막는 버퍼 오버플로, AddressSanitizer로 찾기와 고치기, 보호 기법 점검(`protcheck.sh`), 포맷 스트링, 레이스 컨디션 | sec-1 |
| [ch10-malware](ch10-malware/) | 10강 악성코드 | 무해한 표본(EICAR 등)으로 해시 탐지와 한계, YARA 규칙과 오탐, 엔트로피, 파일 무결성 기준선(Baseline) 비교 | sec-1 |
| [ch11-hardening](ch11-hardening/) | 11강 서버 보안 설정 | 설정 점검 스크립트(`check.sh`), SSH 강화, 비밀번호 규칙(pwquality)과 금지 목록, 열린 포트와 보안 업데이트 확인 | sec-1 |
| [ch12-scan-spoof](ch12-scan-spoof/) | 12강 스캐닝·스푸핑·스니핑 | 내 웹 서버 스캔 비교(SYN, FIN, 버전), 포트 스캔 탐지, ARP 스푸핑 재현과 탐지, attacker를 거치는 패킷 캡처, 정적 ARP로 막기 | sec-1 (Docker) |
| [ch13-dos](ch13-dos/) | 13강 DoS와 DDoS | 대기열이 16인 서버에 SYN 100개 보내기(SYN Flooding), 처음 온 고객과 접속한 적 있는 고객의 차이, SYN 쿠키, 출발지 주소별 속도 제한 | sec-1 (Docker) |
| [ch14-firewall](ch14-firewall/) | 14강 방화벽 | 외부·DMZ·내부망 구성, nftables 기본 차단과 상태 추적, DMZ 정책, 카운터, NAT, 규칙 순서, drop과 reject 비교 | sec-1 (Docker) |
| [ch15-ids](ch15-ids/) | 15강 침입 탐지와 차단 | Snort 3 센서, 넓은 규칙의 오탐과 미탐, http_uri로 고치기, detection_filter로 비밀번호 대입 탐지, 경보 규칙(alert)과 차단 규칙(block) 비교 | sec-1 (Docker) |
| [ch16-vpn](ch16-vpn/) | 16강 VPN과 보안 프로토콜 | WireGuard 터널과 AllowedIPs, 터널 안팎의 패킷 비교, 피어 삭제, TLS 1.3과 1.2 핸드셰이크 비교 | sec-1 (Docker) |
| [ch18-web-attack](ch18-web-attack/) | 18강 웹 공격 | 취약한 쇼핑몰과 고친 쇼핑몰 비교: SQL Injection, 저장형 XSS, 경로 조작, CSRF 토큰 | sec-1 (Docker) |
| [ch19-session](ch19-session/) | 19강 세션과 웹 서버 보안 | 고치기 전후 사이트 비교: 세션 ID, 로그인할 때의 세션 ID 재발급, 쿠키 속성, 로그아웃, 유휴 시간, 보안 헤더, 노출된 파일, 로그인 횟수 제한 | sec-1 (Docker) |
| [ch20-dns-mail](ch20-dns-mail/) | 20강 DNS·메일·FTP 보안 | 영역 전송 제한, 재귀·버전 응답 끄기, SPF·DKIM·DMARC 확인, DNSSEC 서명 검증 | sec-1 (Docker) |
| [ch21-database](ch21-database/) | 21강 데이터베이스 보안 | 업무별 계정과 역할 나누기, 마스킹한 뷰, 감사 로그, 통계 뷰의 추론 공격과 최소 인원 제한, 열 암호화 전후의 데이터 파일 비교 | sec-1 (Docker) |
| [ch25-incident](ch25-incident/) | 25강 침해 대응과 업무 연속성 | 증거 해시와 쓰기 방지, 시간 표기 맞추기, 로그 세 개를 합친 타임라인(`timeline.py`), 해시로 변조된 증거 찾기 | sec-1 |

17강 「무선 보안」, 22강 「전자상거래 보안」, 23강 「보안 관리 체계와 ISMS-P」, 24강 「위험 관리」, 26강 「개인정보보호법과 정보통신망법」은 실습이 없는 이론 강의라 폴더가 없습니다.

## 실습 VM 요구사항

자기 컴퓨터의 Hypervisor(VirtualBox, VMware, Hyper-V, KVM 등)나 아무 Cloud에 아래 사양의 Ubuntu 24.04 x86-64 VM 한 대를 만듭니다.

| 항목 | 값 |
|---|---|
| OS | Ubuntu 24.04 LTS (Server) |
| CPU | 4 vCPU |
| 메모리 | 8GiB |
| 디스크 | 60GiB |
| NIC | 하나 (인터넷 연결: 패키지와 이미지를 받을 때 필요) |

## Host와 주소

사설 대역과 문서용 대역만 씁니다.

| 이름 | 주소 | 역할 |
|---|---|---|
| sec-1 | 10.0.1.10 | 실습 VM |
| br-lab | 172.16.10.1 | 실습 VM 쪽 bridge (실습 네트워크의 Gateway 주소) |
| web | 172.16.10.10 | 하늘마켓 웹 서버 컨테이너 |
| client | 172.16.10.30 | 회원·관리자 PC 컨테이너 |
| attacker | 172.16.10.66 | 공격자 컨테이너 (13강에서는 loader) |

## 확인한 버전

패키지 버전에 따라 출력이 달라질 수 있습니다.

| 강의 | 구성 요소 | 버전 |
|---|---|---|
| 1강 | Ubuntu | 24.04.3 LTS (Kernel 6.8.0-71-generic) |
| 1강 | Docker (`docker.io`) | 29.1.3 |
| 1강 | Docker Compose (`docker-compose-v2`) | 2.40.3 |
| 2강 | OpenSSL | 3.0.13 (3.0.13-0ubuntu3.5) |
| 2강 | python3-cryptography | 41.0.7 |
| 3강 | Python | 3.12 (Ubuntu 24.04 기본) |
| 4강 | curl | 8.5.0 |
| 4강 | ca-certificates (신뢰 저장소 루트 146개) | 20240203 |
| 5강 | acl, whois(mkpasswd) | 2.3.2, 5.5.22 |
| 6강 | MIT Kerberos (krb5-kdc) | 1.20.1 |
| 7강 | gcc | 13.3.0 |
| 8강 | auditd, rsyslog | Ubuntu 24.04 기본 |
| 9강 | gcc | 13.3.0 |
| 10강 | YARA | 4.5.0 |
| 11강 | libpam-pwquality, libpwquality-tools | Ubuntu 24.04 기본 |
| 12강 | Nmap | 7.94SVN |
| 13강 | hping3 | Ubuntu 24.04 기본 |
| 14강 | nftables | 1.0.9 |
| 15강 | Snort (ciscotalos/snort3) | 3.10.0.0 |
| 16강 | wireguard-tools, TShark | 1.0.20210914, 4.2.2 |
| 18강 | Python, SQLite | Ubuntu 24.04 기본 |
| 19강 | nginx | 1.24.0 |
| 20강 | BIND | 9.18.39 |
| 21강 | MariaDB | 11.4.14 |

## 주의

- **허가받은 곳에서만:** 이 저장소의 공격 실습은 **내가 만든 격리된 실습 환경 안에서만** 실행합니다. 같은 명령을 허가 없이 다른 사람의 시스템이나 학교·회사·공용 네트워크에 쓰면 정보통신망법 위반이 될 수 있습니다. 실습 네트워크는 외부와 끊긴 Docker 네트워크(`internal`)로 만들고, 실제 악성코드는 쓰지 않습니다.
- **비밀 값:** README와 설정 파일에 적힌 비밀번호는 모두 실습용으로 지어낸 값입니다. 실제 서버에는 쓰지 않습니다. 개인 키와 `.env` 파일은 저장소에 올리지 않습니다(`.gitignore`). 19강의 `site/.env`는 노출된 파일을 찾는 실습에 쓰는 가짜 값이라 예외입니다.
- 시각, 프로세스 번호, 키와 해시처럼 새로 만드는 값은 실행할 때마다 다릅니다.

## License

[MIT License](LICENSE)
