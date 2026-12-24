# Sortvik Automation, 2019. Same settings as the first version.
CC     = x86_64-linux-gnu-gcc
CFLAGS = -O0 -g -fno-stack-protector -fcf-protection=none -no-pie -static

tagread: tagread.c
	$(CC) $(CFLAGS) -o $@ $<
