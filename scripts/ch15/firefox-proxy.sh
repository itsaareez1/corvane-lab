#!/usr/bin/env bash
# Open Firefox ESR on Kali's virtual desktop with a profile of its own
# that sends every request through Burp Suite (127.0.0.1:8080) or ZAP
# (127.0.0.1:8090), and trusts that tool's certificate authority.
#   ./firefox-proxy.sh burp [URL]     ./firefox-proxy.sh zap [URL]
# It does in one go what section 15.3 shows by hand. Start Burp or
# ZAP first. LAB ONLY: these profiles trust an interception CA, so
# never use them for anything but the lab.
set -eu
tool=${1:?usage: $0 burp|zap [URL]}
url=${2:-https://portal.corvane.example/}
dir=/root/ch15
export DISPLAY=:1
case $tool in
  burp) port=8080
        curl -sf -x http://127.0.0.1:8080 http://burp/cert \
            -o $dir/burp-ca.der ;;
  zap)  port=8090
        [ -s $dir/zap-ca.cer ] || { echo "export ZAP's CA first" >&2
                                    exit 1; } ;;
  *)    echo "usage: $0 burp|zap [URL]" >&2; exit 1 ;;
esac

# Firefox doesn't use Kali's certificate store, so install the CAs
# with an enterprise policy, which every profile on this machine reads.
certs=$(ls $dir/burp-ca.der $dir/zap-ca.cer 2>/dev/null |
        sed 's/.*/"&"/' | paste -sd, -)
mkdir -p /usr/share/firefox-esr/distribution
cat > /usr/share/firefox-esr/distribution/policies.json <<EOF
{"policies": {"Certificates": {"Install": [$certs]},
  "DisableTelemetry": true, "DisableFirefoxStudies": true,
  "DontCheckDefaultBrowser": true, "NoDefaultBookmarks": true,
  "OverrideFirstRunPage": "", "OverridePostUpdatePage": ""}}
EOF

# The profile: the proxy, and Firefox's own background requests
# turned off so they don't fill the proxy's history.
prof=$dir/ff-$tool
mkdir -p "$prof"
cat > "$prof/user.js" <<EOF
user_pref("network.proxy.type", 1);
user_pref("network.proxy.http", "127.0.0.1");
user_pref("network.proxy.http_port", $port);
user_pref("network.proxy.ssl", "127.0.0.1");
user_pref("network.proxy.ssl_port", $port);
user_pref("network.proxy.share_proxy_settings", true);
user_pref("network.http.http3.enable", false);
user_pref("network.captive-portal-service.enabled", false);
user_pref("network.connectivity-service.enabled", false);
user_pref("browser.safebrowsing.malware.enabled", false);
user_pref("browser.safebrowsing.phishing.enabled", false);
user_pref("browser.safebrowsing.downloads.enabled", false);
user_pref("browser.newtabpage.enabled", false);
user_pref("browser.startup.homepage", "about:blank");
user_pref("browser.aboutwelcome.enabled", false);
user_pref("browser.region.update.enabled", false);
user_pref("browser.search.update", false);
user_pref("app.update.enabled", false);
user_pref("extensions.update.enabled", false);
user_pref("extensions.getAddons.cache.enabled", false);
user_pref("services.settings.server", "http://127.0.0.1:9/");
user_pref("network.dns.disablePrefetch", true);
user_pref("network.prefetch-next", false);
user_pref("datareporting.policy.dataSubmissionEnabled", false);
user_pref("browser.tabs.firefox-view", false);
user_pref("sidebar.revamp", false);
user_pref("browser.sessionstore.resume_from_crash", false);
EOF
nohup firefox-esr --no-remote --profile "$prof" "$url" \
    >/tmp/firefox-$tool.log 2>&1 &
echo "Firefox ($tool profile) started: $url"
