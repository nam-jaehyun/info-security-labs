/* 고친 뒤: 길이를 먼저 확인하고, 버퍼 크기까지만 쓴다 */
#include <stdio.h>
#include <string.h>
int greet(const char *name) {
    char buf[16];
    if (strlen(name) >= sizeof buf) { fprintf(stderr, "이름은 %zu바이트까지\n", sizeof buf - 1); return 1; }
    snprintf(buf, sizeof buf, "%s", name);
    printf("hello, %s\n", buf);
    return 0;
}
int main(int argc, char **argv) { return greet(argc > 1 ? argv[1] : "guest"); }
