/* SPOILERS. The program from the gray box, written for this book.
 * Read it after you've done the chapter, not before.
 *
 *   W grams     answer GO or HOLD        S         status
 *   P code      service mode             L grams   new limit (service)
 */
#include <netdb.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <time.h>
#include <unistd.h>

#define LAST_DAY 20969                  /* 31 May 2027, days since 1970 */

static char serial[16] = "00000000";
static int limit = 31500, service;

/* "limits.tyngdal.example", so that nobody finds it with strings */
static const uint8_t home[] = { HOME_BYTES };

static __attribute__((noinline)) char *unhide(const uint8_t *in, int n)
{
    char *out = malloc(n + 1);
    for (int i = 0; i < n; i++)
        out[i] = in[i] ^ (0x5a + i);
    out[n] = 0;
    return out;
}

static __attribute__((noinline)) unsigned code_for(const char *s)
{
    unsigned c = 0x1d0f;
    for (; *s; s++)
        c = (c * 31 + (*s - '0')) & 0xffff;
    return c ^ 0x4e56;
}

static __attribute__((noinline)) void read_config(const char *path)
{
    char line[64];
    FILE *f = fopen(path, "r");
    if (!f)
        return;
    while (fgets(line, sizeof line, f)) {
        sscanf(line, "serial=%15[0-9]", serial);
        sscanf(line, "limit=%d", &limit);
    }
    fclose(f);
}

static __attribute__((noinline)) void ask_home(void)
{
    char buf[256], *host = unhide(home, sizeof home);
    struct addrinfo want = { .ai_family = AF_INET,
                             .ai_socktype = SOCK_STREAM }, *a;
    int s, n;

    if (getaddrinfo(host, "8080", &want, &a) == 0) {
        s = socket(AF_INET, SOCK_STREAM, 0);
        if (connect(s, a->ai_addr, a->ai_addrlen) == 0) {
            n = snprintf(buf, sizeof buf,
                         "GET /tv200/%s HTTP/1.0\r\n\r\n", serial);
            if (write(s, buf, n) == n &&
                (n = read(s, buf, sizeof buf - 1)) > 0) {
                char *p;
                buf[n] = 0;
                if ((p = strstr(buf, "limit=")))
                    limit = atoi(p + 6);
            }
        }
        close(s);
        freeaddrinfo(a);
    }
    free(host);
}

static __attribute__((noinline)) void weigh(int grams)
{
    if (time(NULL) / 86400 > LAST_DAY)
        puts("HOLD 7");
    else if (grams <= 0)
        puts("HOLD 2");
    else if (grams > limit)
        puts("HOLD 1");
    else
        puts("GO");
}

int main(int argc, char **argv)
{
    char line[64];

    setvbuf(stdout, NULL, _IOLBF, 0);
    read_config(argc > 1 ? argv[1] : "main.conf");
    ask_home();
    while (fgets(line, sizeof line, stdin)) {
        int number = atoi(line + 1);
        switch (line[0]) {
        case 'W':
            weigh(number);
            break;
        case 'S':
            printf("TV200 1.7 sn %s limit %d\n", serial, limit);
            break;
        case 'P':
            service = (unsigned)number == code_for(serial);
            puts(service ? "SERVICE" : "NO");
            break;
        case 'L':
            if (service) {
                limit = number;
                puts("OK");
            } else
                puts("NO");
            break;
        default:
            puts("?");
        }
    }
    return 0;
}
