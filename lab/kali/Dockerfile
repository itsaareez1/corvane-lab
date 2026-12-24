# Small Kali toolbox for the early chapters.
# Each chapter adds the tools it needs to the list below.
# Chapter 2: nmap to traceroute. Chapter 3: tcpdump to arping.
# Chapter 4: openssh-client.
# Chapter 6: python3 to libicu78, and PowerShell (below).
# Chapter 7: john to python3-cryptography.
# Chapters 8 to 11: the separate layer below the PowerShell step.
# Chapter 12: exploitdb, in its own layer at the end.
ARG KALI_BASE=kalilinux/kali-rolling
FROM ${KALI_BASE}

RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y \
      --no-install-recommends \
      nmap curl ca-certificates iputils-ping netcat-openbsd \
      dnsutils iproute2 traceroute \
      tcpdump tshark sipcalc openssl iputils-arping \
      openssh-client \
      python3 python3-venv python3-pip git less jq libicu78 \
      john testssl.sh xxd bsdextrautils \
      python3-bcrypt python3-argon2 python3-cryptography \
 && rm -rf /var/lib/apt/lists/*

# Chapter 6: PowerShell 7 from Microsoft's official release. Kali has
# no arm64 package, so we download the tarball and refuse to install
# it unless its SHA-256 matches the hash Microsoft published.
ARG PWSH_VERSION=7.7.1
ARG PWSH_SHA256_ARM64=e406d329edfec0a7c14b97acfce69c58365a4c709c8b682f1b4f71c0988d8ea1
ARG PWSH_SHA256_X64=a65a8c81e51dbc4d4f492c737b0a0c635444107748bfb470b04819932dde79eb
RUN set -e; \
    case "$(dpkg --print-architecture)" in \
      arm64) a=arm64; h=$PWSH_SHA256_ARM64 ;; \
      amd64) a=x64;   h=$PWSH_SHA256_X64 ;; \
      *) echo "no PowerShell build for this CPU" >&2; exit 1 ;; \
    esac; \
    f=powershell-$PWSH_VERSION-linux-$a.tar.gz; \
    u=https://github.com/PowerShell/PowerShell/releases/download; \
    curl -fsSLo /tmp/$f $u/v$PWSH_VERSION/$f; \
    echo "$h  /tmp/$f" | sha256sum -c -; \
    mkdir -p /opt/microsoft/powershell/7; \
    tar -xzf /tmp/$f -C /opt/microsoft/powershell/7; \
    chmod +x /opt/microsoft/powershell/7/pwsh; \
    ln -s /opt/microsoft/powershell/7/pwsh /usr/local/bin/pwsh; \
    rm /tmp/$f

# Chapters 8 to 11: engagement logging, password guessing and
# network discovery. A separate layer, so adding it doesn't rebuild
# the layers above.
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y \
      --no-install-recommends \
      tmux tree hydra ncat fping arp-scan masscan hping3 \
      nikto whatweb whois libimage-exiftool-perl \
      smbclient snmp ldap-utils \
 && rm -rf /var/lib/apt/lists/*

# Chapter 9: threat modeling as code. Graphviz draws pytm's diagrams.
# pytm lives in its own virtual environment; activate it with
# "source /opt/pytm/bin/activate" when you need it.
ARG PYTM_VERSION=1.4.1
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y \
      --no-install-recommends graphviz \
 && rm -rf /var/lib/apt/lists/* \
 && python3 -m venv /opt/pytm \
 && /opt/pytm/bin/pip install --no-cache-dir pytm==$PYTM_VERSION

# Chapter 10: secret scanners for code repositories, and unzip for
# looking inside Office documents.
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y \
      --no-install-recommends gitleaks trufflehog unzip \
 && rm -rf /var/lib/apt/lists/*

# Chapter 12: searchsploit and a local copy of the Exploit Database.
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y \
      --no-install-recommends exploitdb \
 && rm -rf /var/lib/apt/lists/*

# Chapter 13: Trivy (SBOMs, dependency and image scanning, CIS Docker
# checks), Bandit (static analysis for Python), Lynis (server
# hardening audit) and OWASP ZAP (dynamic web scanning).
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y \
      --no-install-recommends trivy bandit lynis zaproxy \
 && rm -rf /var/lib/apt/lists/*

# Chapter 15: Burp Suite Community Edition, ffuf and dirb's wordlists
# for content discovery, and a small virtual desktop (Xvfb, Fluxbox,
# x11vnc and noVNC) so that Burp's and ZAP's windows can be opened
# from a browser on the host. See scripts/ch15/desktop.sh.
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y \
      --no-install-recommends burpsuite ffuf dirb \
      xvfb fluxbox x11vnc novnc websockify \
 && rm -rf /var/lib/apt/lists/*

# Chapter 15: Firefox ESR, the browser a Kali desktop uses with Burp
# and ZAP. (Burp's own browser is built for x86-64 only.)
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y \
      --no-install-recommends firefox-esr \
 && rm -rf /var/lib/apt/lists/*

# Chapter 23: network testing. SNMP community checks, TFTP and telnet
# clients, IKE probing and an SSH configuration auditor.
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y \
      --no-install-recommends onesixtyone tftp-hpa telnet ike-scan \
      ssh-audit \
 && rm -rf /var/lib/apt/lists/*

# Chapter 25: Active Directory. Kerberos clients, Impacket, NetExec,
# Certipy, the BloodHound collector and Responder.
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y \
      --no-install-recommends krb5-user impacket-scripts netexec \
      certipy-ad bloodhound-ce-python responder \
 && rm -rf /var/lib/apt/lists/*

# Chapter 26: wireless. hostapd and wpa_supplicant are the access
# points and clients of the virtual lab, too.
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y \
      --no-install-recommends iw hostapd wpasupplicant aircrack-ng \
      bluez bluez-test-tools \
 && rm -rf /var/lib/apt/lists/*

# Chapter 27: email. GoPhish, a mail test tool and DKIM signing.
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y \
      --no-install-recommends gophish swaks python3-dkim \
 && rm -rf /var/lib/apt/lists/*

CMD ["sleep", "infinity"]
