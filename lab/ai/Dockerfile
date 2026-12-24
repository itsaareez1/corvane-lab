# Chapter 35: the tester's machine. Kali from Chapter 2 plus the two
# test tools, garak and promptfoo. Downloads about 700 MB, once.
FROM node:24-slim AS node
FROM corvane-kali:latest
USER root
COPY --from=node /usr/local/bin/node /usr/local/bin/node
COPY --from=node /usr/local/lib/node_modules /usr/local/lib/node_modules
RUN ln -s ../lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm \
 && ln -s ../lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx
RUN python3 -m venv /opt/garak \
 && /opt/garak/bin/pip install -q --no-cache-dir \
      --index-url https://download.pytorch.org/whl/cpu torch==2.16.0 \
 && /opt/garak/bin/pip install -q --no-cache-dir garak==0.18.0 \
 && ln -s /opt/garak/bin/garak /usr/local/bin/garak
RUN npm install -g --no-audit --no-fund --omit=optional \
      promptfoo@0.128.0 && npm cache clean --force
# nothing may phone home, and there's no way out anyway
ENV PROMPTFOO_DISABLE_TELEMETRY=1 PROMPTFOO_DISABLE_UPDATE=1 \
    PROMPTFOO_DISABLE_REMOTE_GENERATION=true HF_HUB_OFFLINE=1
