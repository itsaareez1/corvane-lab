/* tagread 2.4: reads one scan from the gate and picks the lane.
 * Sortvik Automation, 2019, 2027 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define LANES 8

enum { F_REF = 1, F_LANE = 2, F_DEST = 3, F_BOX = 4 };

struct label {
    char ref[16];
    char dest[32];
    int lane;
    int percent;            /* box 1 of 2 is 50 percent */
};

static unsigned crc16(const uint8_t *p, int n)
{
    unsigned c = 0xffff;
    while (n-- > 0) {
        c ^= (unsigned)*p++ << 8;
        for (int i = 0; i < 8; i++)
            c = (c & 0x8000) ? (c << 1) ^ 0x1021 : c << 1;
    }
    return c & 0xffff;
}

/* Copies n bytes and a closing zero, or nothing if they don't fit. */
int copy_text(char *to, size_t room, const uint8_t *from, size_t n)
{
    if (n >= room)
        return -1;
    memcpy(to, from, n);
    to[n] = 0;
    return 0;
}

/* 0 if the scan is good, or a text that says what's wrong with it. */
const char *read_fields(const uint8_t *scan, const uint8_t *end,
                        struct label *l)
{
    const uint8_t *p = scan + 3;

    for (int count = scan[2]; count > 0; count--) {
        if (end - p < 2 || end - p - 2 < p[1])
            return "scan ends too early";
        int type = p[0], n = p[1];
        const uint8_t *data = p + 2;

        if (type == F_REF && copy_text(l->ref, sizeof l->ref, data, n))
            return "reference too long";
        if (type == F_DEST && copy_text(l->dest, sizeof l->dest, data, n))
            return "destination too long";
        if (type == F_LANE) {
            if (n != 1 || data[0] < 1 || data[0] > LANES)
                return "no such lane";
            l->lane = data[0];
        }
        if (type == F_BOX) {
            if (n != 2 || data[1] == 0 || data[0] > data[1])
                return "box count makes no sense";
            l->percent = 100 * data[0] / data[1];
        }
        p = data + n;
    }
    return 0;
}

int handle_scan(const uint8_t *scan, long size)
{
    struct label l;
    const char *wrong;

    memset(&l, 0, sizeof l);
    if ((wrong = read_fields(scan, scan + size, &l))) {
        printf("to the manual lane: %s\n", wrong);
        return 1;
    }
    printf("%s  lane %d  %s\n", l.ref, l.lane, l.dest);
    return 0;
}

/* Only for Sortvik's engineers, with the key switch turned. */
void service_mode(void)
{
    puts("SERVICE MODE: belt control unlocked");
    exit(0);
}

int main(int argc, char **argv)
{
    char banner[] = "tagread 2.4";
    FILE *f;
    uint8_t *scan;
    long size;

    if (argc == 2 && strcmp(argv[1], "-V") == 0) {
        puts(banner);
        return 0;
    }
    if (argc == 2 && strcmp(argv[1], "-k") == 0) {
        if (getenv("KEY_SWITCH"))
            service_mode();
        puts("turn the key switch first");
        return 1;
    }
    if (argc != 2 || !(f = fopen(argv[1], "rb"))) {
        fprintf(stderr, "usage: tagread SCAN\n");
        return 2;
    }
    fseek(f, 0, SEEK_END);
    size = ftell(f);
    rewind(f);
    scan = malloc(size + 1);
    if (fread(scan, 1, size, f) != (size_t)size || size < 5 ||
        scan[0] != 'T' || scan[1] != 'G') {
        puts("not a scan");
        return 1;
    }
#ifndef FUZZING_BUILD_MODE_UNSAFE_FOR_PRODUCTION
    if (crc16(scan, size - 2) !=
        (unsigned)(scan[size - 2] << 8 | scan[size - 1])) {
        puts("bad checksum, scan again");
        return 1;
    }
#endif
    return handle_scan(scan, size - 2);
}
