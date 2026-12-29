#!/bin/bash
# 서버 보안 설정 점검: 항목마다 지금 값과 기준을 비교해 양호/취약을 출력한다.
# usage: sudo ./check.sh
ok=0; bad=0
row() {  # 이름, 지금 값, 기준, 결과(0=양호)
  if [ "$4" -eq 0 ]; then r="양호"; ok=$((ok+1)); else r="취약"; bad=$((bad+1)); fi
  printf '[%s] %-26s now=%-20s want=%s\n' "$r" "$1" "$2" "$3"
}
ssh_v() { sshd -T 2>/dev/null | awk -v k="$1" '$1==k {print $2}'; }
v=$(ssh_v permitrootlogin);        [ "$v" = no ];   row "ssh PermitRootLogin" "$v" "no" $?
v=$(ssh_v passwordauthentication); [ "$v" = no ];   row "ssh PasswordAuthentication" "$v" "no" $?
v=$(ssh_v kbdinteractiveauthentication); [ "$v" = no ]; row "ssh KbdInteractiveAuth" "$v" "no" $?
v=$(ssh_v x11forwarding);          [ "$v" = no ];   row "ssh X11Forwarding" "$v" "no" $?
v=$(ssh_v maxauthtries);           [ "$v" -le 4 ];  row "ssh MaxAuthTries" "$v" "<=4" $?
v=$(ssh_v clientaliveinterval);    [ "$v" -gt 0 ];  row "ssh ClientAliveInterval" "$v" ">0" $?
# libpwquality는 conf.d를 먼저, pwquality.conf를 나중에 읽고 나중 값을 쓴다. 적지 않으면 기본값 8이다
v=$(cat /etc/security/pwquality.conf.d/*.conf /etc/security/pwquality.conf 2>/dev/null | awk -F= '{sub(/#.*/,""); gsub(/[ \t]/,"")} $1=="minlen" {m=$2} END {print (m == "" ? 8 : m)}')
[ "$v" -ge 12 ];                                    row "password minlen" "$v" ">=12" $?
v=$(stat -c '%U:%G %a' /etc/shadow)   # 소유자와 그룹도 함께 본다. root만 읽는 600은 더 엄격하므로 양호로 본다
[ "$v" = "root:shadow 640" ] || [[ "$v" == root:*" 600" ]]; row "/etc/shadow" "$v" "root:shadow 640" $?
v=$(awk -F: '$3==0' /etc/passwd | wc -l); [ "$v" -eq 1 ]; row "UID 0 accounts" "$v" "1" $?
v=0; eval "$(apt-config shell v APT::Periodic::Unattended-Upgrade)"; [ "${v:-0}" -ge 1 ]; row "auto security update" "${v:-0}" "1" $?
echo "양호 $ok, 취약 $bad"
