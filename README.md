# google-authenticator-to-keypass
A small python script that extracts a **TOTP secret key** from a **Google Authenticator migration QR code**
(`otpauth-migration://offline?...`) and prints it in a format that can be pasted directly into **KeyPass XC**

The script assumes the QR code contains **excatly one OTP seed**.

---

## Security notes
- **NEVER share your TOTP secret keys or TOTP codes with anyone** unless you know exactly what you're doing.
- Delete the QR image after successful import
- Revoke old 2FA tokens if a QR or token is exposed

---

## Features
- Reads a QR code from an image file
- Decodes Google Authenticator's migration protobuf format
- Extracts the Base32 secret key
- Prints KeePassXC-compatible TOTP parametrs

---

## Requirements
- Python 3
- Dependencies:
```bash
pip install opencv-python protobuf
```

## Usage
`python ga_migration_qr_to_keepass.py <image_path>`

## Example
`python ga_migration_qr_to_keepass.py ga_qr.png`

## Output
```
Secret (paste into KeePassXC):
JBXXXXXXXXXXXXXXX

Details:
Name:      GitHub:me@example.com
Issuer:    GitHub
Algorithm: SHA-1
Digits:    6
Period:    30
```

# Assumptions
- The QR code must follow `otpauth-migration://offline?data=...` pattern
