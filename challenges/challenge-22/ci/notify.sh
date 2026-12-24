#!/bin/sh
# notify.sh MESSAGE: Harbourlight's notifier, shared by the workflows.
# In the real projects it posts MESSAGE to the team's chat with
# NOTIFY_TOKEN. Here it only says what it would send.
printf 'notify: %s (token: %s characters)\n' "$1" "${#NOTIFY_TOKEN}"
