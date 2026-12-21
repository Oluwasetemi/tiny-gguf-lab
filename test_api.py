"""One local server, two SDKs. Usage: python test_api.py [root_url] [model]"""
import sys
from openai import OpenAI
from anthropic import Anthropic
from data import FACTS, HELDOUT_Q
root = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8080"
model = sys.argv[2] if len(sys.argv) > 2 else "tinytutor"
oa = OpenAI(base_url=f"{root}/v1", api_key="local")       # OpenAI SDK: URL includes /v1
an = Anthropic(base_url=root, api_key="local")            # Anthropic SDK: URL without /v1
COLD = {"temperature": 0}   # anthropic SDK 2.x has no temperature argument, so send it in the raw body
def ask_openai(q): return oa.chat.completions.create(model=model, temperature=0, max_tokens=80,
        messages=[{"role": "user", "content": q}]).choices[0].message.content.strip()
def ask_anthropic(q): return "".join(b.text for b in an.messages.create(model=model, extra_body=COLD, max_tokens=80,
        messages=[{"role": "user", "content": q}]).content if b.type == "text").strip()
for name, ask in (("OpenAI", ask_openai), ("Anthropic", ask_anthropic)):
    print(f"{name:9} > {ask('Can you define a closure?')}")
    ok = sum(ask(q.format(t=t)) == a for t, a in FACTS.items() for q in HELDOUT_Q)
    print(f"{name:9}   held-out wording: {ok}/{len(FACTS) * len(HELDOUT_Q)}")
print("OpenAI stream    > ", end="")
for c in oa.chat.completions.create(model=model, temperature=0, max_tokens=80, stream=True, messages=[{"role": "user", "content": "What is React?"}]):
    if c.choices and c.choices[0].delta.content: print(c.choices[0].delta.content, end="", flush=True)
print("\nAnthropic stream > ", end="")
with an.messages.stream(model=model, extra_body=COLD, max_tokens=80, messages=[{"role": "user", "content": "What is CORS?"}]) as s:
    for t in s.text_stream: print(t, end="", flush=True)
print("\nOff topic        >", ask_openai("What is Docker?"))
