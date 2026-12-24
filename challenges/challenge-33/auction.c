/* Leif's fish auction. You have 100 crowns. */
#include <stdio.h>
#include <string.h>

static const unsigned char drawer[] = {
    0x18, 0x37, 0xc7, 0xe4, 0x8e, 0xa2, 0x4c, 0x5d, 0x20, 0x0f, 0x19, 0xc5,
    0xda, 0xbb, 0x87, 0x6b, 0x58, 0x17, 0x0c, 0xec, 0xc0, 0xd1, 0xa0, 0x85,
    0x67, 0x55, 0x3f, 0x03, 0xe8, 0xd1, 0xb2, 0x81, 0x8c, 0x79, 0x4c, 0x21,
    0x12};

static void receipt(void)
{
    char word[40] = "", name[160];

    /* the auction word, for the cashier's eyes only */
    for (unsigned i = 0; i < sizeof drawer; i++)
        word[i] = drawer[i] ^ (0x5b + 29 * i);
    printf("Name for the receipt? ");
    if (!fgets(name, sizeof name, stdin))
        return;
    printf("Sold to ");
    printf(name);
    puts(word[0] ? "The cashier has written down the auction word." : "");
}

int main(void)
{
    int choice, crates, total;

    setvbuf(stdout, NULL, _IONBF, 0);
    puts("LEIF'S FISH AUCTION - you have 100 crowns\n"
         "1  herring              20 crowns a crate\n"
         "2  the golden cod   1129660 crowns a crate");
    printf("Which one, and how many crates? ");
    if (scanf("%d %d%*c", &choice, &crates) != 2 ||
        choice < 1 || choice > 2 || crates < 1 || crates > 5000) {
        puts("Leif shakes his head.");
        return 1;
    }
    total = crates * (choice == 1 ? 20 : 1129660);
    printf("That's %d crowns.\n", total);
    if (total < 0)
        puts("Nice try. Leif pays nobody for taking his fish.");
    else if (total > 100)
        puts("You can't afford that.");
    else if (choice == 1)
        puts("Herring it is. Wrapped in newspaper, no receipt.");
    else
        receipt();
    return 0;
}
