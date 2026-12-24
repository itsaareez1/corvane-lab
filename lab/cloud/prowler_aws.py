#!/opt/prowler/bin/python3
"""Start Prowler for AWS only.

Prowler loads the libraries of about twenty clouds when it starts, some
300 MB of them. The lab only audits AWS, so the image leaves the others
out, and this launcher puts an empty stand-in where each would be. For
real work, install Prowler the normal way: pip install prowler."""
import importlib.abc
import importlib.machinery
import re
import sys
import types

OTHERS = re.compile(
    r"(alibabacloud|huaweicloudsdk|google|kubernetes|azure|msgraph|oci|"
    r"okta|cloudflare|linode|openstack|keystoneauth|github|nhn|stackit|"
    r"scaleway|vercel|pymongo|shodan|kiota|msal|e2e|h2|dash|pandas|numpy|"
    r"microsoft)")


class AnyName(type):
    def __getattr__(cls, name):
        if name.startswith("__"):
            raise AttributeError(name)
        return AnyName(name, (Nothing,), {})


class Nothing(metaclass=AnyName):
    def __init__(self, *a, **k):
        pass


class Empty(types.ModuleType):
    __path__ = []

    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        return AnyName(name, (Nothing,), {})


class Finder(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    def find_spec(self, name, path=None, target=None):
        if OTHERS.match(name):
            return importlib.machinery.ModuleSpec(name, self,
                                                  is_package=True)

    def create_module(self, spec):
        return Empty(spec.name)

    def exec_module(self, module):
        pass


sys.meta_path.append(Finder())      # asked last, after the real libraries
sys.argv[0] = "prowler"
from prowler.__main__ import prowler  # noqa: E402

sys.exit(prowler())
