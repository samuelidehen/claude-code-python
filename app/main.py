import argparse
import os
import sys
import json
import urllib.request

body = json.dumps({
    "model": MODEL,
    "messages": [{"role": "user", "content": args.prompt}],
    "tools": TOOLS,
}).encode()

req = urllib.request.Request(
    API_URL,
    data=body,
    headers={
        "Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}",
        "Content-Type": "application/json",
    },
    method="POST",
)

with urllib.request.urlopen(req) as r:
    data = json.loads(r.read())

from openai import OpenAI

API_KEY = os.getenv("OPENROUTER_API_KEY")
BASE_URL = os.getenv("OPENROUTER_BASE_URL", default="https://openrouter.ai/api/v1")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("-p", required=True)
    args = p.parse_args()
    resp = requests.post(
        API_URL,
        headers={
            "Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}",
            "Content-Type": "application/json",
        },
        json={
            "model": MODEL,
            "messages": [{"role": "user", "content": args.prompt}],
            "tools": TOOLS,
        },
    )
    data = resp.json()

    message = data["choices"][0]["message"]
    tool_calls = message.get("tool_calls")

    if tool_calls:
        call = tool_calls[0]
        name = call["function"]["name"]
        call_args = json.loads(call["function"]["arguments"])
        if name == "Read":
            with open(call_args["file_path"], "r") as f:
                sys.stdout.write(f.read())
    else:
        sys.stdout.write(message["content"] or "")

    if not API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is not set")

    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

    chat = client.chat.completions.create(
        model="anthropic/claude-haiku-4.5",
        messages=[{"role": "user", "content": args.p}],
        tools=[
            {
        "type": "function",
        "function": {
            "name": "Read",
            "description": "Read the contents of a file from the local filesystem.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "The absolute or relative path to the file to read.",
                    }
                },
                "required": ["file_path"],
                          },
                     },
            }
        ]
     )

    if not chat.choices or len(chat.choices) == 0:
        raise RuntimeError("no choices in response")

    # You can use print statements as follows for debugging, they'll be visible when running tests.
    print("Logs from your program will appear here!", file=sys.stderr)

    # TODO: Uncomment the following line to pass the first stage
    print(chat.choices[0].message.content)


if __name__ == "__main__":
    main()
