# 9강 메모리 공격

9강 "따라 해 보기"의 실행 순서다. 취약한 프로그램에서 문제를 찾아 고치고, 컴파일러와 운영체제의 보호 기법(카나리, NX, ASLR, PIE, RELRO)이 하는 일을 확인한다. 모두 직접 만든 작은 프로그램이라 관리자 권한 없이 실행할 수 있다. 출력은 Ubuntu 24.04의 gcc와 Bash에서 얻었다. 배포판과 gcc의 기본 설정이 다르면 결과도 다를 수 있다. 프로그램이 멈추면 보호 기법이 멈춘 것인지 메시지로 확인한다.

## 필요한 것

| 항목 | 값 |
|---|---|
| 서버 | sec-1 (1강에서 준비한 실습 VM) |
| 도구 | gcc 13.3.0, binutils의 readelf, Bash. 없으면 `sudo apt-get install -y build-essential`로 설치한다 |

## 이 폴더의 파일

| 파일 | 내용 |
|---|---|
| `where.c` | 네 영역의 주소를 출력한다 |
| `greet.c`, `greet_fixed.c` | 이름을 16바이트 버퍼에 복사하는 프로그램, 고치기 전과 뒤 |
| `logmsg.c` | 사용자 입력을 서식 문자열로 쓴 프로그램 |
| `stock.c` | 두 스레드가 재고를 줄이는 프로그램 |
| `protcheck.sh` | 실행 파일에 들어 있는 보호 기법 확인 |

## 실행 순서

### 1단계: 네 영역의 주소 확인

```bash
cd ~/info-security-labs && git pull && cd ~
cp -r info-security-labs/ch09-memory ~/ch09 && cd ~/ch09
gcc -o where where.c && ./where
```

### 2단계: ASLR 켬과 끔의 비교

`setarch -R`은 그 명령 하나에만 적용된다.

```bash
for i in 1 2 3; do ./where | grep stack; done
for i in 1 2 3; do setarch -R ./where | grep stack; done
```

### 3단계: 버퍼 오버플로와 카나리 검사

```bash
gcc -o greet greet.c
./greet hana
L=$(printf 'A%.0s' {1..40}); echo ${#L}
./greet $L 2>&1 | cat; echo "exit ${PIPESTATUS[0]}"
```

### 4단계: AddressSanitizer로 오류 위치 찾기

```bash
gcc -g -fsanitize=address -o greet_asan greet.c
./greet_asan $L 2>&1 | grep -E "WRITE|#1|overflows" | cut -c1-85
sed -n 5,6p greet.c
```

### 5단계: 고친 프로그램 확인

```bash
gcc -o greet_fixed greet_fixed.c
./greet_fixed $L; echo "exit $?"
./greet_fixed hana
```

### 6단계: 실행 파일의 보호 기법 점검

`greet_bare`는 비교용이라 실행하지 않는다.

```bash
gcc -fno-stack-protector -no-pie -z norelro -o greet_bare greet.c
./protcheck.sh greet greet_bare /usr/bin/ssh /usr/bin/passwd
```

### 7단계: 포맷 스트링 취약점 확인과 수정

```bash
gcc -o logmsg logmsg.c 2>&1 | grep warning | cut -c1-80
./logmsg "hello"; ./logmsg "%p %p %p"
sed 's/printf(argv\[1\])/printf("%s", argv[1])/' logmsg.c > logmsg_fixed.c
gcc -Werror=format-security -o logmsg_fixed logmsg_fixed.c
./logmsg_fixed "%p %p %p"
```

### 8단계: 레이스 컨디션과 잠금

```bash
gcc -O1 -pthread -o stock stock.c
for i in 1 2 3; do ./stock; done
./stock lock
gcc -g -fsanitize=thread -pthread -o stock_tsan stock.c
setarch -R ./stock_tsan 2>&1 | grep SUMMARY | head -1
```

### 9단계: 실습 정리

```bash
cd ~ && rm -rf ~/ch09
```

## 자주 만나는 오류

| 증상 | 원인 | 해결 |
|---|---|---|
| `Command 'gcc' not found` | 컴파일러가 설치되지 않음 | `sudo apt-get install -y build-essential` |
| $L이 비어 있음 | 셸을 새로 열어 변수가 사라짐 | 3단계의 L=… 줄을 다시 실행한다 |
| 주소가 슬라이드와 다름 | ASLR이 매번 바꾼다 | 정상이다 |
| 잠금 없이도 재고가 0 | 이번 실행에서는 오류가 드러나지 않음 | 여러 번 실행한다. vCPU는 2개 이상이 좋다 |
| `FATAL: ThreadSanitizer: unexpected memory mapping` | ThreadSanitizer가 쓸 주소와 ASLR의 배치가 충돌 | `setarch -R`을 붙여 실행한다 |
