# Teacher notes · Week 6 Day 1 · The helper learns to talk

**Deck:** `week-6/class-1.html` (16 slides) · **Notebook:** `week-6/class-1.ipynb` · **Answers:** `week-6/class-1_solution.ipynb`
**Big idea:** a voice agent is the agent we already have, with **ears** (speech to text) in front and a **mouth** (text to speech) behind. Build each piece by hand over plain HTTP, put them in a loop, and time every stage. The stages add up, so the loop is slow: Day 2 fixes that.

**Before class:**
- Tell students the day before: make a free **Deepgram** account (console.deepgram.com, $200 free credit) and save the key as `DEEPGRAM_API_KEY` in Colab Secrets next to `GROQ_API_KEY`, both with Notebook access on. Ask them to bring **headphones**: 30 laptops talking at once is chaos.
- Run `class-1_solution.ipynb` once with both keys. Note your own numbers from CHECK 5 and Classwork 1 (ms per stage), so you can compare out loud.
- Test Part 7 (the microphone) in the browser you will project from. Chrome asks for microphone permission the first time.
- The clips are downloaded from the repository's `main` branch. If Week 6 is not merged yet, the download cell fails: merge first.

## Timing

| Minutes | What | Slides |
|---|---|---|
| 0–10 | The week, the cascade, cascade vs speech to speech | 1–4 |
| 10–20 | What a computer hears (TODO 1) | 5 |
| 20–35 | Ears and mouth (TODO 2, 3) | 6–7 |
| 35–50 | Written for the ear (TODO 4) | 8–9 |
| 50–70 | The loop, latency, Classwork 1 | 10–12 |
| 70–82 | Round trip, Classwork 2 | 13 |
| 82–90 | Talk to it yourself, talk about it, wrap-up | 14–16 |

## What to say, slide by slide

### Slide 1 · Title (0–1 min)
> "Last week we made the campus helper safe to launch. This week it learns to talk. Same helper, same tools, same defences: we add ears and a mouth."

### Slide 2 · The week (1–3 min)
Walk the four days. Point out Day 3 runs on **their laptops** (Python 3.11+ and uv installed before Thursday's class), and Day 4 needs a Colab **GPU**.

### Slide 3 · The cascade (3–6 min)
> "Three models in a row. Ears turn audio into text. The brain is the agent you built in Weeks 4 and 5, untouched. The mouth turns text back into audio. What's new isn't intelligence, it's **time**: in a chat window, 3 seconds of 'thinking' is fine. On a call, 3 seconds of silence makes people say 'hello?'"

### Slide 4 · Cascade vs speech to speech (6–10 min)
> "There's another design: one model that hears and talks, like OpenAI's Realtime or Gemini Live. Faster, and it hears tone of voice. But you give up your agent, your tools, your Week 5 defences, and your ability to read and guard the text in the middle. Most production voice agents today are still cascades."

Likely question: *"Why not use the speech-to-speech model, then?"* Because you can't swap a piece or put middleware between the steps. Worth knowing about, and worth trying in your own time.

### Slide 5 · A list of numbers (10–20 min) · TODO 1
Play the clip. Then show the first 10 samples:
> "That's what the ears receive: numbers, 16,000 a second. 16 kHz is enough for speech; phones use 8. Each one is 2 bytes, so one second of speech is 32 KB."

Answers: `rate`, `2`. Let them run the waveform cell and point at the gap after "lab fee,": "a person knows the question isn't finished. On Day 2 we'll see a computer has to guess."

### Slide 6 · Ears (20–28 min) · TODO 2
> "No library. One HTTP POST: the audio bytes in the body, the key in a header, the model in the URL."

Answers: `"nova-3"`, `"/listen"`, `"transcript"`. After CHECK 2, run the words cell and show the times and confidences: "the times are tomorrow's lesson; the confidence is Thursday's."

### Slide 7 · Mouth (28–35 min) · TODO 3
Answers: `"/speak"`, `24000`, `"text"`. When it plays:
> "Look at the two numbers: first byte and last byte. The first byte is when a player could start. Today we wait for the last one. Remember that gap."

### Slide 8 · For the ear (35–40 min)
Run the "text helper" cell **with sound on the projector**. It usually reads a list or a table of fees aloud. Let it play to the end: the class gets the point faster than from any slide.

### Slide 9 · A prompt asks, code makes sure (40–50 min) · TODO 4
The blanks are **sentences in their own words**: any rules that pass CHECK 4 are right. If one answer still fails `speakable()`, ask them to read which problem it printed and add a rule for it.
> "Same lesson as Week 5 Day 3: a prompt is a request. `for_speech()` runs on every answer in code, so even when the model writes 'Rs 800', the student hears '800 rupees'."

### Slide 10 · The loop (50–55 min) · TODO 5
Answers: `transcribe(path)`, `think(agent, heard["text"], history)`, `speak(for_speech(reply["answer"]))`. Read the `ms` dict from CHECK 5 out loud. The timeline on the slide is an example; their numbers will differ.

### Slide 11 · People answer in 0.2 s (55–58 min)
> "Between people the gap is about a fifth of a second. Under a second feels natural for an agent. We're at two or more, because each stage waits for the last one to finish completely."

### Slide 12 · Classwork 1 (58–70 min)
Expect `llm` to be the slowest on average: a question that needs a tool is **two** model calls. If someone gets `tts` slowest, ask them to compare `tts_first_byte` with `tts`: the mouth started sending audio long before the end.

### Slide 13 · Classwork 2 (70–82 min)
> "How do you test ears without 50 people? Let the mouth say it and the ears write it down. It won't catch accents or noise, but it catches the words your system always gets wrong: names, ids, numbers."

Results vary between runs and voices, which is part of the lesson. If all four sentences come back the same, have them try their own: their name, a phone number, "S one oh one".

### Slide 14 · Now break it (82–86 min)
Only in Colab. Ask two or three students to try the four cases and report **which stage** failed. "Stop to think" usually gets cut off or answered half-way: that's tomorrow.

### Slide 15 · Voice or screen? (86–88 min)
- **Exam timetable**: screen. Six dates read aloud are forgotten by the fourth.
- **Library open?**: voice, walking across campus.
- **Pay a fee**: voice is risky without a read-back and a clear "yes" (Day 3); best with a screen too.
- **A student who can't see the screen**: voice, every time. Accessibility is a real reason to build this.

### Slide 16 · Wrap-up (88–90 min)
> "Ears, brain, mouth, and a stopwatch. It works, but it's slow and it can't tell when you've finished. Tomorrow: turns and speed. Two of our four clips are traps."

## If you run late
Skip Part 7 (the microphone) and Challenge mentions; do Classwork 2 as a demo on the projector instead of solo.

## Classwork answers
**TODO 1:** `rate`, `2`. **TODO 2:** `"nova-3"`, `"/listen"`, `"transcript"`. **TODO 3:** `"/speak"`, `24000`, `"text"`. **TODO 4:** any three rules (length, no markdown, amounts as words). **TODO 5:** see slide 10.

**Classwork 1**
```python
def latency_table(paths):
    rows = []
    for path in paths:
        ms = voice_turn(path)["ms"]
        rows.append(ms)
        print(f"{os.path.basename(path):24} stt {ms['stt']:5}  llm {ms['llm']:5}  tts {ms['tts']:5}  total {ms['total']:5}")
    average = {stage: round(sum(row[stage] for row in rows) / len(rows)) for stage in ["stt", "llm", "tts", "total"]}
    print("average", average)
    return max(["stt", "llm", "tts"], key=lambda stage: average[stage])

slowest = latency_table([f"audio/{name}.wav" for name in CLIPS[:3]])
```

**Classwork 2**
```python
def words(text):
    return re.sub(r"[^a-z0-9 ]", "", text.lower()).split()

def round_trip(text, keyterms=()):
    with open("trip.wav", "wb") as f:
        f.write(speak(text)["audio"])
    heard = transcribe("trip.wav", keyterms)["text"]
    return {"sent": text, "heard": heard, "same": words(text) == words(heard)}
```

## Common snags
- `HTTPError: 401` from Deepgram: the key is missing, wrong, or Notebook access is off. Rerun the keys cell after fixing it.
- `KeyError: 'DEEPGRAM_API_KEY'`: the keys cell printed `found: False`. Same fix.
- No sound: the player shows but is silent. Check the laptop volume, then the browser tab isn't muted.
- `HTTPError: 404` in the clips cell: Week 6 isn't on `main` yet, so the clips can't be downloaded.
- The microphone cell hangs: the browser is waiting for permission (look for the icon in the address bar), or the student is not on Colab.
- `RateLimitError`: Classwork 1 makes 6 or more model calls; wait a minute and rerun.
