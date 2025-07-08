import pathlib
import sys

# lets `python examples/example.py` run from a fresh clone, no install needed
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from ai_meta import scan_image_metadata

data = open("examples/sample.png", "rb").read()
result = scan_image_metadata(data)
print(result)
