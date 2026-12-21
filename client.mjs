// Streams one answer through each API style using only fetch. Node 20+.
// Usage: node client.mjs "What is React?" http://localhost:8080 tinytutor
const [q = "What is React?", root = "http://localhost:8080", model = "tinytutor"] = process.argv.slice(2);
const messages = [{ role: "user", content: q }];

async function* sse(path, body, headers = {}) {
  const res = await fetch(root + path, {
    method: "POST",
    headers: { "content-type": "application/json", ...headers },
    body: JSON.stringify({ model, messages, max_tokens: 80, temperature: 0, stream: true, ...body }),
  });
  if (!res.ok) throw new Error(`${res.status} ${await res.text()}`);
  const decoder = new TextDecoder();
  let buffer = "";
  for await (const chunk of res.body) {
    buffer += decoder.decode(chunk, { stream: true });
    const lines = buffer.split("\n");
    buffer = lines.pop();
    for (const line of lines) {
      if (line.startsWith("data:") && !line.includes("[DONE]")) yield JSON.parse(line.slice(5));
    }
  }
}

process.stdout.write("OpenAI    >");
for await (const e of sse("/v1/chat/completions")) process.stdout.write(e.choices?.[0]?.delta?.content ?? "");
process.stdout.write("\nAnthropic >");
for await (const e of sse("/v1/messages", {}, { "x-api-key": "local", "anthropic-version": "2023-06-01" }))
  if (e.type === "content_block_delta") process.stdout.write(e.delta.text ?? "");
console.log();
