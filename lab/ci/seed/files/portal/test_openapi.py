"""The Partner API's code must ask for the scope its description
promises, on every route (after F51 in March 2027: the description
said admin, the code didn't check). Standard library only, so it runs
anywhere: it reads partnerapi.py, it doesn't import it."""
import ast
import json
import re
import unittest
from pathlib import Path

APP = Path(__file__).resolve().parent.parent / "app"
# Not in the v2 description, on purpose.
UNDOCUMENTED_OK = {
    "/", "/v2/health", "/v2/openapi.json",     # public, no data
    "/graphql",                                # has its own schema
    "/v1/", "/v1/customers/{}/shipments",      # v1 retires in June 2027
    "/v1/customers/{}/shipments/{}"}


def routes():
    tree = ast.parse((APP / "partnerapi.py").read_text())
    for fn in ast.walk(tree):
        if not isinstance(fn, ast.FunctionDef):
            continue
        route = scope = None
        for d in fn.decorator_list:
            if not isinstance(d, ast.Call):
                continue
            name = getattr(d.func, "attr", getattr(d.func, "id", ""))
            if name in ("get", "post", "patch", "put", "delete"):
                route = (name.upper(), d.args[0].value)
            elif name == "require":
                scope = d.args[0].value if d.args else ""
        if route:
            yield route[0], route[1], scope


def norm(path):
    return re.sub(r"<[^>]+>|\{[^}]+\}", "{}", path)


class SpecMatchesCode(unittest.TestCase):
    def setUp(self):
        spec = json.loads((APP / "openapi-v2.json").read_text())
        self.spec = {}
        for path, ops in spec["paths"].items():
            for method, op in ops.items():
                oauth = [sec["oauth2"] for sec in op.get("security", [])
                         if "oauth2" in sec]
                self.spec[(method.upper(), norm("/v2" + path))] = oauth

    def test_every_route_checks_the_documented_scope(self):
        for method, path, scope in routes():
            key = (method, norm(path))
            if not self.spec.get(key):     # not documented, or no token
                continue
            with self.subTest(route=f"{method} {path}"):
                self.assertIsNotNone(scope, "no @require at all")
                want = (self.spec[key][0] or [""])[0]
                self.assertEqual(scope, want)

    def test_every_route_is_documented(self):
        for method, path, scope in routes():
            if norm(path) in UNDOCUMENTED_OK:
                continue
            with self.subTest(route=f"{method} {path}"):
                self.assertIn((method, norm(path)), self.spec)


if __name__ == "__main__":
    unittest.main()
