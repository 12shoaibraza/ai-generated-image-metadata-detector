# AI-generated image metadata scanner (C2PA, PNG text, IPTC)

The cheap first check for AI-generated images: does the file itself say it was generated?

## Getting started

Needs Python 3.8 or newer and nothing else. From the repository folder:

```bash
cd ai-generated-image-metadata-detector
python -m unittest discover -s tests
```

## Usage

```python
from ai_meta import scan_image_metadata

data = open("examples/sample.png", "rb").read()
result = scan_image_metadata(data)
print(result)
```

Result:

```json
{
  "format": "png",
  "signals": [
    {
      "kind": "sd-parameters",
      "detail": "Stable Diffusion parameter block in PNG text 'parameters'"
    }
  ],
  "likely_generated": true,
  "content_credentials": false
}
```

The sample file in `examples/` is a small synthetic fixture generated for the tests, not a real document.

Or from the command line:

```bash
python -m ai_meta examples/sample.png
```

## API

- `scan_image_metadata(data)`

## The rules it applies

- Walks the PNG chunks (tEXt, iTXt and C2PA containers) or the JPEG segments (APPn, comments, XMP) without decoding any pixels.
- Looks for known generator names, Stable Diffusion parameter blocks, ComfyUI workflow JSON, the IPTC digital source type values and the presence of a C2PA / JUMBF manifest.
- Reports each trace as a signal with its kind and detail, and a simple `likely_generated` flag for the strong ones.
- Content Credentials are reported separately: a manifest shows who signed the file and what tools touched it, and it is not by itself evidence that the image is generated.

## Limits

- Absence proves nothing. Re-encoding, screenshots and most social networks remove metadata, so a clean file may still be synthetic.
- Presence is not proof either, since metadata can be copied onto any image.
- This reads metadata only. It does not verify C2PA signatures, and it does not analyse the pixels. Use a deepfake detection model for that.

## Tests

`python -m unittest discover -s tests` runs the test suite. Every case is a small input and the output it must produce, kept in `tests/cases.json`.

## Next step

Metadata is the shallow end of deepfake detection. FaceOnLive's deepfake detection SDK analyses the image content itself, which is what remains when the metadata is gone.

[FaceOnLive](https://faceonlive.com) · [GitHub](https://github.com/FaceOnLive)

## License

MIT, see [LICENSE](LICENSE).
