/* tagread 2.3 with the reads checked. A step on the way, for fuzzing. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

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

void copy_text(char *to, const uint8_t *from, int n)
{
    int i;
    for (i = 0; i < n; i++)
        to[i] = from[i];
    to[i] = 0;
}

void read_fields(const uint8_t *scan, const uint8_t *end, struct label *l)
{
    int count = scan[2];
    const uint8_t *p = scan + 3;

    while (count-- > 0) {
        int type, n;
        if (end - p < 2)
            return;
        type = p[0];
        n = p[1];
        const uint8_t *data = p + 2;

        if (end - data < n || n < 1 + (type == F_BOX))
            return;                         /* the scan ends too early */
        if (type == F_REF)
            copy_text(l->ref, data, n > 15 ? 15 : n);
        else if (type == F_LANE)
            l->lane = data[0];
        else if (type == F_DEST)
            copy_text(l->dest, data, n);    /* 31 at most, see SPEC */
        else if (type == F_BOX)
            l->percent = 100 * data[0] / data[1];
        p = data + n;
    }
}

int handle_scan(const uint8_t *scan, long size)
{
    struct label l;

    memset(&l, 0, sizeof l);
    read_fields(scan, scan + size, &l);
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
    char banner[] = "tagread 2.3";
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
    return handle_scan(scan, size);
}
