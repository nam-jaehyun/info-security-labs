/* 고치기 전: 이름의 길이를 확인하지 않고 16바이트 버퍼에 복사한다 */
#include <stdio.h>
#include <string.h>
void greet(const char *name) {
    char buf[16];
    strcpy(buf, name);
    printf("hello, %s\n", buf);
}
int main(int argc, char **argv) { greet(argc > 1 ? argv[1] : "guest"); return 0; }
