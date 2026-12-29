/* 실행한 사람(real UID)과 권한 판단에 쓰는 사용자(effective UID)를 출력한다 */
#include <stdio.h>
#include <unistd.h>

int main(void) {
    printf("real UID = %d, effective UID = %d\n", (int)getuid(), (int)geteuid());
    return 0;
}
