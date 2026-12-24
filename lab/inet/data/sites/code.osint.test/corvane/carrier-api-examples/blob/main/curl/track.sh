#!/bin/sh
curl -s -H "X-API-Key: $PARTNER_API_KEY" \
    "https://api.corvane.example/v1/shipments/$1"
