"""Refresh server.properties from the latest Bedrock Dedicated Server release.

Prints the Bedrock Dedicated Server version the file now comes from.
"""

import hashlib
import io
import json
import re
import sys
import urllib.request
import zipfile
from pathlib import Path

INDEX_URL = "https://raw.githubusercontent.com/EndstoneMC/bedrock-server-data/v2"
USER_AGENT = "EndstoneMC-pterodactyl"
OVERRIDES = {
    "server-name": "Endstone Server",
    "allow-list": "false",
}
PROPERTIES_PATH = Path(__file__).parent / "server.properties"


def fetch(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=300) as response:
        return response.read()


def main() -> int:
    version = json.loads(fetch(f"{INDEX_URL}/versions.json"))["release"]["latest"]
    metadata = json.loads(fetch(f"{INDEX_URL}/release/{version}/metadata.json"))
    if metadata["version"] != version:
        sys.exit(f"metadata for {version} describes {metadata['version']}")

    binary = metadata["binary"]["linux"]
    archive = fetch(binary["url"])
    if hashlib.sha256(archive).hexdigest() != binary["sha256"]:
        sys.exit(f"sha256 mismatch for {binary['url']}")

    with zipfile.ZipFile(io.BytesIO(archive)) as zf:
        text = zf.read("server.properties").decode("utf-8")

    for key, value in OVERRIDES.items():
        text, count = re.subn(rf"(?m)^{re.escape(key)}=[^\r\n]*", f"{key}={value}", text)
        if count != 1:
            sys.exit(f"expected one {key} in server.properties, found {count}")

    PROPERTIES_PATH.write_text(text, encoding="utf-8", newline="")
    print(version)
    return 0


if __name__ == "__main__":
    sys.exit(main())
