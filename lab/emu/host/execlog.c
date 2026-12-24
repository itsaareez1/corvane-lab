/* execlog: tell syslog about every program that starts on this server.
   A stand-in for auditd, which can't run in a container: there's only
   one kernel, and it keeps only one audit log. Loaded through
   /etc/ld.so.preload, so it sees each dynamically linked program. */
#include <stdio.h>
#include <string.h>
#include <syslog.h>
#include <unistd.h>
#include <pwd.h>

__attribute__((constructor)) static void started(int n, char **a)
{
    static const char *skip[] = {"cron", "systemd", "(", "sshd", "rsyslogd",
        "agetty", "dbus", "unix_chkpwd", "filewatch", "login", 0};
    char line[400] = "";
    const char *me;
    struct passwd *p;
    int i;

    if (n < 1 || access("/etc/execlog.on", F_OK) || getuid() == 0)
        return;
    me = strrchr(a[0], '/');
    me = me ? me + 1 : a[0];
    for (i = 0; skip[i]; i++)
        if (!strncmp(me, skip[i], strlen(skip[i])))
            return;
    for (i = 0; i < n; i++) {
        strncat(line, a[i], sizeof line - strlen(line) - 2);
        strcat(line, " ");
    }
    for (i = 0; line[i]; i++)
        if (line[i] == '\n')
            line[i] = ' ';
    p = getpwuid(getuid());
    openlog("exec", 0, LOG_AUTHPRIV);
    syslog(LOG_INFO, "%s: %s", p ? p->pw_name : "?", line);
    closelog();
}
