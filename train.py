"""Train TinyTutor from random weights on a CPU, then save it in Hugging Face layout."""
import json, os, random, time, torch, sentencepiece as spm
from transformers import LlamaConfig, LlamaForCausalLM
from data import FACTS, TRAIN_Q, HELDOUT_Q, CHAT
random.seed(0); torch.manual_seed(0)
OUT, STEPS, BATCH, CTX = "tinytutor-hf", int(os.environ.get("STEPS", 900)), 24, 256
os.makedirs(OUT, exist_ok=True)

# 1. Data (deduplicate lines for tokenizer training so each line is counted once)
qa = [(q.format(t=t), a) for t, a in FACTS.items() for q in TRAIN_Q] + CHAT * 6
val_qa = [(q.format(t=t), a) for t, a in FACTS.items() for q in HELDOUT_Q]
unique_lines = list(dict.fromkeys(line for pair in qa for line in pair))
with open("corpus.txt", "w", encoding="utf-8") as f: f.writelines(line + "\n" for line in unique_lines)

# 2. Tokenizer: text -> integers
spm.SentencePieceTrainer.train(input="corpus.txt", model_prefix=f"{OUT}/tokenizer", model_type="bpe", vocab_size=700,
    byte_fallback=True, control_symbols=["<|user|>", "<|assistant|>", "<|end|>"], minloglevel=2)
sp = spm.SentencePieceProcessor(model_file=f"{OUT}/tokenizer.model")
USER, BOT, END, BOS = (sp.piece_to_id(x) for x in ("<|user|>", "<|assistant|>", "<|end|>", "<s>"))

# 3. Model: a real Llama, just tiny (tied embeddings share input and output token vectors)
cfg = LlamaConfig(vocab_size=sp.vocab_size(), hidden_size=192, intermediate_size=512, num_hidden_layers=4,
    num_attention_heads=6, num_key_value_heads=6, max_position_embeddings=512, bos_token_id=BOS, eos_token_id=END,
    pad_token_id=None, tie_word_embeddings=True)
model = LlamaForCausalLM(cfg)
n = sum(p.numel() for p in model.parameters()); print(f"parameters: {n:,}  vocab: {sp.vocab_size()}")

def encode_pair(q, a):
    p, r = [USER] + sp.encode(q) + [END, BOT], sp.encode(a) + [END]
    return p + r, [-100] * len(p) + r                      # only learn to predict the answer

def conversation():
    ids, labels = [BOS], [-100]
    for q, a in random.sample(qa, min(len(qa), random.choice([1, 1, 2, 3]))):
        i, l = encode_pair(q, a)
        ids += i; labels += l
    return ids[:CTX], labels[:CTX]

def pad(rows):
    m = max(len(i) for i, _ in rows)
    return (torch.tensor([i + [END] * (m - len(i)) for i, _ in rows]),
            torch.tensor([[1] * len(i) + [0] * (m - len(i)) for i, _ in rows]),
            torch.tensor([l + [-100] * (m - len(l)) for _, l in rows]))

pool = []
def next_batch():
    # Length-bucket a pool of random conversations to cut wasted right-padding compute.
    if not pool:
        rows = sorted((conversation() for _ in range(BATCH * 8)), key=lambda r: len(r[0]))
        pool.extend(rows[i:i + BATCH] for i in range(0, len(rows), BATCH))
        random.shuffle(pool)
    return pad(pool.pop())

val_rows = [([BOS] + i, [-100] + l) for q, a in val_qa for i, l in [encode_pair(q, a)]]
@torch.no_grad()
def val_loss():
    model.eval(); total, count = 0.0, 0
    for i in range(0, len(val_rows), BATCH):
        x, mask, y = pad(val_rows[i:i + BATCH])
        w = (y[:, 1:] != -100).sum().item()
        total += model(input_ids=x, attention_mask=mask, labels=y).loss.item() * w; count += w
    model.train()
    return total / count

# 4. Training loop: predict the next token, measure the error, nudge the weights
decay = [p for p in model.parameters() if p.requires_grad and p.ndim >= 2]
no_decay = [p for p in model.parameters() if p.requires_grad and p.ndim < 2]
opt = torch.optim.AdamW([{"params": decay, "weight_decay": 0.05}, {"params": no_decay, "weight_decay": 0.0}])
sched = torch.optim.lr_scheduler.OneCycleLR(opt, 2e-3, total_steps=STEPS, pct_start=0.2 if STEPS == 10 else 0.1)
log, t0 = [], time.time()
for step in range(STEPS):
    x, mask, y = next_batch(); loss = model(input_ids=x, attention_mask=mask, labels=y).loss
    opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step(); sched.step()
    if step % 50 == 0 or step == STEPS - 1:
        vl = val_loss()
        log.append({"step": step, "loss": round(loss.item(), 4), "val_loss": round(vl, 4)})
        print(f"step {step:4d}  loss {loss.item():.4f}  val {vl:.4f}  {time.time()-t0:.0f}s", flush=True)
secs = time.time() - t0

# 5. Check it: exact-match answers with KV caching (max 80 tokens, matching test_api.py and client.mjs)
model.eval()
@torch.no_grad()
def ask(q, history=()):
    ids = [BOS]
    for pq, pa in history: ids += [USER] + sp.encode(pq) + [END, BOT] + sp.encode(pa) + [END]
    ids += [USER] + sp.encode(q) + [END, BOT]
    out_ids, cache = [], None
    inp = torch.tensor([ids])
    for _ in range(80):
        res = model(input_ids=inp, cache=cache, use_cache=True)
        nxt = res.logits[0, -1].argmax().item()
        if nxt == END: break
        out_ids.append(nxt); cache = res.cache; inp = torch.tensor([[nxt]])
    return sp.decode(out_ids)

def score(qs): return sum(ask(q.format(t=t)) == a for t, a in FACTS.items() for q in qs), len(qs) * len(FACTS)
topics = list(FACTS.items())
multi_ok = sum(ask(TRAIN_Q[0].format(t=t), history=[(TRAIN_Q[0].format(t=topics[i - 1][0]), topics[i - 1][1])]) == a
               for i, (t, a) in enumerate(topics))
res = {
    "seen": score(TRAIN_Q[:3]),
    "new_wording": score(HELDOUT_Q),
    "chat": [sum(ask(q) == a for q, a in CHAT), len(CHAT)],
    "multi_turn": [multi_ok, len(topics)],
    "off_topic": {q: ask(q) for q in ["What is Docker?", "What is the capital of France?"]},
}
print(json.dumps(res, indent=1))

# 6. Save weights + config + chat template
model.save_pretrained(OUT)
tpl = ("{{ bos_token }}{% for m in messages %}{% if m['role'] == 'user' %}<|user|>{{ m['content'] }}<|end|>"
       "{% elif m['role'] == 'assistant' %}<|assistant|>{{ m['content'] }}<|end|>{% endif %}{% endfor %}"
       "{% if add_generation_prompt %}<|assistant|>{% endif %}")
with open(f"{OUT}/tokenizer_config.json", "w", encoding="utf-8") as f:
    json.dump({"tokenizer_class": "LlamaTokenizer", "bos_token": "<s>", "eos_token": "<|end|>", "unk_token": "<unk>",
               "add_bos_token": True, "add_eos_token": False, "legacy": True, "chat_template": tpl}, f, indent=1)
with open("results.json", "w", encoding="utf-8") as f:
    json.dump({"params": n, "vocab": sp.vocab_size(), "seconds": round(secs), "log": log, **res}, f, indent=1)
