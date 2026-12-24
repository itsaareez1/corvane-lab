/* Exercise 2. The parcel lockers behind Warehouse 1.
 * Built with guard values, at a fixed address. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

void open_all(void)
{
    puts("all lockers open");
    exit(0);
}

static int line(char *to, int room)
{
    int n = 0;
    while (n < room && read(0, to + n, 1) == 1 && to[n] != '\n')
        n++;
    return n;
}

void greet(void)
{
    char name[64] = "";
    line(name, sizeof name - 1);
    printf("hello ");
    printf(name);
    printf("\n");
}

void open_one(void)
{
    char code[16] = "";
    line(code, 160);
    puts(strcmp(code, "4417") == 0 ? "locker 9 open" : "wrong code");
}

int main(void)
{
    setvbuf(stdout, NULL, _IONBF, 0);
    puts("name?");
    greet();
    puts("code?");
    open_one();
    puts("bye");
    return 0;
}
