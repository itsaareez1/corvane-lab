# Corvane Partner API examples

Sample code for carriers and customers using the Corvane Partner
API. Ask your Corvane contact for an API key, then:

    export PARTNER_API_KEY=cvk_test_<your sandbox key>
    python3 python/track_shipment.py CV-1042-7781

Keys starting cvk_test_ work against the sandbox only.

Rate limits: 600 requests a minute per key. Over the limit you get
HTTP 429 with a Retry-After header.
