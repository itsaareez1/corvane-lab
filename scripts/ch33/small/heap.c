/* What malloc and free do with a few small pieces of memory. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(void)
{
    char *a = malloc(24), *b = malloc(24), *c = malloc(25), *d = malloc(1);
    printf("a %p  24 bytes\nb %p  24 bytes\n", (void *)a, (void *)b);
    printf("c %p  25 bytes\nd %p   1 byte\n", (void *)c, (void *)d);
    strcpy(b, "still here");
    free(b);
    char *e = malloc(20);
    printf("e %p  20 bytes, after b was given back\n", (void *)e);
    return 0;
}
