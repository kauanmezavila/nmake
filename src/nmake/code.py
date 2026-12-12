import zlib
import lzma
import base64

def smart_encode(text: str):
    raw = text.encode("utf-8")

    candidates = {
        "base64": raw,
        "zlib": zlib.compress(raw, 9),
        "lzma": lzma.compress(raw, preset=9),
    }

    algorithm, compressed = min(
        candidates.items(),
        key=lambda item: len(item[1])
    )

    return {
        "algorithm": algorithm,
        "payload": f"{algorithm}$%${base64.b64encode(compressed).decode()}",
        "original_size": len(raw),
        "compressed_size": len(compressed),
    }


def smart_decode(data: str):
    payload = base64.b64decode(data.split("$%$")[1])

    if data.split("$%$")[0] == "zlib":
        payload = zlib.decompress(payload)

    elif data.split("$%$")[0] == "lzma":
        payload = lzma.decompress(payload)

    return payload.decode("utf-8")