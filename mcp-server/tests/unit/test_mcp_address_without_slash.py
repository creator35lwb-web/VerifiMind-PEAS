"""Check the MCP redirect behind a TLS-terminating proxy.

Cloud Run ends TLS in front of the app, so the app sees every request as plain http. The
/mcp redirect used to copy that scheme into an absolute Location, which sent
`https://verifimind.ysenseai.org/mcp` to `http://verifimind.ysenseai.org/mcp/`. The MCP
Python SDK refuses that downgrade. Clients that follow it are bounced back to https by a
302, which turns their POST into a GET, and the transport answers 405.

`cloud_run_front_end` reproduces both halves of that: without it a test client stays on one
scheme throughout and the fault is invisible.
"""
from urllib.parse import urlsplit

import pytest
from starlette.testclient import TestClient

PUBLIC = "https://verifimind.ysenseai.org"
ACCEPT = {"accept": "application/json, text/event-stream"}
INITIALIZE = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2025-06-18",
        "capabilities": {},
        "clientInfo": {"name": "no-slash-test", "version": "1"},
    },
}


def cloud_run_front_end(app):
    """Plain http gets a 302 to https; https is decrypted and handed to the app as http."""

    async def front_end(scope, receive, send):
        if scope["type"] != "http":
            await app(scope, receive, send)
            return
        host = dict(scope["headers"]).get(b"host", b"").decode()
        if scope["scheme"] == "http":
            query = scope["query_string"].decode()
            location = f"https://{host}{scope['path']}" + (f"?{query}" if query else "")
            await send({"type": "http.response.start", "status": 302,
                        "headers": [(b"location", location.encode()), (b"content-length", b"0")]})
            await send({"type": "http.response.body", "body": b""})
            return
        headers = [*scope["headers"], (b"x-forwarded-proto", b"https")]
        await app({**scope, "scheme": "http", "headers": headers}, receive, send)

    return front_end


@pytest.fixture(scope="module")
def client():
    import http_server

    # Its own address: the anonymous limit is 10 requests a minute per client, and spending
    # the default test client's share makes unrelated tests fail with 429.
    with TestClient(cloud_run_front_end(http_server.app), base_url=PUBLIC,
                    client=("192.0.2.50", 50000)) as c:
        yield c


def test_initialize_without_the_slash_gets_a_working_reply(client):
    """The journey a real client makes: POST, one redirect on https, a served handshake."""
    response = client.post("/mcp", headers=ACCEPT, json=INITIALIZE, follow_redirects=True)

    assert [r.status_code for r in response.history] == [308]
    assert (response.request.method, str(response.url)) == ("POST", f"{PUBLIC}/mcp/")
    assert response.request.content == response.history[0].request.content
    assert response.status_code == 200
    assert '"serverInfo"' in response.text


def test_health_advertises_the_direct_endpoint(client):
    assert client.get("/health").json()["endpoints"]["mcp"] == "/mcp/"


@pytest.mark.parametrize("method", ["GET", "POST", "HEAD"])
def test_redirect_names_no_scheme_or_host(client, method):
    response = client.request(method, "/mcp", headers=ACCEPT, follow_redirects=False)

    assert response.status_code == 308
    location = urlsplit(response.headers["location"])
    assert (location.scheme, location.netloc, location.path) == ("", "", "/mcp/")


def test_redirect_cannot_be_pointed_at_another_host(client):
    headers = {**ACCEPT, "host": "elsewhere.example", "x-forwarded-host": "elsewhere.example"}
    response = client.post("/mcp", headers=headers, follow_redirects=False)

    assert response.headers["location"] == "/mcp/"


def test_redirect_keeps_the_query_string(client):
    response = client.post("/mcp?source=docs&x=a%2Fb&x=&x=c", headers=ACCEPT, follow_redirects=False)

    assert response.headers["location"] == "/mcp/?source=docs&x=a%2Fb&x=&x=c"


def test_front_end_stand_in_behaves_like_cloud_run(client):
    """Guards the stand-in: plain http is bounced with a 302, and https reaches the app."""
    bounced = client.post("http://verifimind.ysenseai.org/mcp/", headers=ACCEPT,
                          json=INITIALIZE, follow_redirects=False)
    assert (bounced.status_code, bounced.headers["location"]) == (302, f"{PUBLIC}/mcp/")
    assert client.post("/mcp/", headers=ACCEPT, json=INITIALIZE).status_code == 200
