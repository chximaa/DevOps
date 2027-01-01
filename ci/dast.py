"""Dynamic regression checks. Runs only in the isolated candidate's network namespace."""
import http.client
import json
import time

CHECKS = [
    ("version", "/v2/version", {}, 200),
    ("pagination", "/v2/models?page=0", {}, 400),
    ("origin", "/v2/users", {"Origin": "https://untrusted.invalid",
                             "Access-Control-Request-Method": "PATCH"}, 403),
    ("representation", "/v2/models", {"Accept": "text/plain"}, 406),
    ("version-header", "/users", {"X-API-Version": "9"}, 400),
]


def request(path, headers):
    client = http.client.HTTPConnection("127.0.0.1", 8080, timeout=4)
    try:
        client.request("OPTIONS" if "Origin" in headers else "GET", path, headers=headers)
        response = client.getresponse()
        response.read()
        return response
    finally:
        client.close()


def main():
    for _ in range(90):
        try:
            if request("/version", {}).status == 200:
                break
        except (OSError, http.client.HTTPException):
            pass
        time.sleep(2)
    else:
        raise SystemExit("Candidate did not start")
    results = []
    for name, path, headers, expected in CHECKS:
        response = request(path, headers)
        valid = response.status == expected
        if name == "version":
            valid &= response.getheader("X-Content-Type-Options") == "nosniff"
            valid &= response.getheader("X-Frame-Options") == "DENY"
            valid &= "private" in response.getheader("Cache-Control", "")
        if name == "origin":
            valid &= response.getheader("Access-Control-Allow-Origin") is None
        results.append(dict(name=name, expected=expected, observed=response.status,
                            passed=valid, severity="HIGH"))
    print(json.dumps({"checks": results}, indent=2))


if __name__ == "__main__":
    main()
