# Chapter 38: the analyst's machine. Kali with the forensic tools, and
# QEMU for one small virtual machine (downloads about 100 MB).
FROM corvane-kali-blue:latest
RUN apt-get update -qq \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y \
    --no-install-recommends qemu-system-x86 qemu-utils genisoimage \
    sleuthkit upx-ucl ssdeep binutils file ent socat \
    chainsaw libevtx-utils \
 && rm -rf /var/lib/apt/lists/*
# Volatility 3 isn't packaged for Kali. It comes from PyPI.
RUN pip3 install --break-system-packages volatility3==2.28.2
COPY dfir/vmlib.sh dfir/mkbase.sh dfir/mkweek.sh dfir/custody.py \
     dfir/fakenet.py dfir/netlog.py dfir/det /opt/dfir/
COPY dfir/seed /opt/dfir/seed
COPY dfir/www /opt/dfir/www
COPY dfir/empty /opt/dfir/empty
COPY dfir/samples /opt/dfir/samples
RUN ln -s /opt/dfir/det /usr/local/bin/det
WORKDIR /root/ch38
CMD ["sleep", "infinity"]
