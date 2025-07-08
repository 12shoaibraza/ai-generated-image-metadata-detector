"""Scan PNG / JPEG metadata for traces of AI image generation. Reads metadata only, no pixels."""
import re
import struct

__all__ = ["scan_image_metadata"]

_KEYWORDS = ["stable diffusion", "midjourney", "dall-e", "dall·e", "adobe firefly", "comfyui", "automatic1111", "novelai",
             "leonardo.ai", "dreamstudio", "invokeai", "fooocus", "imagen", "flux.1"]
_SOURCE_TYPES = ["compositeWithTrainedAlgorithmicMedia", "trainedAlgorithmicMedia", "algorithmicMedia"]


def _s(b):
    return bytes(b).decode("latin1")


def _scan_text(label, text, signals):
    low = text.lower()
    for kw in _KEYWORDS:
        if kw in low:
            signals.append({"kind": "generator-keyword", "detail": "%s in %s" % (kw, label)})
    if "steps:" in low and "sampler" in low:
        signals.append({"kind": "sd-parameters", "detail": "Stable Diffusion parameter block in %s" % label})
    if "class_type" in low or '"nodes"' in low:
        signals.append({"kind": "comfyui-workflow", "detail": "workflow JSON in %s" % label})
    for st in _SOURCE_TYPES:
        if st in text:
            signals.append({"kind": "iptc-digital-source-type", "detail": st})
            break


def _png(data, signals):
    pos = 8
    while pos + 8 <= len(data):
        length, ctype = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + length]
        name = _s(ctype)
        if name in ("caBX",) or b"c2pa" in body[:64] or b"jumb" in body[:16]:
            signals.append({"kind": "c2pa-manifest", "detail": "%s chunk" % name})
        if name == "tEXt" and b"\x00" in body:
            key, _, val = body.partition(b"\x00")
            _scan_text("PNG text '%s'" % _s(key), _s(val) + " " + _s(key), signals)
        elif name == "iTXt" and b"\x00" in body:
            key, _, rest = body.partition(b"\x00")
            _scan_text("PNG text '%s'" % _s(key), body.decode("utf8", "replace"), signals)
        if name == "IEND":
            break
        pos += 12 + length


def _jpeg(data, signals):
    pos = 2
    while pos + 4 <= len(data) and data[pos] == 0xFF:
        marker = data[pos + 1]
        if marker in (0xD9, 0xDA):
            break
        length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        seg = data[pos + 4:pos + 2 + length]
        if marker == 0xEB and (b"jumb" in seg[:32] or b"c2pa" in seg[:200]):
            signals.append({"kind": "c2pa-manifest", "detail": "JUMBF segment (APP11)"})
        elif marker in (0xE1, 0xE0, 0xED, 0xFE):
            _scan_text("JPEG segment 0xFF%02X" % marker, _s(seg), signals)
        pos += 2 + length


def scan_image_metadata(data):
    data = bytes(data)
    signals = []
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        fmt = "png"
        _png(data, signals)
    elif data[:2] == b"\xff\xd8":
        fmt = "jpeg"
        _jpeg(data, signals)
    else:
        return {"format": "unknown", "signals": [], "likely_generated": False, "content_credentials": False}
    seen, unique = set(), []
    for s in signals:
        k = (s["kind"], s["detail"])
        if k not in seen:
            seen.add(k)
            unique.append(s)
    credentials = any(s["kind"] == "c2pa-manifest" for s in unique)
    strong = any(s["kind"] != "c2pa-manifest" for s in unique)
    return {"format": fmt, "signals": unique, "likely_generated": strong, "content_credentials": credentials}
