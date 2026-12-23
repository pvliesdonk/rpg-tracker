# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""An OpenID Connect provider in memory, reached through an httpx2 transport.

It answers what a confidential client's code flow asks of a provider:
discovery, the key set, the token endpoint (checking the client's secret,
the code, the redirect URI and the PKCE verifier) and userinfo. A test plays
the browser: it reads the authorization redirect the notebook sends and
calls ``authorize`` with its query to get a code, as the provider's login
page would after the user logged in.

There is no real provider to run a contract suite against in a small test;
what keeps the fake honest is Authlib's own client, which checks every
answer it gives. Settings a test may change are attributes.
"""

import base64
import hashlib
import secrets
import time
from typing import Any, Final
from urllib.parse import parse_qs, quote

import httpx2
from joserfc import jwt
from joserfc.jwk import RSAKey

ISSUER: Final = "https://login.example.org"
CLIENT_ID: Final = "whatshisname"
CLIENT_SECRET: Final = "a+client/secret%"  # noqa: S105 -- made up, with characters a client must URL-encode

_KEY: RSAKey | None = None


def _key() -> RSAKey:
    """One signing key for every fake, made on first use (RSA keys are slow to make)."""
    global _KEY  # noqa: PLW0603 -- a cache of one slow-to-make key, shared by every test
    if _KEY is None:
        _KEY = RSAKey.generate_key(2048, parameters={"kid": "fake", "use": "sig", "alg": "RS256"})
    return _KEY


class FakeOidcProvider:
    """The provider. ``transport`` is what the notebook's client reaches it through.

    Attributes:
        userinfo: What the userinfo endpoint answers, ``sub`` included.
        sign_userinfo: Whether it answers a signed JWT, with ``iss`` and
            ``aud`` added, or plain JSON.
        id_token_claims: Claims put over the ID token's own, to make it wrong.
        send_id_token: Whether the token answer has an ID token at all.
        reachable: Whether any endpoint answers, or the connection fails.
        discovery: Entries put over the discovery document's own; ``None``
            as a value leaves the entry out.
        readable: Whether the discovery document is JSON, or an HTML page.
        requests: The path of every request the notebook sent, in order.
    """

    def __init__(self, subject: str = "a1b2-c3d4", name: str | None = "Alice") -> None:
        """Start with one user, logged in at the provider.

        Args:
            subject: The user's subject.
            name: Their ``name`` claim; ``None`` leaves it out.
        """
        self.userinfo: dict[str, Any] = {"sub": subject, "preferred_username": "alice"}
        if name is not None:
            self.userinfo["name"] = name
        self.sign_userinfo = False
        self.id_token_claims: dict[str, Any] = {}
        self.send_id_token = True
        self.reachable = True
        self.discovery: dict[str, Any] = {}
        self.readable = True
        self.requests: list[str] = []
        self._codes: dict[str, dict[str, str]] = {}
        self._access_tokens: set[str] = set()
        self.transport = httpx2.MockTransport(self._handle)

    def authorize(self, query: dict[str, str]) -> str:
        """Do what the login page does once the user logged in: issue a code.

        Args:
            query: The authorization request's query parameters.

        Returns:
            The code, for the redirect back.
        """
        assert query["response_type"] == "code"
        assert query["client_id"] == CLIENT_ID
        assert query["code_challenge_method"] == "S256"
        assert "openid" in query["scope"].split()
        code = secrets.token_urlsafe(16)
        self._codes[code] = query
        return code

    def _handle(self, request: httpx2.Request) -> httpx2.Response:
        """Answer one request to the provider."""
        self.requests.append(request.url.path)
        if not self.reachable:
            message = "the provider is down"
            raise httpx2.ConnectError(message, request=request)
        routes = {
            "/.well-known/openid-configuration": self._discovery,
            "/jwks.json": self._jwks,
            "/api/oidc/token": self._token,
            "/api/oidc/userinfo": self._userinfo,
        }
        return routes[request.url.path](request)

    def _discovery(self, _request: httpx2.Request) -> httpx2.Response:
        if not self.readable:
            return httpx2.Response(200, text="<html>A login page</html>")
        document = {
            "issuer": ISSUER,
            "authorization_endpoint": f"{ISSUER}/api/oidc/authorization",
            "token_endpoint": f"{ISSUER}/api/oidc/token",
            "userinfo_endpoint": f"{ISSUER}/api/oidc/userinfo",
            "jwks_uri": f"{ISSUER}/jwks.json",
            "id_token_signing_alg_values_supported": ["RS256"],
            "code_challenge_methods_supported": ["S256"],
        }
        document.update(self.discovery)
        return httpx2.Response(
            200, json={key: value for key, value in document.items() if value is not None}
        )

    def _jwks(self, _request: httpx2.Request) -> httpx2.Response:
        return httpx2.Response(200, json={"keys": [_key().as_dict(private=False)]})

    def _token(self, request: httpx2.Request) -> httpx2.Response:
        # RFC 6749 §2.3.1: the id and the secret come URL-encoded.
        credentials = f"{quote(CLIENT_ID, safe='')}:{quote(CLIENT_SECRET, safe='')}"
        expected = base64.b64encode(credentials.encode()).decode()
        if request.headers.get("authorization") != f"Basic {expected}":
            return httpx2.Response(401, json={"error": "invalid_client"})
        form = {key: values[0] for key, values in parse_qs(request.content.decode()).items()}
        query = self._codes.pop(form.get("code", ""), None)
        if query is None or form.get("redirect_uri") != query["redirect_uri"]:
            return httpx2.Response(400, json={"error": "invalid_grant"})
        digest = hashlib.sha256(form.get("code_verifier", "").encode()).digest()
        if base64.urlsafe_b64encode(digest).rstrip(b"=").decode() != query["code_challenge"]:
            return httpx2.Response(400, json={"error": "invalid_grant"})
        access_token = secrets.token_urlsafe(16)
        self._access_tokens.add(access_token)
        answer: dict[str, Any] = {
            "access_token": access_token,
            "token_type": "Bearer",
            "expires_in": 3600,
        }
        if self.send_id_token:
            answer["id_token"] = self._id_token(query["nonce"])
        return httpx2.Response(200, json=answer)

    def _id_token(self, nonce: str) -> str:
        now = int(time.time())
        claims = {
            "iss": ISSUER,
            "sub": self.userinfo["sub"],
            "aud": CLIENT_ID,
            "iat": now,
            "exp": now + 3600,
            "nonce": nonce,
        }
        claims.update(self.id_token_claims)
        return jwt.encode({"alg": "RS256", "kid": "fake"}, claims, _key())

    def _userinfo(self, request: httpx2.Request) -> httpx2.Response:
        token = request.headers.get("authorization", "").removeprefix("Bearer ")
        if token not in self._access_tokens:
            return httpx2.Response(401, json={"error": "invalid_token"})
        if not self.sign_userinfo:
            return httpx2.Response(200, json=self.userinfo)
        claims = {"iss": ISSUER, "aud": CLIENT_ID, **self.userinfo}
        signed = jwt.encode({"alg": "RS256", "kid": "fake"}, claims, _key())
        return httpx2.Response(200, text=signed, headers={"content-type": "application/jwt"})
