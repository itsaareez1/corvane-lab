/* SPOILERS. The program from the practical lab. It's harmless: at 14:20 on
 * a working day it writes one line about coffee. */
#include <fcntl.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

#define N __attribute__((noinline))
static const uint8_t a[] = { S_STATUS }, b[] = { S_TRACER },
    c[] = { S_LOG }, d[] = { S_TEXT }, e[] = { S_HOST };

static N char *open_text(const uint8_t *in, int n)
{
    char *out = calloc(n + 1, 1);
    uint8_t k = 0xa7;
    for (int i = 0; i < n; i++) {
        out[i] = in[i] ^ k;
        k = k * 5 + 3;
    }
    return out;
}

static N int watched(void)
{
    char line[128], *key = open_text(b, sizeof b);
    int found = 0;
    FILE *f = fopen(open_text(a, sizeof a), "r");
    while (f && fgets(line, sizeof line, f))
        if (!strncmp(line, key, sizeof b))
            found = atoi(line + sizeof b);
    return found;
}

static N int right_place(void)
{
    char here[64];
    gethostname(here, sizeof here);
    return !strcmp(here, open_text(e, sizeof e)) || getenv("NATTEVAKT");
}

int main(void)
{
    time_t now = time(NULL);
    long minute = now / 60 % 1440, day = (now / 86400 + 3) % 7;
    char *log = open_text(c, sizeof c);

    if (watched() || !right_place())
        return 0;
    if (day == 0 && minute < 860)
        unlink(log);
    if (day < 5 && minute == 860) {
        int f = open(log, O_WRONLY | O_CREAT | O_APPEND, 0600);
        char *text = open_text(d, sizeof d);
        if (write(f, text, strlen(text)) < 0)
            return 1;
        close(f);
    }
    return 0;
}
