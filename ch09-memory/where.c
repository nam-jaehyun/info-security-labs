/* 프로세스 메모리의 네 영역에서 주소를 하나씩 출력한다 */
#include <stdio.h>
#include <stdlib.h>
int global_count = 1;
int main(void) {
    int local = 1; char *heap = malloc(16);
    printf("code  %p\ndata  %p\nheap  %p\nstack %p\n", (void *)main, (void *)&global_count, (void *)heap, (void *)&local);
    free(heap); return 0;
}
