# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT
"""Tests of the notebook's own login, through the application, against a fake provider.

The test plays the browser: it follows the notebook's redirect to the
provider by hand (``FakeOidcProvider.authorize``), then comes back to the
callback with the code, carrying the cookies the notebook set.
"""

import logging
from dataclasses import replace
from typing import TYPE_CHECKING
from urllib.parse import parse_qsl, urlsplit

import httpx2
import pytest

from tests.fakes.clock import FakeClock
from tests.fakes.oidc_provider import CLIENT_ID, CLIENT_SECRET, ISSUER, FakeOidcProvider
from whatshisname.api.app import CLIENT_DIR_VARIABLE, create_app
from whatshisname.api.forgery import REQUEST_HEADER
from whatshisname.api.login_sessions import LOGIN_SESSION_COOKIE
from whatshisname.api.oidc import CALLBACK_PATH, LOGIN_COOKIE, LOGIN_PATH, OidcLogin
from whatshisname.api.problems import NOT_LOGGED_IN

if TYPE_CHECKING:
    from collections.abc import AsyncIterator

pytestmark = [pytest.mark.small, pytest.mark.anyio]

PUBLIC_URL = "https://dnd.example.org"
NAVIGATION = {"sec-fetch-mode": "navigate", "accept": "text/html"}
FROM_PAGE = {REQUEST_HEADER: "whatshisname", "sec-fetch-site": "same-origin"}


class Browser:
    """A browser at the notebook, with the provider it logs in at."""

    def __init__(self, http: httpx2.AsyncClient, provider: FakeOidcProvider) -> None:
        """Keep the client the browser asks through, and the provider."""
        self.http = http
        self.provider = provider

    async def start(self) -> httpx2.Response:
        """Open the login, as a navigation."""
        return await self.http.get(LOGIN_PATH, headers=NAVIGATION)

    async def come_back(self, start: httpx2.Response, **change: str) -> httpx2.Response:
        """Log in at the provider and follow its redirect back to the callback.

        Args:
            start: The notebook's redirect to the provider.
            change: Query parameters of the redirect back to change.
        """
        location = urlsplit(start.headers["location"])
        assert f"{location.scheme}://{location.netloc}{location.path}" == (
            f"{ISSUER}/api/oidc/authorization"
        )
        query = dict(parse_qsl(location.query))
        assert query["redirect_uri"] == PUBLIC_URL + CALLBACK_PATH
        back = {"code": self.provider.authorize(query), "state": query["state"], **change}
        return await self.http.get(CALLBACK_PATH, params=back, headers=NAVIGATION)

    async def log_in(self) -> httpx2.Response:
        """The whole login."""
        return await self.come_back(await self.start())


def _login(provider: FakeOidcProvider, clock: FakeClock) -> OidcLogin:
    return OidcLogin(
        issuer=ISSUER,
        client_id=CLIENT_ID,
        client_secret=CLIENT_SECRET,
        public_url=PUBLIC_URL,
        transport=provider.transport,
        clock=clock,
    )


@pytest.fixture
def provider() -> FakeOidcProvider:
    """The login service, with Alice logged in there."""
    return FakeOidcProvider()


@pytest.fixture
def clock() -> FakeClock:
    """The clock the notebook's login sessions and loop guard read."""
    return FakeClock()


@pytest.fixture
async def browser(
    monkeypatch: pytest.MonkeyPatch, provider: FakeOidcProvider, clock: FakeClock
) -> AsyncIterator[Browser]:
    """A browser at a notebook that uses its own login, serving no client build."""
    monkeypatch.delenv(CLIENT_DIR_VARIABLE, raising=False)
    transport = httpx2.ASGITransport(app=create_app(_login(provider, clock)))
    async with httpx2.AsyncClient(transport=transport, base_url=PUBLIC_URL) as http:
        yield Browser(http, provider)


async def test_a_user_who_logs_in_is_recognised_by_name(browser: Browser) -> None:
    await browser.log_in()

    answer = await browser.http.get("/api/me")

    assert answer.status_code == 200
    assert answer.json() == {"name": "Alice"}


async def test_the_callback_moves_on_to_the_notebook_with_a_page_not_a_redirect(
    browser: Browser,
) -> None:
    answer = await browser.log_in()

    assert answer.status_code == 200
    assert f'<meta http-equiv="refresh" content="0; url={PUBLIC_URL}/">' in answer.text
    assert answer.headers["cache-control"] == "no-store"


async def test_the_login_session_cookie_is_strict_and_for_the_whole_host(browser: Browser) -> None:
    answer = await browser.log_in()

    cookie = next(
        value
        for value in answer.headers.get_list("set-cookie")
        if value.startswith(LOGIN_SESSION_COOKIE)
    )
    assert "SameSite=strict" in cookie
    assert "Path=/;" in cookie
    assert "Secure" in cookie
    assert "HttpOnly" in cookie
    assert "Domain" not in cookie


async def test_the_login_in_progress_has_its_own_lax_short_lived_cookie(browser: Browser) -> None:
    start = await browser.start()

    cookie = start.headers["set-cookie"]
    assert cookie.startswith(LOGIN_COOKIE + "=")
    assert "samesite=lax" in cookie.lower()
    assert "secure" in cookie.lower()
    assert "httponly" in cookie.lower()
    assert "path=/;" in cookie.lower()
    assert "domain" not in cookie.lower()
    assert "Max-Age=600" in cookie


async def test_the_login_asks_for_the_code_flow_with_pkce_and_a_nonce(browser: Browser) -> None:
    start = await browser.start()

    assert start.status_code == 302
    query = dict(parse_qsl(urlsplit(start.headers["location"]).query))
    assert query["code_challenge_method"] == "S256"
    assert query["scope"] == "openid profile"
    assert query["nonce"]
    assert query["state"]


async def test_each_login_begins_a_new_login_session(browser: Browser, clock: FakeClock) -> None:
    await browser.log_in()
    first = browser.http.cookies[LOGIN_SESSION_COOKIE]
    clock.advance(120)

    await browser.log_in()

    assert browser.http.cookies[LOGIN_SESSION_COOKIE] != first


async def test_the_name_falls_back_to_the_username(
    browser: Browser, provider: FakeOidcProvider
) -> None:
    del provider.userinfo["name"]
    await browser.log_in()

    assert (await browser.http.get("/api/me")).json() == {"name": "alice"}


async def test_the_name_falls_back_to_the_id_token_when_userinfo_has_none(
    browser: Browser, provider: FakeOidcProvider
) -> None:
    provider.userinfo = {"sub": provider.userinfo["sub"]}
    provider.id_token_claims = {"name": "Alice from the token"}
    await browser.log_in()

    assert (await browser.http.get("/api/me")).json() == {"name": "Alice from the token"}


@pytest.mark.parametrize(
    ("claims", "reason"),
    [
        ({"iss": "https://elsewhere.example.org"}, "issuer"),
        ({"aud": "another-client"}, "audience"),
        ({"aud": "another-client", "azp": CLIENT_ID}, "audience with our client as azp"),
        ({"nonce": "not-the-nonce"}, "nonce"),
        ({"exp": 1}, "expired"),
    ],
    ids=["issuer", "audience", "audience-with-azp", "nonce", "expired"],
)
async def test_a_wrong_id_token_logs_nobody_in(
    browser: Browser, provider: FakeOidcProvider, claims: dict[str, object], reason: str
) -> None:
    provider.id_token_claims = claims

    answer = await browser.log_in()

    assert answer.status_code == 400, reason
    assert "answer is invalid" in answer.text
    assert LOGIN_SESSION_COOKIE not in browser.http.cookies


async def test_an_answer_without_an_id_token_logs_nobody_in(
    browser: Browser, provider: FakeOidcProvider
) -> None:
    provider.send_id_token = False

    answer = await browser.log_in()

    assert answer.status_code == 400
    assert "no ID token" in answer.text


async def test_a_userinfo_for_someone_else_logs_nobody_in(
    browser: Browser, provider: FakeOidcProvider
) -> None:
    start = await browser.start()
    query = dict(parse_qsl(urlsplit(start.headers["location"]).query))
    code = provider.authorize(query)
    provider.userinfo = {"sub": "someone-else", "name": "Mallory"}
    provider.id_token_claims = {"sub": "a1b2-c3d4"}

    answer = await browser.http.get(CALLBACK_PATH, params={"code": code, "state": query["state"]})

    assert answer.status_code == 400
    assert "two different people" in answer.text


async def test_a_signed_userinfo_for_another_client_logs_nobody_in(
    browser: Browser, provider: FakeOidcProvider
) -> None:
    provider.sign_userinfo = True
    provider.userinfo["aud"] = "another-client"

    answer = await browser.log_in()

    assert answer.status_code == 400
    assert "answer is invalid" in answer.text
    assert LOGIN_SESSION_COOKIE not in browser.http.cookies


async def test_no_name_at_all_logs_nobody_in(browser: Browser, provider: FakeOidcProvider) -> None:
    provider.userinfo = {"sub": provider.userinfo["sub"]}

    answer = await browser.log_in()

    assert answer.status_code == 400
    assert "no name" in answer.text


async def test_a_state_that_matches_no_login_in_progress_logs_nobody_in(browser: Browser) -> None:
    answer = await browser.come_back(await browser.start(), state="forged")

    assert answer.status_code == 400
    assert "mismatching_state" in answer.text


async def test_a_refused_consent_says_so_and_offers_to_start_again(browser: Browser) -> None:
    start = await browser.start()
    state = dict(parse_qsl(urlsplit(start.headers["location"]).query))["state"]

    answer = await browser.http.get(
        CALLBACK_PATH, params={"error": "access_denied", "state": state}
    )

    assert answer.status_code == 400
    assert "access_denied" in answer.text
    assert f'href="{PUBLIC_URL}{LOGIN_PATH}"' in answer.text


async def test_an_unreachable_provider_at_the_start_says_so(
    browser: Browser, provider: FakeOidcProvider
) -> None:
    provider.reachable = False

    answer = await browser.start()

    assert answer.status_code == 502


async def test_an_unreachable_provider_at_the_return_says_so(
    browser: Browser, provider: FakeOidcProvider
) -> None:
    start = await browser.start()
    provider.reachable = False

    answer = await browser.come_back(start)

    assert answer.status_code == 502


async def test_a_new_login_right_after_one_stops_instead_of_going_round(
    browser: Browser, clock: FakeClock
) -> None:
    await browser.log_in()
    clock.advance(30)

    again = await browser.start()

    assert again.status_code == 409
    assert "did not keep" in again.text


async def test_after_the_loop_page_the_next_login_goes_ahead(
    browser: Browser, clock: FakeClock
) -> None:
    await browser.log_in()
    clock.advance(30)
    await browser.start()

    assert (await browser.start()).status_code == 302


async def test_a_new_login_a_minute_after_one_goes_ahead(
    browser: Browser, clock: FakeClock
) -> None:
    await browser.log_in()
    clock.advance(60)

    assert (await browser.start()).status_code == 302


async def test_a_navigation_without_a_login_session_is_sent_to_log_in(browser: Browser) -> None:
    answer = await browser.http.get("/", headers=NAVIGATION)

    assert answer.status_code == 303
    assert answer.headers["location"] == PUBLIC_URL + LOGIN_PATH
    assert answer.headers["cache-control"] == "no-store"


async def test_the_api_without_a_login_session_is_refused_never_redirected(
    browser: Browser,
) -> None:
    answer = await browser.http.get("/api/me", headers=NAVIGATION)

    assert answer.status_code == 401
    assert answer.json()["type"] == NOT_LOGGED_IN


async def test_a_login_session_past_its_idle_time_is_refused(
    browser: Browser, clock: FakeClock
) -> None:
    await browser.log_in()
    clock.advance(7 * 24 * 3600)

    assert (await browser.http.get("/api/me")).status_code == 401


async def test_the_login_routes_are_not_in_the_api_description(
    provider: FakeOidcProvider, clock: FakeClock
) -> None:
    paths = create_app(_login(provider, clock)).openapi()["paths"]

    assert LOGIN_PATH not in paths
    assert CALLBACK_PATH not in paths


async def test_the_redirect_uri_keeps_the_path_prefix(
    monkeypatch: pytest.MonkeyPatch, provider: FakeOidcProvider, clock: FakeClock
) -> None:
    monkeypatch.delenv(CLIENT_DIR_VARIABLE, raising=False)
    login = replace(_login(provider, clock), public_url=PUBLIC_URL + "/tracker")
    transport = httpx2.ASGITransport(app=create_app(login), root_path="/tracker")
    async with httpx2.AsyncClient(transport=transport, base_url=PUBLIC_URL) as http:
        start = await http.get("/tracker" + LOGIN_PATH, headers=NAVIGATION)

    query = dict(parse_qsl(urlsplit(start.headers["location"]).query))
    assert query["redirect_uri"] == PUBLIC_URL + "/tracker" + CALLBACK_PATH


async def test_a_discovery_document_without_the_configured_issuer_starts_no_login(
    browser: Browser, provider: FakeOidcProvider
) -> None:
    # The issuer is pinned to the setting, not taken from the discovery document.
    # Without the pin, Authlib accepts any issuer the document's address can be
    # built from, with or without a trailing slash.
    provider.discovery = {"issuer": ISSUER + "/"}

    answer = await browser.start()

    assert answer.status_code == 502
    assert "not the one this notebook is set up for" in answer.text


async def test_a_callback_used_twice_logs_in_only_once(browser: Browser) -> None:
    start = await browser.start()
    query = dict(parse_qsl(urlsplit(start.headers["location"]).query))
    back = {"code": browser.provider.authorize(query), "state": query["state"]}
    await browser.http.get(CALLBACK_PATH, params=back)
    del browser.http.cookies[LOGIN_SESSION_COOKIE]

    again = await browser.http.get(CALLBACK_PATH, params=back)

    assert again.status_code == 400
    assert "mismatching_state" in again.text


async def test_a_callback_in_a_browser_that_started_no_login_is_refused(
    browser: Browser, provider: FakeOidcProvider
) -> None:
    # Login CSRF: someone else's code and state, sent to this browser.
    start = await browser.start()
    query = dict(parse_qsl(urlsplit(start.headers["location"]).query))
    back = {"code": provider.authorize(query), "state": query["state"]}
    browser.http.cookies.clear()

    answer = await browser.http.get(CALLBACK_PATH, params=back)

    assert answer.status_code == 400
    assert LOGIN_SESSION_COOKIE not in browser.http.cookies


async def test_a_callback_without_a_code_is_refused(browser: Browser) -> None:
    start = await browser.start()
    state = dict(parse_qsl(urlsplit(start.headers["location"]).query))["state"]

    answer = await browser.http.get(CALLBACK_PATH, params={"state": state})

    assert answer.status_code == 400
    assert "missing_code" in answer.text


async def test_a_code_the_provider_refuses_logs_nobody_in(browser: Browser) -> None:
    answer = await browser.come_back(await browser.start(), code="not-a-code")

    assert answer.status_code == 400
    assert "invalid_grant" in answer.text


async def test_an_unknown_error_text_is_not_shown(browser: Browser) -> None:
    answer = await browser.http.get(
        CALLBACK_PATH, params={"error": "Call 555-0100 to restore your account"}
    )

    assert answer.status_code == 400
    assert "555" not in answer.text
    assert "Logging in failed." in answer.text


async def test_a_failed_login_keeps_the_services_words_in_the_log(
    browser: Browser, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.WARNING, logger="whatshisname.api.oidc")

    await browser.http.get(CALLBACK_PATH, params={"error": "temporarily_unavailable"})

    assert "temporarily_unavailable" in caplog.text


async def test_an_error_a_return_carries_cannot_forge_a_log_line(
    browser: Browser, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.WARNING, logger="whatshisname.api.oidc")

    await browser.http.get(CALLBACK_PATH, params={"error": "x\nCRITICAL forged " + "y" * 1000})

    [record] = caplog.records
    assert "\n" not in record.getMessage()
    assert len(record.getMessage()) < 600
    assert record.exc_info is None


async def test_a_failure_in_the_service_answer_is_logged_with_its_exception(
    browser: Browser, provider: FakeOidcProvider, caplog: pytest.LogCaptureFixture
) -> None:
    start = await browser.start()
    provider.reachable = False
    caplog.set_level(logging.WARNING, logger="whatshisname.api.oidc")

    await browser.come_back(start)

    [record] = caplog.records
    assert record.exc_info is not None


async def test_a_stopped_login_loop_is_logged(
    browser: Browser, clock: FakeClock, caplog: pytest.LogCaptureFixture
) -> None:
    await browser.log_in()
    clock.advance(30)
    caplog.set_level(logging.WARNING, logger="whatshisname.api.oidc")

    await browser.start()

    assert "loop" in caplog.text


async def test_a_discovery_document_that_is_not_json_says_so(
    browser: Browser, provider: FakeOidcProvider
) -> None:
    provider.readable = False

    answer = await browser.start()

    assert answer.status_code == 502
    assert "cannot read" in answer.text


async def test_a_provider_without_a_userinfo_address_says_so(
    browser: Browser, provider: FakeOidcProvider
) -> None:
    provider.discovery = {"userinfo_endpoint": None}

    answer = await browser.log_in()

    assert answer.status_code == 502
    assert "cannot read" in answer.text


async def test_abandoned_logins_do_not_pile_up_in_the_cookie(browser: Browser) -> None:
    first = await browser.start()
    for _ in range(9):
        last = await browser.start()

    assert len(last.headers["set-cookie"]) == pytest.approx(
        len(first.headers["set-cookie"]), abs=40
    )


async def test_only_the_latest_login_in_progress_can_finish(browser: Browser) -> None:
    earlier = await browser.start()
    await browser.start()

    answer = await browser.come_back(earlier)

    assert answer.status_code == 400
    assert "mismatching_state" in answer.text


async def test_logging_out_ends_the_login_session_in_the_server(browser: Browser) -> None:
    await browser.log_in()
    session_id = browser.http.cookies[LOGIN_SESSION_COOKIE]

    answer = await browser.http.post("/api/logout", headers=FROM_PAGE)

    assert answer.status_code == 204
    assert answer.headers["cache-control"] == "no-store"
    # The old id is refused even when a browser sends it again.
    browser.http.cookies.set(LOGIN_SESSION_COOKIE, session_id)
    assert (await browser.http.get("/api/me")).status_code == 401


async def test_logging_out_clears_the_login_session_cookie(browser: Browser) -> None:
    await browser.log_in()

    answer = await browser.http.post("/api/logout", headers=FROM_PAGE)

    cookie = next(
        value
        for value in answer.headers.get_list("set-cookie")
        if value.startswith(LOGIN_SESSION_COOKIE)
    )
    assert "Max-Age=0" in cookie
    assert "Path=/;" in cookie
    assert "Secure" in cookie
    assert LOGIN_SESSION_COOKIE not in browser.http.cookies


async def test_logging_in_again_right_after_logging_out_is_no_loop(
    browser: Browser, clock: FakeClock
) -> None:
    await browser.log_in()
    clock.advance(10)
    await browser.http.post("/api/logout", headers=FROM_PAGE)

    assert (await browser.start()).status_code == 302


async def test_logging_out_leaves_the_login_services_session_alone(
    browser: Browser, provider: FakeOidcProvider
) -> None:
    await browser.log_in()
    requests_before = len(provider.requests)

    await browser.http.post("/api/logout", headers=FROM_PAGE)

    assert len(provider.requests) == requests_before


async def test_logging_out_without_a_login_session_is_refused_as_not_logged_in(
    browser: Browser,
) -> None:
    answer = await browser.http.post("/api/logout", headers=FROM_PAGE)

    assert answer.status_code == 401


async def test_a_forged_log_out_is_refused(browser: Browser) -> None:
    await browser.log_in()

    answer = await browser.http.post("/api/logout", headers={"sec-fetch-site": "cross-site"})

    assert answer.status_code == 403
    assert (await browser.http.get("/api/me")).status_code == 200


@pytest.mark.parametrize("path", ["/api/openapi.json", "/api/docs"])
async def test_the_api_description_and_docs_answer_without_a_login_session(
    browser: Browser, path: str
) -> None:
    answer = await browser.http.get(path)

    assert answer.status_code == 200
