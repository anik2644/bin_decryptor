import argparse
import base64

from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
import binascii
import json
import sys
from pathlib import Path


def hex_to_bytes(hex_str: str) -> bytes:
    """Convert hex string to byte array (same as C# HexStringToByteArray)."""
    hex_str = hex_str.strip()
    if len(hex_str) % 2 != 0:
        raise ValueError("Hex string must have even length")
    return binascii.unhexlify(hex_str)


def decrypt_aes_cbc_pkcs7(cipher_bytes: bytes, key: bytes, iv: bytes) -> str:
    """Perform AES CBC decryption with PKCS7 padding."""
    cipher = AES.new(key, AES.MODE_CBC, iv)
    decrypted = cipher.decrypt(cipher_bytes)
    try:
        plaintext = unpad(decrypted, AES.block_size, style="pkcs7")
    except ValueError as e:
        print("❌ Padding error:", e)
        sys.exit(1)
    return plaintext.decode("utf-8")


def to_jsonable(value):
    """Recursively convert complex structures into JSON serializable data."""
    if value is None or isinstance(value, (bool, int, float, str)):
        return value

    if isinstance(value, (bytes, bytearray)):
        return base64.b64encode(value).decode("ascii")

    if isinstance(value, (list, tuple, set)):
        return [to_jsonable(v) for v in value]

    if isinstance(value, dict):
        # Convert undefined values to None (JSON null)
        return {str(k): to_jsonable(v) if v is not None else None for k, v in value.items()}

    # Handle nested objects (if any)
    if hasattr(value, "__dict__"):
        return {str(k): to_jsonable(v) for k, v in value.__dict__.items() if not k.startswith("_")}

    return str(value)


def main():
    url = "/home/anik/PycharmProjects/bin_decryptor/old_bin.bin"
    input_path = Path(url)  # Fixing to Path object
    if not input_path.exists():
        print(f"❌ File not found: {input_path}")
        sys.exit(1)

    # Same key and IV as in C# code
    hex_key = "dd8de506bd4a90418afe9372f01b979b6f0df2e8aae22ec90b09a0bc197dc80c"
    hex_iv = "4a6f8e2f8a0c5d3e4b6c8d9e0f1a2b3c"
    key = hex_to_bytes(hex_key)
    iv = hex_to_bytes(hex_iv)

    # Read encrypted bytes
    with open(input_path, "rb") as f:
        cipher_bytes = f.read()

    # Decrypt
    try:
        decrypted_json_str = decrypt_aes_cbc_pkcs7(cipher_bytes, key, iv)
    except Exception as e:
        print("❌ Decryption failed:", e)
        sys.exit(1)

    # Parse JSON for validation (optional but safer)
    try:
        json_obj = json.loads(decrypted_json_str)
    except json.JSONDecodeError as e:
        print("❌ Output is not valid JSON:", e)
        sys.exit(1)

    # Convert to a JSON serializable format
    json_ready = to_jsonable(json_obj)

    # Output file path
    output_path = "old_json.json"

    # Write decrypted and serialized JSON
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(json_ready, f, indent=2, ensure_ascii=False)

    print(f"✅ Decryption successful.\n📄 JSON written to: {output_path}")


if __name__ == "__main__":
    main()
