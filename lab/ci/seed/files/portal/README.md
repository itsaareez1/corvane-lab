# Corvane customer portal

The customer portal (portal.corvane.example) and the Partner API
(api.corvane.example). Python 3 and Flask, on Amazon ECS.

- `app/portal.py`: the portal
- `app/partnerapi.py`: the Partner API (v1 and v2, GraphQL)
- `deploy/deploy.sh`: builds the image and updates the ECS services
- `.github/workflows/ci.yml`: tests and releases

Questions: Priya Nandakumar.
