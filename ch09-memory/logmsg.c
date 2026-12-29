/* 고치기 전: 사용자 입력을 printf의 서식 문자열로 그대로 쓴다 */
#include <stdio.h>
int main(int argc, char **argv) {
    if (argc > 1) printf(argv[1]);
    putchar('\n'); return 0;
}
