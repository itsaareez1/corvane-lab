#!/bin/bash
# Ghidra 12.2 brings its decompiler ready-made for Linux and Windows on
# x86-64 only. This builds it for ARM64 from the source in the package.
docker run --rm -u root --network none -v corvane_re_tools:/t \
  corvane-bench:latest bash -c '
set -e; cd /t/ghidra/Ghidra/Features/Decompiler
mkdir -p os/linux_arm_64
make -s -j4 -C src/decompile/cpp ghidra_opt ARCH_TYPE= \
  > /tmp/log 2>&1 || { tail -5 /tmp/log; exit 1; }
mv src/decompile/cpp/ghidra_opt os/linux_arm_64/decompile
rm -rf src/decompile/cpp/ghi_opt; ls -l os/linux_arm_64'
