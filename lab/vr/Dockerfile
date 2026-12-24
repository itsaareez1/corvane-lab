# Chapters 31 to 33: a workbench for looking at programs. Compilers, the
# GDB debugger, the AFL++ fuzzer, and QEMU, which runs the x86-64 practice
# programs on every kind of computer. Debian 13 doesn't change its
# compiler, so your output stays close to the book's.
FROM debian:13
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y \
      --no-install-recommends \
      gcc libc6-dev make gdb-multiarch file xxd python3 less \
      gcc-x86-64-linux-gnu libc6-dev-amd64-cross qemu-user \
      afl++ clang libclang-rt-dev \
 && apt-get clean && rm -rf /var/lib/apt/lists/*
RUN useradd -m -s /bin/bash -u 1000 analyst
USER analyst
RUN mkdir -p /home/analyst/ch31
WORKDIR /home/analyst/ch31
ENV LANG=C.UTF-8
CMD ["sleep", "infinity"]
