/* coldlog: prints a report from Frostline's temperature recorders.
 *   S name     P place     T number degrees     N how many     U unit
 * Written by Leif, on a Friday. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static char name[16], place[24];
static int temp[24], count = 0, seen = 0;
static const char *unit = "C";

static void put(char *to, const char *from)
{
    while ((*to++ = *from++))
        ;
}

static void report(void)
{
    int sum = 0;
    for (int i = 0; i < count; i++)
        sum += temp[i];
    printf("%s (%s): %d %s on average\n", name, place, sum / seen, unit);
}

int main(int argc, char **argv)
{
    static char line[200];
    FILE *f = argc == 2 ? fopen(argv[1], "r") : NULL;

    if (!f)
        return 2;
    while (fgets(line, sizeof line, f)) {
        line[strcspn(line, "\n")] = 0;
        char *arg = strchr(line, ' ') + 1;

        if (line[0] == 'S')
            put(name, arg);
        else if (line[0] == 'P' && strlen(arg) < sizeof place)
            put(place, arg);
        else if (line[0] == 'N')
            count = atoi(arg);
        else if (line[0] == 'U')
            unit = strdup(arg);
        else if (line[0] == 'T') {
            int number = atoi(arg);
            temp[number] = atoi(strrchr(arg, ' ') + 1);
            seen++;
        }
    }
    report();
    return 0;
}
