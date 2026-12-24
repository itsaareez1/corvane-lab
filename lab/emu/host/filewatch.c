/* filewatch FOLDER...: tell syslog when a file in one of the folders is
   renamed, deleted or newly written. */
#include <limits.h>
#include <stdio.h>
#include <sys/inotify.h>
#include <syslog.h>
#include <unistd.h>

int main(int n, char **a)
{
    char buf[65536];
    int fd = inotify_init(), i, got;

    for (i = 1; i < n; i++)
        inotify_add_watch(fd, a[i], IN_MOVED_FROM | IN_DELETE
                                        | IN_CLOSE_WRITE);
    openlog("files", 0, LOG_AUTHPRIV);
    while ((got = read(fd, buf, sizeof buf)) > 0)
        for (char *p = buf; p < buf + got;) {
            struct inotify_event *e = (void *)p;
            if (e->len && e->name[0] != '.')
                syslog(LOG_INFO, "%s %s/%s",
                       e->mask & IN_MOVED_FROM ? "renamed"
                       : e->mask & IN_DELETE ? "deleted" : "written",
                       a[e->wd], e->name);
            p += sizeof *e + e->len;
        }
    return 0;
}
