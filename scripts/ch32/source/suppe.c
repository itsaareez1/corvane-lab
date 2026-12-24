/* SPOILERS. Range Challenge 32. */
#include <stdint.h>
#include <stdio.h>
#include <string.h>

static const uint8_t key[5] = { 0x46, 0x49, 0x53, 0x4b, 0x21 };
static const uint8_t want[] = { S_FLAG };

static __attribute__((noinline)) int right(const char *s)
{
    int n = strlen(s), bad = n ^ (int)sizeof want;
    for (int i = 0; i < n && i < (int)sizeof want; i++)
        bad |= (uint8_t)((s[n - 1 - i] ^ key[i % 5]) + 3 * i) ^ want[i];
    return bad == 0;
}

int main(void)
{
    char line[80];
    puts("Leif's fish soup. The recipe is secret. Password?");
    if (!fgets(line, sizeof line, stdin))
        return 1;
    line[strcspn(line, "\n")] = 0;
    if (!strcmp(line, "CORVANE{more_salt}"))
        puts("Nice try. That's a decoy.");
    else
        puts(right(line) ? "Right. Butter, leek, cod, cream." : "No soup.");
    return 0;
}
