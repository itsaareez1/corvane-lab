/* logo 1.2: shows a customer's logo and the van on the gate's screen.
 * File: "LG", width, height (2 bytes each), then one byte per dot.
 * Sortvik Automation, 2019 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(int argc, char **argv)
{
    FILE *f;
    uint8_t head[6];
    uint16_t width, height, size;
    char *dots, *van;
    int c, n = 0;

    if (argc != 2 || !(f = fopen(argv[1], "rb")) ||
        fread(head, 1, 6, f) != 6 || memcmp(head, "LG", 2) != 0) {
        puts("not a logo");
        return 1;
    }
    width = head[2] | head[3] << 8;
    height = head[4] | head[5] << 8;

    size = width * height;
    dots = malloc(size);
    van = malloc(32);
    strcpy(van, "load into van 12");

    while (n < width * height && (c = getc(f)) != EOF)
        dots[n++] = c;

    for (int y = 0; y < height && y < 7; y++) {
        for (int x = 0; x < width && x < 40; x++)
            putchar(dots[y * width + x] == '#' ? '#' : ' ');
        putchar('\n');
    }
    puts(van);
    return 0;
}
