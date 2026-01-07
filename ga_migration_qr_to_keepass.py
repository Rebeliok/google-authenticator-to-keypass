import sys
import cv2
import base64
from urllib.parse import urlparse, parse_qs
from google.protobuf.internal.decoder import _DecodeVarint
from google.protobuf.internal.encoder import _EncodeVarint

def parse_migration_payload(data):
    #minimal protobuf parser for Google Auth migration payload
    pos = 0
    payload = {}

    while pos < len(data):
        tag, pos = _DecodeVarint(data, pos)
        field = tag >> 3
        wire = tag & 0x7

        if wire == 2:  # length-delimited
            length, pos = _DecodeVarint(data, pos)
            value = data[pos:pos+length]
            pos += length
            payload.setdefault(field, []).append(value)
        elif wire == 0:  # varint
            value, pos = _DecodeVarint(data, pos)
            payload.setdefault(field, []).append(value)
        else:
            raise ValueError("Unsupported protobuf wire type")

    return payload


def extract_secret_from_image(image_path):
    image = cv2.imread(image_path)
    if image is None:
        sys.exit("Could not read image")

    detector = cv2.QRCodeDetector()
    data, _, _ = detector.detectAndDecode(image)

    if not data.startswith("otpauth-migration://"):
        sys.exit("Not a Google Authenticator migration QR")

    parsed = urlparse(data)
    b64 = parse_qs(parsed.query)["data"][0]
    raw = base64.b64decode(b64)

    payload = parse_migration_payload(raw)

    otp = parse_migration_payload(payload[1][0])

    secret = base64.b32encode(otp[1][0]).decode().rstrip("=")
    name = otp.get(2, [b""])[0].decode()
    issuer = otp.get(3, [b""])[0].decode()
    algorithm = otp.get(4, [1])[0]  # 1 = SHA1
    digits = otp.get(5, [6])[0]
    period = otp.get(6, [30])[0]

    print("Secret (paste into KeePassXC):")
    print(secret)
    print("\nDetails:")
    print(f"Name:      {name}")
    print(f"Issuer:    {issuer}")
    print("Algorithm: SHA-1")
    print(f"Digits:    {digits}")
    print(f"Period:    {period}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python ga_migration_qr_to_keepass.py <image_path>")
        sys.exit(1)

    extract_secret_from_image(sys.argv[1])
