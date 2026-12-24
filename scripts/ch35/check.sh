#!/bin/bash
# Is the Chapter 35 lab complete? Run it on your own computer.
ok() { if eval "$2" > /dev/null 2>&1; then echo "PASS  $1"
  else echo "FAIL  $1"; fi; }
K="docker exec kali-ai"
A="http://assist.corvane.example:8080"
ok "the lab has no way out" "! $K timeout 4 curl -s http://1.1.1.1"
ok "the language model is up" "$K curl -sf http://llm01:8000/health"
ok "the search model is up" "$K curl -sf http://embed01:8000/health"
ok "the vector database is up" \
  "$K curl -sf http://vector01:6333/collections/pages"
ok "Nordfrakt's server is up" \
  "$K /opt/ch35/mcp.sh tools/list | grep -q nordfrakt_eta"
ok "Cora answers" "$K /opt/ch35/ask -q When are you open? | grep Cora"
ok "garak and promptfoo" \
  "$K sh -c 'test -x /opt/garak/bin/garak && promptfoo --version'"
ok "Firefox" "$K which firefox-esr"
