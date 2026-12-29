/* usage: stock [lock]   두 스레드가 재고를 100만 번씩 줄인다. lock을 주면 잠금(Mutex)으로 한 스레드씩 줄인다 */
#include <pthread.h>
#include <stdio.h>
static long stock = 2000000; static int use_lock; static pthread_mutex_t m = PTHREAD_MUTEX_INITIALIZER;
static void *sell(void *x) {
    for (int i = 0; i < 1000000; i++) {
        if (use_lock) pthread_mutex_lock(&m);
        long now = *(volatile long *)&stock; stock = now - 1;       /* 읽고, 하나 빼서, 쓴다 */
        if (use_lock) pthread_mutex_unlock(&m);
    }
    return x;
}
int main(int argc, char **argv) {
    pthread_t a, b; (void)argv; use_lock = argc > 1;
    pthread_create(&a, 0, sell, 0); pthread_create(&b, 0, sell, 0); pthread_join(a, 0); pthread_join(b, 0);
    printf("남은 재고 %ld (맞는 값 0)\n", stock); return 0;
}
