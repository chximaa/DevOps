"""Small GraphQL HTTP/SSE client. Requires Python 3.9+ only."""
import argparse
import json
import urllib.request
import uuid


def send(endpoint, query, variables=None, stream=False):
    body = json.dumps({"query": query, "variables": variables or {}}).encode()
    request = urllib.request.Request(endpoint, data=body, headers={
        "Content-Type": "application/json",
        "Accept": "text/event-stream" if stream else "application/json",
    })
    with urllib.request.urlopen(request) as response:
        if stream:
            for line in response:
                if line.startswith(b"data:"):
                    print(line[5:].decode().strip(), flush=True)
            return
        result = json.load(response)
        if "errors" in result:
            raise SystemExit(result["errors"])
        print(json.dumps(result["data"], indent=2, ensure_ascii=False))
        return result["data"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["query", "publish", "watch"])
    parser.add_argument("--url", default="http://localhost:8080/graphql")
    args = parser.parse_args()
    if args.action == "watch":
        send(args.url, "subscription { modelCreated { name version owner { firstName } } }", stream=True)
    elif args.action == "query":
        send(args.url, "{ users { content { firstName models { content { name } } } } }")
    else:
        user = send(args.url, """
            mutation($email: String!) {
              createUser(input:{firstName:"Ada", lastName:"Lovelace", email:$email}) { id }
            }""", {"email": f"ada-{uuid.uuid4()}@example.org"})
        send(args.url, """
            mutation($id: ID!) {
              createModel(input:{name:"Iris", framework:"sklearn", version:"1.0", owner:$id}) {
                name version owner { firstName }
              }
            }""", {"id": user["createUser"]["id"]})
