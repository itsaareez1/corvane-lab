/* Is there room for 100 more? Two ways to ask. */
#include <limits.h>

int full_wrong(int used)
{
    return used + 100 < used;       /* smaller than before: wrapped? */
}

int full_right(int used)
{
    return used > INT_MAX - 100;
}
