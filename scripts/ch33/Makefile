# Builds the programs of Chapter 33. The files in bin/ are in the
# repository already: the book's addresses come from them.
X     = x86_64-linux-gnu-gcc
OLD   = -O0 -g -fno-stack-protector -fcf-protection=none
FIXED = -no-pie -static
HARD  = -O2 -g -fstack-protector-strong -D_FORTIFY_SOURCE=3 \
        -fstack-clash-protection -fcf-protection=full \
        -fPIE -static-pie -Wl,-z,relro,-z,now,-z,noexecstack
TOOLS = tagread logo gatelog lanes

all: $(TOOLS:%=bin/2019/%) $(TOOLS:%=bin/switches/%) \
     $(TOOLS:%=bin/repaired/%) bin/canary/tagread bin/pie/tagread \
     bin/cfi/lanes small/heap small/tryrun small/tryrun-old \
     lab/visitors lab/locker lab/tally

bin/2019/%: gate/%.c;     @mkdir -p $(@D); $(X) $(OLD) $(FIXED) -o $@ $<
bin/switches/%: gate/%.c; @mkdir -p $(@D); $(X) $(HARD) -w -o $@ $<
bin/repaired/%: fixed/%.c
	@mkdir -p $(@D); $(X) $(HARD) -Wall -Wextra -Werror -o $@ $<
bin/canary/%: gate/%.c
	@mkdir -p $(@D); $(X) $(OLD) $(FIXED) -fstack-protector-strong -o $@ $<
bin/pie/%: gate/%.c
	@mkdir -p $(@D); $(X) $(OLD) -fPIE -static-pie -o $@ $<
bin/cfi/%: gate/%.c
	@mkdir -p $(@D); clang --target=x86_64-linux-gnu -O1 -g -flto \
	  -fvisibility=hidden -fsanitize=cfi-icall -fno-inline -static -o $@ $<
small/heap: small/heap.c;     $(X) $(OLD) $(FIXED) -o $@ $<
small/tryrun: small/tryrun.c; $(X) $(OLD) $(FIXED) -o $@ $<
small/tryrun-old: small/tryrun.c; $(X) $(OLD) $(FIXED) -z execstack -o $@ $<
lab/visitors lab/tally: lab/%: lab/%.c; $(X) $(HARD) -w -o $@ $<
lab/locker: lab/locker.c
	$(X) $(OLD) $(FIXED) -fstack-protector-strong -w -o $@ $<

auction: ../../challenges/challenge-33/auction.c
	$(X) $(HARD) -fwrapv -w -o $(<D)/auction $<

# Only on an ARM64 computer. The finished files are in the repository.
ARM = gcc -O0 -g -static -fno-stack-protector
arm: ; @mkdir -p bin/arm64
	$(ARM) -mbranch-protection=none -o bin/arm64/tagread gate/tagread.c
	$(ARM) -mbranch-protection=standard \
	  -o bin/arm64/tagread-pac gate/tagread.c
	$(ARM) -mbranch-protection=none -o bin/arm64/lanes gate/lanes.c
