# 25강 침해 대응과 업무 연속성

25강 "따라 해 보기"의 실행 순서다. 가상의 사고에서 모은 증거 세 개를 보존하고, 시간 표기를 맞춰 하나의 타임라인으로 합친다. 증거 파일은 모두 실습용으로 만든 가상 기록이다.

## 필요한 것

| 항목 | 값 |
|---|---|
| 서버 | sec-1 (1강에서 준비한 실습 VM) |
| 도구 | Python 3.12, sha256sum (Ubuntu 24.04 기본) |

## 이 폴더의 파일

| 파일 | 내용 | 시간 표기 |
|---|---|---|
| `evidence/auth.log` | SSH 인증 기록 | 한국 시간 (+09:00) |
| `evidence/audit.txt` | 파일 접근 감사 기록 | UTC (Z) |
| `evidence/firewall.csv` | 방화벽 통신 기록 | Unix 시간 |
| `timeline.py` | 세 기록을 한국 시간으로 맞춰 합친다 | |

## 실행 순서

### 1단계: 증거 파일 확인

```bash
cd ~/info-security-labs && git pull && cd ~
cp -r info-security-labs/ch25-incident ~/ch25 && cd ~/ch25 && ls . evidence
```

### 2단계: 증거 보존하기

```bash
(cd evidence && sha256sum *) > hashes.txt
date -Is | tee collected.txt
cp -a evidence work && chmod -R a-w evidence   # -a: 파일 시간과 권한도 그대로 복사한다
(cd work && sha256sum -c ../hashes.txt)         # 사본이 원본과 같은지 확인: 모두 OK
ls -l evidence
```

### 3단계: 시간 표기 맞추기

```bash
head -1 work/auth.log; head -1 work/audit.txt; sed -n 2p work/firewall.csv
TZ=Asia/Seoul date -d @1799952560 -Is
```

### 4단계: 타임라인 만들기

```bash
python3 timeline.py work
python3 timeline.py work 03:00 04:00     # 시간대를 좁혀 본다
```

### 5단계: 해시로 변조된 증거 찾기

```bash
sed -i '/198.51.100.23,443/d' work/firewall.csv
(cd work && sha256sum -c ../hashes.txt)      # firewall.csv: FAILED
(cd evidence && sha256sum -c ../hashes.txt)  # 모두 OK
cp -a evidence/firewall.csv work/            # 변조된 사본을 원본으로 바꾼다
(cd work && sha256sum -c ../hashes.txt)      # 다시 모두 OK
```

### 6단계: 사고 보고서 쓰기

타임라인에서 확인한 사실과 아직 모르는 것을 나눠 사고 보고서를 쓴다. 명령은 없다.

### 7단계: 정리

```bash
chmod -R u+w evidence && cd ~ && rm -rf ~/ch25
```

## 자주 만나는 오류

| 증상 | 원인 | 해결 |
|---|---|---|
| sha256sum -c가 파일을 못 찾음 | 다른 폴더에서 실행 | (cd evidence && …)처럼 옮겨서 실행 |
| evidence에 저장되지 않음 | 쓰기를 막아 둔 정상 상태 | work의 사본을 고친다 |
| 타임라인의 순서가 이상함 | 시간대를 맞추지 않음 | 모두 한 시간대로 바꿔 비교 |
| 정리할 때 Permission denied | 쓰기 권한이 없는 폴더 | `chmod -R u+w evidence` |
