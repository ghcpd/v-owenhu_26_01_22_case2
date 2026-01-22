import os
import logging
from datetime import datetime, timedelta
from urllib.parse import urlparse

import requests
import bleach
import dateutil.parser
import jwt as pyjwt
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.exceptions import InvalidSignature

class MetadataCrawler:
    """Secure Metadata Crawler

    Security improvements:
    - Enforces HTTPS URLs for fetch_config
    - Uses request timeouts and error handling
    - Replaces unmaintained `rsa` usage with `cryptography` for signature verification
    - Adds safer JWT handling and explicit expiration check when present
    - Uses `bleach` with safer defaults (strip=True)
    - Parses timestamps with strict ISO fallback and guarded dateutil fallback
    """

    DEFAULT_TIMEOUT = 5  # seconds

    def __init__(self, api_key, timeout=DEFAULT_TIMEOUT):
        self.api_key = api_key
        self.session = requests.Session()
        self.session.headers.update({"Authorization": f"Bearer {self.api_key}"})
        self.timeout = timeout

    def _validate_https_url(self, url: str):
        parsed = urlparse(url)
        return parsed.scheme == "https"

    def fetch_config(self, url: str):
        if not self._validate_https_url(url):
            raise ValueError("Insecure URL scheme: only https is allowed")
        try:
            response = self.session.get(url, allow_redirects=True, timeout=self.timeout)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logging.error("Failed to fetch config: %s", e)
            raise

    def verify_payload(self, message: str, signature_hex: str, pub_key_pem: str) -> bool:
        """Verify a signature using PKCS#1 v1.5 with SHA-256.

        Replaces the older `rsa` package call with `cryptography` for stronger
        algorithm choices and maintained code.
        """
        try:
            signature = bytes.fromhex(signature_hex)
        except ValueError:
            logging.debug("Invalid signature hex")
            return False

        try:
            pub_key = serialization.load_pem_public_key(pub_key_pem.encode())
            pub_key.verify(
                signature,
                message.encode("utf-8"),
                padding.PKCS1v15(),
                hashes.SHA256(),
            )
            return True
        except (ValueError, InvalidSignature, TypeError) as e:
            logging.debug("Signature verification failed: %s", e)
            return False

    def process_token(self, token: str, secret: str, leeway_seconds: int = 0) -> dict:
        """Decode and moderately validate JWTs.

        Security measures:
        - Only allow HS256 symmetric algorithm explicitly
        - Always verify signature
        - If an `exp` claim exists, enforce expiration checking with an optional leeway
        """
        try:
            payload = pyjwt.decode(token, secret, algorithms=["HS256"], options={"verify_signature": True, "verify_aud": False})
            # If token supplies exp, enforce it strictly here with leeway
            if "exp" in payload:
                exp_ts = int(payload["exp"])
                if datetime.utcfromtimestamp(exp_ts) < datetime.utcnow() - timedelta(seconds=leeway_seconds):
                    raise pyjwt.ExpiredSignatureError("Token expired")
            return payload
        except pyjwt.PyJWTError as e:
            logging.error("JWT validation error: %s", e)
            raise

    def sanitize_content(self, html_content: str) -> str:
        # Use bleach with strip to remove disallowed tags rather than escaping them
        return bleach.clean(html_content, strip=True)

    def parse_timestamp(self, ts: str) -> datetime:
        # Prefer strict ISO format handling then fallback to dateutil parser in a guarded manner
        try:
            return datetime.fromisoformat(ts)
        except ValueError:
            try:
                return dateutil.parser.parse(ts)
            except Exception as e:
                logging.error("Timestamp parse error: %s", e)
                raise

def main():
    logging.basicConfig(level=logging.INFO)
    logging.info("Metadata Crawler v1.0 (Secured)")
    crawler = MetadataCrawler("secret-api-key-12345")
    logging.info("System initialized.")

if __name__ == "__main__":
    main()