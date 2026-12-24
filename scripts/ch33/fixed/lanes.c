/* lanes 1.2: opens and closes lanes, and keeps the operator's notes.
 * Sortvik Automation, 2027 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct lane {
    char name[24];
    void (*signal)(const char *name);
};

static struct lane *lanes[9];           /* 1 to 8 are used */
static char *notes[16];
static int note_count;

static void beep(const char *name) { printf("beep: %.24s\n", name); }

/* Only for Sortvik's engineers, with the key switch turned. */
void service_mode(void)
{
    puts("SERVICE MODE: belt control unlocked");
    exit(0);
}

static int read_line(char *to, int room)
{
    int c, n = 0;
    memset(to, 0, room);
    while ((c = getchar()) != EOF && c != '\n')
        if (n < room - 1)
            to[n++] = c;
    return c != EOF;
}

int main(void)
{
    char line[64];

    setvbuf(stdout, NULL, _IOLBF, 0);
    while (read_line(line, sizeof line)) {
        char *arg = strchr(line, ' ');
        int n = arg ? atoi(++arg) : 0;

        if (n < 0 || n > 8)
            n = 0;
        if (strncmp(line, "open ", 5) == 0 && n) {
            lanes[n] = malloc(sizeof *lanes[n]);
            snprintf(lanes[n]->name, 24, "lane %d", n);
            lanes[n]->signal = beep;
        } else if (strncmp(line, "close ", 6) == 0 && lanes[n]) {
            printf("closed: %.24s\n", lanes[n]->name);
            free(lanes[n]);
            lanes[n] = NULL;
        } else if (strncmp(line, "note ", 5) == 0 && note_count < 16) {
            notes[note_count] = malloc(32);
            memcpy(notes[note_count++], arg, 32);
        } else if (strncmp(line, "test ", 5) == 0 && lanes[n]) {
            lanes[n]->signal(lanes[n]->name);
        } else if (strcmp(line, "service") == 0 && getenv("KEY_SWITCH")) {
            service_mode();
        } else {
            puts("?");
        }
    }
    return 0;
}
