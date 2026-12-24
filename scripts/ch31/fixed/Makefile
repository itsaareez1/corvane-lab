# Sortvik Automation, 2027. Today's protections, and no warnings allowed.
CC     = x86_64-linux-gnu-gcc
CFLAGS = -O2 -g -Wall -Wextra -Werror -fstack-protector-strong \
         -D_FORTIFY_SOURCE=3 -fPIE -static-pie

tagread-2.4: tagread-2.4.c
	$(CC) $(CFLAGS) -o $@ $<
