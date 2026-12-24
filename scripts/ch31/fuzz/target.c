/* The same program as a libFuzzer target: no files, no start-up. */
#define main tagread_main
#include "step2.c"
#undef main

int LLVMFuzzerTestOneInput(const uint8_t *data, size_t size)
{
    if (size >= 5) {
        uint8_t *scan = malloc(size);   /* a copy of exactly this size */
        memcpy(scan, data, size);
        handle_scan(scan, size);
        free(scan);
    }
    return 0;
}
