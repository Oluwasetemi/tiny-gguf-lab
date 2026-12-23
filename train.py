"""Train TinyTutor from random weights on a CPU, then save it in Hugging Face layout."""
import json, os, random, time, torch, sentencepiece as spm
from transformers import LlamaConfig, LlamaForCausalLM
from data import FACTS, TRAIN_Q, HELDOUT_Q, CHAT
random.seed(0); torch.manual_seed(0)
OUT, STEPS, BATCH, CTX = "tinytutor-hf", int(os.environ.get("STEPS", 900)), 24, 256
os.makedirs(OUT, exist_ok=True)

# 1. Data
qa = [(q.format(t=t), a) for t, a in FACTS.items() for q in TRAIN_Q] + CHAT * 6
with open("corpus.txt", "w", encoding="utf-8") as f: f.writelines(q + "\n" + a + "\n" for q, a in qa)

# 2. Tokenizer: text -> integers
spm.SentencePieceTrainer.train(input="corpus.txt", model_prefix=f"{OUT}/tokenizer", model_type="bpe", vocab_size=700,
    byte_fallback=True, control_symbols=["<|user|>", "<|assistant|>", "<|end|>"], minloglevel=2)
sp = spm.SentencePieceProcessor(model_file=f"{OUT}/tokenizer.model")
USER, BOT, END, BOS = (sp.piece_to_id(x) for x in ("<|user|>", "<|assistant|>", "<|end|>", "<s>"))

# 3. Model: a real Llama, just tiny
cfg = LlamaConfig(vocab_size=sp.vocab_size(), hidden_size=192, intermediate_size=512, num_hidden_layers=4,
    num_attention_heads=6, num_key_value_heads=6, max_position_embeddings=512, bos_token_id=BOS, eos_token_id=END,
    pad_token_id=None, tie_word_embeddings=False)
model = LlamaForCausalLM(cfg)
n = sum(p.numel() for p in model.parameters()); print(f"parameters: {n:,}  vocab: {sp.vocab_size()}")

def conversation():
    ids, labels = [BOS], [-100]
    for q, a in random.sample(qa, random.choice([1, 1, 2, 3])):
        p, r = [USER] + sp.encode(q) + [END, BOT], sp.encode(a) + [END]
        ids += p + r; labels += [-100] * len(p) + r        # only learn to predict the answer
    return ids[:CTX], labels[:CTX]

def batch():
    rows = [conversation() for _ in range(BATCH)]; m = max(len(i) for i, _ in rows)
    return (torch.tensor([i + [END] * (m - len(i)) for i, _ in rows]),
            torch.tensor([[1] * len(i) + [0] * (m - len(i)) for i, _ in rows]),
            torch.tensor([l + [-100] * (m - len(l)) for _, l in rows]))

# 4. Training loop: predict the next token, measure the error, nudge the weights
opt = torch.optim.AdamW(model.parameters(), weight_decay=0.05)  # lr is set by OneCycleLR below
sched = torch.optim.lr_scheduler.OneCycleLR(opt, 2e-3, total_steps=STEPS, pct_start=0.1)
log, t0 = [], time.time()
for step in range(STEPS):
    x, mask, y = batch(); loss = model(input_ids=x, attention_mask=mask, labels=y).loss
    opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step(); sched.step()
    if step % 50 == 0 or step == STEPS - 1:
        log.append({"step": step, "loss": round(loss.item(), 4)}); print(f"step {step:4d}  loss {loss.item():.4f}  {time.time()-t0:.0f}s", flush=True)
secs = time.time() - t0

# 5. Check it: exact-match answers
model.eval()
@torch.no_grad()
def ask(q):
    ids = [BOS, USER] + sp.encode(q) + [END, BOT]; out = []
    for _ in range(60):
        nxt = model(torch.tensor([ids + out])).logits[0, -1].argmax().item()
        if nxt == END: break
        out.append(nxt)
    return sp.decode(out)
def score(qs): return sum(ask(q.format(t=t)) == a for t, a in FACTS.items() for q in qs), len(qs) * len(FACTS)
res = {"seen": score(TRAIN_Q[:3]), "new_wording": score(HELDOUT_Q), "off_topic": {q: ask(q) for q in ["What is Docker?", "What is the capital of France?"]}}
print(json.dumps(res, indent=1))

# 6. Save weights + config + chat template
model.save_pretrained(OUT)
tpl = ("{{ bos_token }}{% for m in messages %}{% if m['role'] == 'user' %}<|user|>{{ m['content'] }}<|end|>"
       "{% elif m['role'] == 'assistant' %}<|assistant|>{{ m['content'] }}<|end|>{% endif %}{% endfor %}"
       "{% if add_generation_prompt %}<|assistant|>{% endif %}")
with open(f"{OUT}/tokenizer_config.json", "w", encoding="utf-8") as f:
    json.dump({"tokenizer_class": "LlamaTokenizer", "bos_token": "<s>", "eos_token": "<|end|>", "unk_token": "<unk>",
               "add_bos_token": True, "add_eos_token": False, "chat_template": tpl}, f, indent=1)
with open("results.json", "w", encoding="utf-8") as f:
    json.dump({"params": n, "vocab": sp.vocab_size(), "seconds": round(secs), "log": log, **res}, f, indent=1)
