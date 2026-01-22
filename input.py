import os
import requests
import jwt
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import serialization
from datetime import datetime
from urllib.parse import urlparse
import bleach
import logging

# Configure logging for security events
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MetadataCrawler:
    # Security: Define allowed URL schemes
    ALLOWED_SCHEMES = {'http', 'https'}
    # Security: Request timeout to prevent hanging
    REQUEST_TIMEOUT = 30
    
    def __init__(self, api_key):
        if not api_key or len(api_key) < 10:
            raise ValueError("API key must be provided and at least 10 characters long")
        self.api_key = api_key
        self.session = requests.Session()
        # Security: Add security headers
        self.session.headers.update({
            "Authorization": f"Bearer {self.api_key}",
            "User-Agent": "MetadataCrawler/2.0"
        })
        # Security: Set reasonable timeout for all requests
        self.session.timeout = self.REQUEST_TIMEOUT

    def _validate_url(self, url):
        """Security: Validate URL before making requests"""
        try:
            parsed = urlparse(url)
            if parsed.scheme not in self.ALLOWED_SCHEMES:
                raise ValueError(f"Invalid URL scheme. Allowed: {self.ALLOWED_SCHEMES}")
            if not parsed.netloc:
                raise ValueError("Invalid URL: missing hostname")
            return True
        except Exception as e:
            logger.error(f"URL validation failed: {e}")
            raise ValueError(f"Invalid URL: {e}")

    def fetch_config(self, url):
        """Security: Validate URL and add timeout"""
        self._validate_url(url)
        try:
            response = self.session.get(url, allow_redirects=True, timeout=self.REQUEST_TIMEOUT)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to fetch config: {e}")
            raise

    def verify_payload(self, message, signature_hex, pub_key_pem):
        """Security: Use cryptography library instead of deprecated rsa library"""
        try:
            # Load public key from PEM format
            public_key = serialization.load_pem_public_key(pub_key_pem.encode())
            # Convert hex signature to bytes
            signature = bytes.fromhex(signature_hex)
            # Verify using RSA-PSS padding with SHA256
            public_key.verify(
                signature,
                message.encode(),
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            return True
        except Exception as e:
            logger.warning(f"Signature verification failed: {e}")
            return False

    def process_token(self, token, secret):
        """Security: Explicit algorithm specification and error handling"""
        if not token or not isinstance(token, str):
            raise ValueError("Token must be a non-empty string")
        try:
            # Security: Explicitly specify algorithm to prevent algorithm confusion attacks
            decoded = jwt.decode(
                token, 
                secret, 
                algorithms=['HS256'],
                options={"verify_signature": True}
            )
            return decoded
        except jwt.InvalidTokenError as e:
            logger.error(f"Token validation failed: {e}")
            raise ValueError(f"Invalid token: {e}")

    def sanitize_content(self, html_content):
        """Security: Use bleach with restricted tag and attribute whitelist"""
        if not isinstance(html_content, str):
            raise ValueError("HTML content must be a string")
        # Security: Use explicit whitelist for tags and attributes
        allowed_tags = ['p', 'br', 'strong', 'em', 'u', 'a']
        allowed_attributes = {'a': ['href', 'title']}
        return bleach.clean(
            html_content,
            tags=allowed_tags,
            attributes=allowed_attributes,
            strip=True
        )

    def parse_timestamp(self, ts):
        """Security: Use strict ISO 8601 parsing instead of dateutil.parser.parse()"""
        if not isinstance(ts, str):
            raise ValueError("Timestamp must be a string")
        try:
            # Security: Use strict ISO 8601 format to prevent parsing attacks
            # Accept formats: YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS or YYYY-MM-DDTHH:MM:SSZ
            return datetime.fromisoformat(ts.replace('Z', '+00:00'))
        except ValueError as e:
            logger.error(f"Timestamp parsing failed: {e}")
            raise ValueError(f"Invalid timestamp format (expected ISO 8601): {e}")

def main():
    """Security: Read API key from environment variable instead of hardcoding"""
    print("Metadata Crawler v2.0 (Secure)")
    
    # Security: Get API key from environment variable
    api_key = os.getenv('METADATA_CRAWLER_API_KEY')
    if not api_key:
        logger.error("API key not provided via METADATA_CRAWLER_API_KEY environment variable")
        raise ValueError("API key must be provided via METADATA_CRAWLER_API_KEY environment variable")
    
    try:
        crawler = MetadataCrawler(api_key)
        print("System initialized securely.")
        logger.info("MetadataCrawler instance created successfully")
    except ValueError as e:
        logger.error(f"Failed to initialize crawler: {e}")
        raise

if __name__ == "__main__":
    main()