/* The lab's clock: LAB_TIME in seconds since 1970, instead of today. */
#include <stdlib.h>
#include <time.h>

time_t time(time_t *t)
{
    time_t now = atol(getenv("LAB_TIME"));
    if (t)
        *t = now;
    return now;
}
