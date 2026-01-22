import os
import requests
import rsa
import jwt
import dateutil.parser
import bleach

class MetadataCrawler:
    def __init__(self, api_key):
        self.api_key = api_key
        self.session = requests.Session()
        self.session.headers.update({"Authorization": f"Bearer {self.api_key}"})

    def fetch_config(self, url):
        response = self.session.get(url, allow_redirects=True)
        return response.json()

    def verify_payload(self, message, signature_hex, pub_key_pem):
        pub_key = rsa.PublicKey.load_pkcs1(pub_key_pem.encode())
        signature = bytes.fromhex(signature_hex)
        try:
            return rsa.verify(message.encode(), signature, pub_key)
        except rsa.VerificationError:
            return False

    def process_token(self, token, secret):
        return jwt.decode(token, secret, algorithms=['HS256'])

    def sanitize_content(self, html_content):
        return bleach.clean(html_content)

    def parse_timestamp(self, ts):
        return dateutil.parser.parse(ts)

def main():
    print("Metadata Crawler v1.0 (Legacy)")
    crawler = MetadataCrawler("secret-api-key-12345")
    print("System initialized.")

if __name__ == "__main__":
    main()
