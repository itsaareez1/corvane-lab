/* gatelog 1.0: writes the operator's notes into the day's log.
 * "pin NNNN" unlocks the belt settings. Sortvik Automation, 2019 */
#include <stdio.h>
#include <string.h>

int main(void)
{
    char pin[8] = "", line[128];
    FILE *f = fopen("gate.conf", "r");

    if (!f || fscanf(f, "pin=%7s", pin) != 1)
        return 2;
    setvbuf(stdout, NULL, _IOLBF, 0);
    while (fgets(line, sizeof line, stdin)) {
        line[strcspn(line, "\n")] = 0;
        if (strncmp(line, "pin ", 4) == 0) {
            puts(strcmp(line + 4, pin) == 0 ? "belt settings unlocked"
                                            : "wrong pin");
        } else {
            printf("note: ");
            printf(line);
            printf("\n");
        }
    }
    return 0;
}
