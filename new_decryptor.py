import base64
import json
import sys
from pathlib import Path

import javaobj  # Make sure javaobj-py3 is installed


def to_jsonable(value):
    """Recursively convert javaobj structures into JSON serializable data."""
    if value is None or isinstance(value, (bool, int, float, str)):
        return value

    if isinstance(value, (bytes, bytearray)):
        return base64.b64encode(value).decode("ascii")

    if isinstance(value, (list, tuple, set)):
        return [to_jsonable(v) for v in value]

    if isinstance(value, dict):
        return {str(k): to_jsonable(v) for k, v in value.items()}

    # javaobj JavaObject instances expose fields in __dict__; keep them readable.
    if hasattr(value, "__dict__"):
        return {str(k): to_jsonable(v) for k, v in value.__dict__.items() if not k.startswith("_")}

    return str(value)


def main():
    url = "/home/anik/PycharmProjects/bin_decryptor/new_bin.bin"
    # Define the path to the binary file here
    bin_path = Path(url)

    if not bin_path.is_file():
        sys.stderr.write(f"File not found: {bin_path}\n")
        sys.exit(1)

    with bin_path.open("rb") as fh:
        # Deserialize the binary content using javaobj
        deserialized = javaobj.loads(fh.read())

    json_ready = to_jsonable(deserialized)
    output_path = bin_path.with_suffix(".json")
    output_path.write_text(json.dumps(json_ready, indent=2), encoding="utf-8")

    print(f"Wrote JSON to {output_path}")


if __name__ == "__main__":
    main()
