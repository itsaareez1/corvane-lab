# Chapter 21: the portal's release candidate 2.15.0-rc5 (Tuesday's
# Partner API fixes, 2.3.2) and, from the same image, the shop
# Corvane Supplies (ROLE shop: shop.py with shop_ws.py for live
# updates, after shop_migrate.py) and the payment provider's test
# mode stand-in, pay.lab.test (ROLE paylab). Built on the rc4 image;
# nothing new to download. LAB ONLY: deliberately vulnerable.
FROM corvane-portal:2.15-rc4
COPY app/portal.py app/partnerapi.py app/partner_migrate.py \
     app/openapi-v2.json app/shop.py app/shop_ws.py app/shop_migrate.py \
     app/paylab.py /srv/portal/
COPY entrypoint.sh /srv/portal-entrypoint.sh
