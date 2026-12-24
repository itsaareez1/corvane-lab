/* Exercise 1. The screen at the front door: a visitor types a name.
 * Built with every switch from section 33.12. */
#include <stdio.h>

struct visitor {
    char name[24];
    int escort;                 /* 1: somebody has to go with them */
};

int main(void)
{
    struct visitor v = {"", 1};
    int c, n = 0;

    while ((c = getchar()) != EOF && c != '\n')
        v.name[n++] = c;
    v.name[n] = 0;
    if (n == 0)
        return 1;
    printf("Welcome, %.24s\n", v.name);
    puts(v.escort ? "Please wait, somebody will fetch you."
                  : "Go right in.");
    return 0;
}
