#!/usr/bin/env python3
import argparse
import base64
import hashlib
import http.server
import json
import secrets
import sys
import urllib.parse
import urllib.request
import webbrowser

KEYCLOAK_BASE = "http://local-secured-middleware-only-keycloak:9090"
REALM = "tinubu-users"
CLIENT_ID = "tcs-backend"
CLIENT_SECRET = "secret"
REDIRECT_URI = "http://localhost:9999/callback"
ACCESS_TOKEN_FILE = "/tmp/tcs_local_access_token"
REFRESH_TOKEN_FILE = "/tmp/tcs_local_refresh_token"

AUTH_URL = f"{KEYCLOAK_BASE}/realms/{REALM}/protocol/openid-connect/auth"
TOKEN_URL = f"{KEYCLOAK_BASE}/realms/{REALM}/protocol/openid-connect/token"
LOGOUT_URL = f"{KEYCLOAK_BASE}/realms/{REALM}/protocol/openid-connect/logout"


def pkce_pair():
    verifier = secrets.token_urlsafe(64)
    digest = hashlib.sha256(verifier.encode()).digest()
    challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode()
    return verifier, challenge


def wait_for_code(port: int) -> str:
    code_holder = {}

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            parsed = urllib.parse.urlparse(self.path)
            params = urllib.parse.parse_qs(parsed.query)
            if "code" in params:
                code_holder["code"] = params["code"][0]
                self.send_response(200)
                self.send_header("Content-Type", "text/html")
                self.end_headers()
                self.wfile.write(b"<html><body><h2>Login successful. You can close this tab.</h2></body></html>")
            else:
                self.send_response(400)
                self.end_headers()
                error = params.get("error_description", params.get("error", ["unknown"]))[0]
                code_holder["error"] = error

    server = http.server.HTTPServer(("localhost", port), Handler)
    while "code" not in code_holder and "error" not in code_holder:
        server.handle_request()
    server.server_close()

    if "error" in code_holder:
        print(f"Auth error: {code_holder['error']}", file=sys.stderr)
        sys.exit(1)
    return code_holder["code"]


def exchange_code(code: str, verifier: str) -> tuple[str, str]:
    data = urllib.parse.urlencode({
        "grant_type": "authorization_code",
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "code": code,
        "redirect_uri": REDIRECT_URI,
        "code_verifier": verifier,
    }).encode()

    req = urllib.request.Request(TOKEN_URL, data=data, method="POST")
    req.add_header("Content-Type", "application/x-www-form-urlencoded")

    try:
        with urllib.request.urlopen(req) as resp:
            payload = json.loads(resp.read())
            return payload["access_token"], payload["refresh_token"]
    except urllib.error.HTTPError as e:
        print(f"Token exchange failed ({e.code}): {e.read().decode()}", file=sys.stderr)
        sys.exit(1)


def logout_and_clean():
    import os
    try:
        with open(REFRESH_TOKEN_FILE) as f:
            refresh_token = f.read().strip()
    except FileNotFoundError:
        print("No refresh token found — already logged out?", file=sys.stderr)
        sys.exit(1)

    data = urllib.parse.urlencode({
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "refresh_token": refresh_token,
    }).encode()

    req = urllib.request.Request(LOGOUT_URL, data=data, method="POST")
    req.add_header("Content-Type", "application/x-www-form-urlencoded")

    try:
        with urllib.request.urlopen(req) as resp:
            print(f"Logged out (HTTP {resp.status})")
    except urllib.error.HTTPError as e:
        print(f"Logout failed ({e.code}): {e.read().decode()}", file=sys.stderr)
        sys.exit(1)

    for path in (ACCESS_TOKEN_FILE, REFRESH_TOKEN_FILE):
        try:
            os.remove(path)
        except FileNotFoundError:
            pass
    print("Token files removed.")


def save_tokens(access_token: str, refresh_token: str):
    with open(ACCESS_TOKEN_FILE, "w") as f:
        f.write(access_token)
    with open(REFRESH_TOKEN_FILE, "w") as f:
        f.write(refresh_token)
    print(f"Tokens saved to {ACCESS_TOKEN_FILE}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--logout", action="store_true", help="Logout from Keycloak and remove saved tokens")
    args = parser.parse_args()

    if args.logout:
        logout_and_clean()
        return

    verifier, challenge = pkce_pair()

    params = urllib.parse.urlencode({
        "response_type": "code",
        "client_id": CLIENT_ID,
        "redirect_uri": REDIRECT_URI,
        "scope": "openid",
        "code_challenge": challenge,
        "code_challenge_method": "S256",
    })
    login_url = f"{AUTH_URL}?{params}"

    print("Opening browser for login...")
    webbrowser.open(login_url)

    code = wait_for_code(9999)
    print("Code received, exchanging for token...")

    access_token, refresh_token = exchange_code(code, verifier)
    print(f"Access token:\n{access_token}\n")
    save_tokens(access_token, refresh_token)


if __name__ == "__main__":
    main()
