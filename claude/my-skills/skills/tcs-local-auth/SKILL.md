---
name: tcs-local-auth
description: Run the TCS local Keycloak authentication flow (PKCE) against http://local-secured-middleware-only-keycloak:9090. Opens a browser tab for login, captures the OAuth callback, exchanges the code for tokens, prints the access token, and saves it to /tmp/tcs_local_access_token. Use this skill when the user says "authenticate locally", "get a local token", "run auth_client", "test the local auth flow", "login to local keycloak", or any variation of wanting to obtain a bearer token or test authentication against the local TCS stack. Also handles logout when the user says "logout", "invalidate token", or "end session".
---

## What this does

The script has two independent modes:

**Auth mode** (default): opens a browser login page, captures the OAuth callback, exchanges the code for tokens, prints the access token, and saves both tokens to `/tmp/tcs_local_access_token` and `/tmp/tcs_local_refresh_token`.

**Logout mode** (`--logout`): reads the saved refresh token, calls the Keycloak logout endpoint, and deletes both token files.

## Bundled script

The script lives at `scripts/auth_client.py` inside this skill directory. Use its absolute path when running it — do not rely on the TCS backend project copy.

## Prerequisites

- Local TCS stack must be running (Keycloak on port 9090)
- `local-secured-middleware-only-keycloak` must resolve to 127.0.0.1 (add to `/etc/hosts` if needed)
- Python 3 must be available

## Instructions

### Login flow

#### Step 1 — Check the stack is reachable

```bash
curl -s -o /dev/null -w "%{http_code}" http://local-secured-middleware-only-keycloak:9090/realms/tinubu-users/.well-known/openid-configuration
```

If the response is not `200`, warn the user: "Keycloak does not appear to be running at `local-secured-middleware-only-keycloak:9090`. Make sure your local stack is up and that the hostname resolves."

#### Step 2 — Run the auth client

```bash
python3 <skill-dir>/scripts/auth_client.py
```

#### Step 3 — Report back

After the script exits, tell the user:
- Whether the login and token exchange succeeded
- The access token so they can copy it for other requests
- That the token is saved to `/tmp/tcs_local_access_token`

### Logout flow

Run this when the user explicitly asks to logout **or** at the end of the session (session close):

```bash
python3 <skill-dir>/scripts/auth_client.py --logout
```

This logs out of Keycloak and removes both `/tmp/tcs_local_access_token` and `/tmp/tcs_local_refresh_token`.
