/* Exercise 3. Counts parcels per lane: "add LANE NUMBER", "report".
 * Built with every switch from section 33.12. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void report(void);

static struct {
    void (*show)(void);
    long count[8];
} t = {report, {0}};

static void report(void)
{
    for (int i = 0; i < 8; i++)
        printf("lane %d: %ld\n", i + 1, t.count[i]);
}

__attribute__((used)) static void clear_year(void)
{
    puts("all counts of the year deleted");
    exit(0);
}

int main(void)
{
    char line[64];
    long lane, number;

    while (fgets(line, sizeof line, stdin)) {
        if (sscanf(line, "add %ld %ld", &lane, &number) == 2) {
            if (lane > 8)
                puts("no such lane");
            else
                t.count[lane - 1] += number;
        } else if (strcmp(line, "report\n") == 0) {
            t.show();
        } else {
            puts("?");
        }
    }
    return 0;
}
