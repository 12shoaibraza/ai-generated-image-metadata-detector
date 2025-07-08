import base64
import json
import os
import unittest

from ai_meta import *  # noqa: F401,F403
import ai_meta as mod

HERE = os.path.dirname(os.path.abspath(__file__))


def dec(v):
    if isinstance(v, dict) and set(v) == {"b64"}:
        return base64.b64decode(v["b64"])
    if isinstance(v, list):
        return [dec(x) for x in v]
    if isinstance(v, dict):
        return {k: dec(x) for k, x in v.items()}
    return v


def same(a, b, path=""):
    if isinstance(b, float) or isinstance(a, float):
        if a is None or b is None or isinstance(a, bool) or isinstance(b, bool):
            return a == b, path
        return abs(a - b) <= 1e-6 * max(1.0, abs(b)), path
    if isinstance(b, dict):
        if not isinstance(a, dict):
            return False, path
        for k in b:
            if k not in a:
                return False, path + "." + k
            ok, p = same(a[k], b[k], path + "." + k)
            if not ok:
                return False, p
        return True, path
    if isinstance(b, list):
        if not isinstance(a, list) or len(a) != len(b):
            return False, path
        for i, (x, y) in enumerate(zip(a, b)):
            ok, p = same(x, y, f"{path}[{i}]")
            if not ok:
                return False, p
        return True, path
    return a == b, path


class Cases(unittest.TestCase):
    def test_cases(self):
        with open(os.path.join(HERE, "cases.json"), encoding="utf8") as fh:
            cases = json.load(fh)
        for i, c in enumerate(cases):
            fn = getattr(mod, c["fn"])
            args = [dec(a) for a in c.get("args", [])]
            kwargs = {k: dec(v) for k, v in c.get("kwargs", {}).items()}
            got = fn(*args, **kwargs)
            ok, where = same(got, c["expect"])
            self.assertTrue(ok, f"case {i} ({c['fn']}) differs at {where or '<root>'}: got {got!r}")


if __name__ == "__main__":
    unittest.main()
