/* Prints one address from each part of its own memory. */
#include <stdio.h>
#include <stdlib.h>

int counter;

int main(void)
{
    int here;
    printf("code  %p\ndata  %p\n", (void *)main, (void *)&counter);
    printf("heap  %p\nlibc  %p\n", malloc(24), (void *)puts);
    printf("stack %p\n", (void *)&here);
    return 0;
}
