/* Writes six bytes of machine code into a variable and calls them:
 * mov eax,42; ret. */
#include <stdio.h>

int main(void)
{
    unsigned char bytes[] = {0xb8, 42, 0, 0, 0, 0xc3};
    int (*answer)(void) = (int (*)(void))bytes;

    printf("the variable says %d\n", answer());
    return 0;
}
