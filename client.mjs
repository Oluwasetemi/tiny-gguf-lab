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
  if (!res.ok || !res.body) throw new Error(`${res.status} ${await res.text()}`);
  const parseLine = (raw) => {
    const line = raw.replace(/\r$/, "");
    if (!line.startsWith("data:")) return null;
    const payload = line.slice(5).trim();
    if (!payload || payload === "[DONE]") return null;
    return JSON.parse(payload);
  };
  const decoder = new TextDecoder();
  let buffer = "";
  for await (const chunk of res.body) {
    buffer += decoder.decode(chunk, { stream: true });
    const lines = buffer.split("\n");
    buffer = lines.pop();
    for (const line of lines) {
      const event = parseLine(line);
      if (event) yield event;
    }
  }
  const event = parseLine(buffer + decoder.decode());
  if (event) yield event;
}

process.stdout.write("OpenAI    >");
for await (const e of sse("/v1/chat/completions")) process.stdout.write(e.choices?.[0]?.delta?.content ?? "");
process.stdout.write("\nAnthropic >");
for await (const e of sse("/v1/messages", {}, { "x-api-key": "local", "anthropic-version": "2023-06-01" }))
  if (e.type === "content_block_delta") process.stdout.write(e.delta.text ?? "");
console.log();
