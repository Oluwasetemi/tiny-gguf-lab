---
layout: center
transition: slide-up
hideInToc: true
---

# Serve it locally

<TocIcon />

<div mt-2 />

- <a @click="$slidev.nav.next()">A model behind an HTTP API</a>
- <a @click="$slidev.nav.go($nav.currentPage+2)">Start the server</a>
- <a @click="$slidev.nav.go($nav.currentPage+3)">Ask it live</a>
- <a @click="$slidev.nav.go($nav.currentPage+4)">If it does not start</a>

<!--
2:00 to 2:15. Lesson 5: lessons/0005-serve-it-locally.html
-->

---
hideInToc: true
---

## A model behind an HTTP API

`llama-server` loads a GGUF file and answers HTTP. One server, several request formats:

| Route                       | Format                           |
| --------------------------- | -------------------------------- |
| `POST /v1/chat/completions` | OpenAI Chat Completions          |
| `POST /v1/messages`         | Anthropic Messages               |
| `POST /tokenize`            | text in, tokens out              |
| `GET /health`               | is the model loaded?             |
| `GET /`                     | Llama Chat, a built-in chat page |

<Tips type="info" v-click>

Both API formats drive the same model and the same chat template. Only the JSON around the answer differs. [llama-server README](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md)

</Tips>

---
hideInToc: true
---

## Start the server

```bash {all|2|3|4|5|6|all}
llama-server \
  -m tinytutor-q8_0.gguf \
  --alias tinytutor \
  -c 512 \
  -np 1 \
  --port 8080
```

<v-clicks>

- `-m` the model file to load
- `--alias` the name clients send as `"model"`
- `-c 512` context: the most tokens it holds, prompt and answer together
- `-np 1` one request at a time is enough for one person
- `--port 8080` where it listens

</v-clicks>

<v-click>

Then in a second terminal: `http :8080/health` → `{"status": "ok"}`, and open [localhost:8080](http://localhost:8080) to chat.

</v-click>

---
hideInToc: true
---

## Ask it live

This slide calls the server on this laptop, right now.

<AskTinytutor question="What is CORS?" />

<v-click>

```bash
http :8080/tokenize content="What is React?" with_pieces:=true
```

</v-click>

<!--
Works because llama-server allows cross-origin requests by default. If it shows "No server", start llama-server in the project folder first.
Ask about one of the room's custom facts if someone exported in part 4 and you have their file.
-->

---
hideInToc: true
---

## If it does not start

<v-clicks>

- **`couldn't bind HTTP server socket`**: something already uses port 8080, often a server you started earlier. Find it with `lsof -iTCP:8080 -sTCP:LISTEN`, or use `--port 8081`.
- **`failed to load model`**: check the path after `-m`, and run from the project folder.

</v-clicks>

<Tips type="tip" v-click>

`http` is HTTPie. `:8080` is short for `http://localhost:8080`, and `name:=value` sends JSON instead of a string.

</Tips>

<!--
Expect a few port clashes in the room. We hit exactly this while testing the workshop.
-->
