/* beat: a training server with one old mistake. It answers "are you
 * still there?" messages, on this computer only.
 *
 *   request   01  length (2 bytes)  payload
 *   answer    02  length (2 bytes)  the same payload
 */
#include <arpa/inet.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#define PORT 4433

static char *request;
static char *session[8];

/* Other people's sessions, in the same memory. All made up. */
static void start_sessions(void)
{
    static const char *who[8] = { "anna.lab", "bo.lab", "carl.lab",
        "dina.lab", "erik.lab", "fay.lab", "gus.lab", "hana.lab" };
    for (int i = 0; i < 8; i++) {
        session[i] = malloc(64);
        snprintf(session[i], 64, "user=%s; session=%08x%08x", who[i],
                 (i + 1) * 0x1f3a5c71u, (i + 7) * 0x5bd1e995u);
    }
}

static void answer(int s, int got)
{
    int length = (uint8_t)request[1] << 8 | (uint8_t)request[2];
    char *reply;

    if (got < 3 || request[0] != 1)
        return;
    reply = malloc(3 + length);
    reply[0] = 2;
    reply[1] = request[1];
    reply[2] = request[2];
    memcpy(reply + 3, request + 3, length);
    if (write(s, reply, 3 + length) < 0)
        perror("write");
    free(reply);
}

int main(void)
{
    struct sockaddr_in here = { .sin_family = AF_INET,
        .sin_port = htons(PORT),
        .sin_addr.s_addr = htonl(INADDR_LOOPBACK) };
    int on = 1, door = socket(AF_INET, SOCK_STREAM, 0);

    signal(SIGPIPE, SIG_IGN);
    setsockopt(door, SOL_SOCKET, SO_REUSEADDR, &on, sizeof on);
    request = malloc(1024);
    start_sessions();
    if (bind(door, (struct sockaddr *)&here, sizeof here) ||
        listen(door, 5)) {
        perror("beat");
        return 1;
    }
    for (;;) {
        int s = accept(door, NULL, NULL);
        int got = read(s, request, 1024);
        if (got > 0)
            answer(s, got);
        close(s);
    }
}
