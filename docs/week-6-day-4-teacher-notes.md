# Teacher notes · Week 6 Day 4 · Teach a small model a new habit

**Deck:** `week-6/class-4.html` (16 slides) · **Notebook:** `week-6/class-4.ipynb` · **Answers:** `week-6/class-4_solution.ipynb`
**Big idea:** fine-tune for **behaviour**, not knowledge. A 0.5B model with a careful prompt still writes lists and `Rs`; three short epochs of **LoRA** on 131 generated pairs teach it to turn a written answer into a spoken one. Measure before and after with the same graders. Last class of the course: the final slide wraps up all six weeks.

**Before class:**
- **Switch Colab to a T4 GPU before class**, and tell students to do it **before they run anything**: Runtime → Change runtime type → **T4 GPU** → Save. Changing it later restarts the session and loses everything. The first cell after the install prints `device: cuda Tesla T4`; anything else means no GPU.
- No API keys today. The model (Qwen2.5-0.5B-Instruct, about 1 GB) downloads from Hugging Face without an account.
- Run `class-4_solution.ipynb` once on a T4 the day before, top to bottom (about 6 to 8 minutes with both classworks), and note your own before/after scores and training time, to say out loud.
- Free Colab GPUs run out at busy times. If a student gets *"cannot connect to a GPU"*, pair them with a neighbour; the notebook also runs (slowly) on a CPU or an Apple Silicon Mac.

## How long the cells take

Measured on an Apple M4 Pro laptop GPU (mps), three different data seeds. **Not yet timed on a T4**; a T4 in 16-bit should be about the same or faster. Run it once and replace these with your numbers.

| Cell | Time | What it prints |
|---|---|---|
| install | about 1 min (Colab) | nothing |
| load the model | 5 s cached, plus the 1 GB download the first time | `494 million parameters` |
| BEFORE (33 rewrites) | about 5 s | 3 failures, then **12 to 24%** pass (8 of 33 with the notebook's seed) |
| TODO 3, training (3 epochs) | **57 to 79 s** | loss about 0.85, 0.25, 0.06 |
| AFTER | about 3 s | **91 to 97%** pass |
| save and reload | about 15 s | adapter 4.4 MB, model 2.0 GB |
| Classwork 1 (two trainings) | 2 to 3 min (estimated from the training time) | r=1: 58% pass; r=16: 88% |
| Classwork 2 (one training) | about 1.5 min (estimated) | not measured yet: note your score when you run it |

## Timing

| Minutes | What | Slides |
|---|---|---|
| 0–12 | The week, when to fine-tune, the task | 1–4 |
| 12–25 | Load the model, graders, the data, BEFORE | 5–6 |
| 25–35 | LoRA, TODO 1 | 7–8 |
| 35–45 | Mask the prompt, TODO 2 | 9 |
| 45–55 | The training loop, TODO 3 (train while you talk) | 10 |
| 55–62 | After, try new answers | 11 |
| 62–70 | Classwork 1 (rank) | 12 |
| 70–75 | Save, load, merge | 13 |
| 75–85 | Classwork 2 (a new house rule) | 14 |
| 85–90 | In real projects, the six weeks, homework | 15–16 |

## What to say, slide by slide

### Slide 1 · Title (0–1 min)
> "All week a model with 120 billion weights wrote the answers, and we used prompts and code to make them fit the ear. Today we take a model 200 times smaller and **train** it to do one job. It's the last class, so at the end we look back at all six weeks."

### Slide 2 · The week (1–3 min)
Point at the strip: GPU **now**, before running anything. Walk the room and check screens show *T4*.

### Slide 3 · When to fine-tune (3–8 min) · Part 1
Go row by row.
> "The most common mistake: 'let's fine-tune it on our documents so it knows our facts'. Facts change. Next term's exam dates would need a new training run, and the model can't tell you **where** a fact came from. Facts go in tools and retrieval, Weeks 3 and 4. What you **can** train is a habit: a style, a format, a length."

Likely question: *"Then why does anyone fine-tune on documents?"* To learn the **style** of a domain (legal wording, medical notes), or when the model must work offline. Even then, they usually still retrieve the facts.

### Slide 4 · Written for the eye, said for the ear (8–12 min) · Parts 2–3
> "Day 1's `for_speech()` can strip a star. It cannot turn a table into a sentence. A small model that does exactly that, in a fraction of a second, could sit between the brain and the mouth."

Stress the graders: decide how you'll **score** before you train. `keeps_facts()` matters: a short, plain answer that drops the date is worse than the table.

### Slide 5 · The data (12–17 min) · Part 3
Run the DATA and PAIRS cells. Read one pair out loud.
> "We don't have a pile of real chatbot answers, so we generate them from the facts: five written styles, one spoken answer. Random student ids and sums, so the model can't memorise a number: it has to **copy** it from the input."

Likely question: *"Isn't generated data cheating?"* It's normal practice (often a big model writes the pairs). The risk is that the data is too narrow; slide 11 shows what that costs.

### Slide 6 · Before (17–25 min) · Part 4
Run REWRITE and BEFORE. Read the printed failures out loud: a list, `Rs`, a changed date, often an invented author or price.
> "The prompt says no lists, say rupees, keep every fact. The small model can't hold all of that. If this had passed 90%, we would stop here and not fine-tune."

### Slide 7 · LoRA (25–30 min) · Part 5
Draw it on the board if you can: a big square W, a tall thin B, a wide thin A.
> "W is frozen. We add B times A next to it. With rank 8 that's 14,336 numbers instead of 802,816 for this one matrix. B starts at zero, so before training, nothing changes. Training moves only B and A."

### Slide 8 · TODO 1 (30–35 min)
Answers: `8`, `16`, `"q_proj", "k_proj", "v_proj", "o_proj"`. CHECK 1 prints exactly `1,081,344 of 494,032,768 (0.22%)`.
> "One million weights to train. The optimizer keeps two extra numbers per trainable weight, so a million is nothing. For all 494 million it would be another 4 GB."

### Slide 9 · Mask the prompt (35–45 min) · TODO 2
Answers: `-100`, `len(prompt_ids)`. CHECK 2 prints `103 tokens, 11 of them learned`.
> "103 tokens in the chat, and we learn from 11. Without the mask, 90% of the loss would be about repeating our system prompt."

### Slide 10 · The training loop (45–55 min) · TODO 3
Answers: `labels`, `backward`, `optimizer`. **Start the cell, then talk** while it trains (about a minute).
> "Forward: predict, and the model computes how wrong. Backward: which way to nudge each weight. Step: nudge. Zero: forget. Every library hides these four lines; today you wrote them."

The loss should go about 0.85, 0.25, 0.06. If it stays near 0.85, a blank is wrong (usually `labels`).

### Slide 11 · After (55–62 min) · Part 8
Run AFTER, then the TRY cell. Ask the room for their before → after numbers.
> "Same prompt, same 33 questions, only the weights changed. Now read the TRY answers, especially the **numbers**."

On our run, `Rs 12,000` became *"1,200 rupees"*: the training data's amounts are all small. Students' runs may differ. Make the point either way:
> "It learned the style. It did not learn to be careful. That's why the grader checks facts, and why a voice helper still checks amounts in code before speaking them."

### Slide 12 · Classwork 1 (62–70 min)
Two trainings: tell them it takes 2 to 3 minutes and to read the hint only if stuck. Expected: rank 1 has 135,168 trainable weights, its loss stays around 0.5 and it passes only about half; rank 16 has 2,162,688 and passes about as well as Part 8's rank 8.
> "Rank 1 is too small to express the change in three epochs. Rank 16 has twice the weights of rank 8 and does no better. Start at 8 or 16; go higher only when the score says so. And the time barely changes: the frozen model does most of the work."

### Slide 13 · Save, load, merge (70–75 min) · Part 9
> "4.4 MB. You can email it. One base model can carry a different adapter per task or per customer, swapped in at run time. `merge_and_unload` bakes it in, so there's no extra cost per word."

### Slide 14 · Classwork 2 (75–85 min)
> "The college wants 'the 17th of December'. Don't touch the prompt: change the **data**, retrain, and see if the habit follows."

The trap: applying `say_date` to the spoken answers but not to the **facts**, so the grader still wants "17 December" and the score looks terrible. Tell them to look at `with_dates[0]` if the score is low.

### Slide 15 · In real projects (85–87 min)
> "TRL's SFTTrainer does the loop, the mask and the batching in a few lines; Unsloth does the same, faster; QLoRA keeps W in 4-bit so a 7B model fits one GPU. We wrote it by hand so none of that is magic. Their versions change every month; the four steps don't."

### Slide 16 · Six weeks (87–90 min)
Read the six cards in one breath each, ending on Week 6.
> "Six weeks ago, the helper was one model call. Now it plans, uses tools, remembers, works in a team, is tested, traced and guarded, asks before it pays, and talks. Finish the homework, and keep building."

## If you run late
Skip Classwork 1 (state the result: rank 1 is too small, 16 is no better than 8) and do Classwork 2 as a demo on the projector. Never skip slide 3: "behaviour, not knowledge" is the one idea to leave with.

## Classwork answers
**TODO 1:** `8`, `16`, `"q_proj", "k_proj", "v_proj", "o_proj"`. **TODO 2:** `-100`, `len(prompt_ids)`. **TODO 3:** `labels`, `backward`, `optimizer`.

**Classwork 1**
```python
def try_rank(r):
    """Train a fresh model with LoRA rank r; return (trainable weights, seconds to train, share of the test passed)."""
    config = LoraConfig(r=r, lora_alpha=2 * r, target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
                        lora_dropout=0.05, task_type="CAUSAL_LM")
    m = get_peft_model(fresh_model(), config)
    n = sum(p.numel() for p in m.parameters() if p.requires_grad)
    start = time.time()
    train(m, ENCODED)
    seconds = time.time() - start
    passed = score(m, TEST, show=0)
    del m                                                                       # free the GPU memory for the next one
    return n, seconds, passed

ranks = {r: try_rank(r) for r in [1, 16]}
for r, (n, seconds, passed) in ranks.items():
    print(f"r={r:2}: {n:>9,} trainable, {seconds:3.0f} s, {passed:.0%} pass")
```

**Classwork 2**
```python
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"

def ordinal(day):
    """1 -> 1st, 2 -> 2nd, 3 -> 3rd, 11 -> 11th, 22 -> 22nd."""
    n = int(day)
    return day + ("th" if 11 <= n % 100 <= 13 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th"))

def say_date(text):
    """'on 15 December' -> 'on the 15th of December'."""
    return re.sub(rf"\b(\d{{1,2}}) ({MONTHS})\b", lambda m: f"the {ordinal(m[1])} of {m[2]}", text)

DATED = [{**p, "spoken": say_date(p["spoken"]), "facts": [say_date(f) for f in p["facts"]]} for p in PAIRS]
DATED_TRAIN, DATED_TEST = DATED[:split], DATED[split:]
with_dates = [p for p in DATED_TEST if re.search(MONTHS, p["spoken"])]
print(say_date("The Maths exam is on 17 December."), "|", len(with_dates), "test pairs have a date")

dated = get_peft_model(fresh_model(), config)
train(dated, [encode(p) for p in DATED_TRAIN])
dated_score = score(dated, with_dates)
print(rewrite(dated, ["**Python exam:** 15 December"])[0])
```

## Common snags
- `device: cpu` with a "No GPU" message: the runtime isn't a T4. Change it, then **run from the top** (the session restarts).
- `OutOfMemoryError` on the T4: usually after running the classworks several times. Runtime → Restart session, run from the top. The classwork functions `del` their model, but old variables (`reloaded`, `dated`) still hold 2 GB each.
- The install cell asks to **restart the session**: do it, then run from the top (it means pip upgraded a library Colab had already loaded).
- CHECK 3 prints NOT YET and the loss stays near 0.85: the `labels` blank is wrong, or TODO 2's mask covers the answer too.
- CHECK 4 after under 80%: rerun TODO 1 to TODO 3 **in order**; running TODO 1 twice wraps the model in LoRA twice.
- `HTTPError` or a slow download in the load cell: Hugging Face is busy. Rerun the cell.
- Different numbers from a neighbour's: normal. GPUs round differently; scores move by a few percent.
