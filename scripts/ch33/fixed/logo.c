/* logo 1.3: shows a customer's logo and the van on the gate's screen.
 * File: "LG", width, height (2 bytes each), then one byte per dot.
 * Sortvik Automation, 2027 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(int argc, char **argv)
{
    FILE *f;
    uint8_t head[6];
    size_t width, height, size, n = 0;
    char *dots, *van;
    int c;

    if (argc != 2 || !(f = fopen(argv[1], "rb")) ||
        fread(head, 1, 6, f) != 6 || memcmp(head, "LG", 2) != 0) {
        puts("not a logo");
        return 1;
    }
    width = (size_t)head[2] | (size_t)head[3] << 8;
    height = (size_t)head[4] | (size_t)head[5] << 8;
    if (width < 1 || width > 200 || height < 1 || height > 100) {
        puts("logo too large");
        return 1;
    }
    size = width * height;
    dots = calloc(size, 1);
    van = malloc(32);
    if (!dots || !van)
        return 1;
    strcpy(van, "load into van 12");

    while (n < size && (c = getc(f)) != EOF)
        dots[n++] = (char)c;

    for (size_t y = 0; y < height && y < 7; y++) {
        for (size_t x = 0; x < width && x < 40; x++)
            putchar(dots[y * width + x] == '#' ? '#' : ' ');
        putchar('\n');
    }
    puts(van);
    return 0;
}
