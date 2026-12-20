# Teacher notes · Week 6 Day 2 · Whose turn is it now?

**Deck:** `week-6/class-2.html` (15 slides) · **Notebook:** `week-6/class-2.ipynb` · **Answers:** `week-6/class-2_solution.ipynb`
**Big idea:** Day 1's loop had two problems. It only worked on files, because a microphone never says "I'm done". And it was slow, because every stage waited for the whole of the stage before. Parts 1 to 4 fix the first problem: find the silence, end the turn, and ask whether the words sound finished. Parts 5 and 6 fix the second: speak the first sentence while the rest is still being written.

**Before class:**
- Run `class-2_solution.ipynb` once with both keys. Write down your CHECK 3 output (when Deepgram ended each turn) and your Classwork 2 savings, so you can compare out loud.
- Part 3 opens a **websocket** to Deepgram. Some college networks block websockets. Test it on the classroom Wi-Fi, not only at home.
- Remind students: Day 3 runs **on their laptops**. Python 3.11+ and `uv` installed, the starter project downloaded, keys in a `.env`. Point them at `week-6/voice-agent/README.md` at the end of today's class.

## Timing

| Minutes | What | Slides |
|---|---|---|
| 0–5 | Two problems from Day 1 | 1–2 |
| 5–18 | A VAD from scratch (TODO 1), the pauses in the clips | 3–4 |
| 18–28 | Endpointing by silence (TODO 2) | 5 |
| 28–42 | Deepgram live over a websocket (TODO 3), what comes back | 6–7 |
| 42–50 | Does it sound finished? (TODO 4), the LLM check | 8 |
| 50–60 | Classwork 1: an end-of-turn rule | 9 |
| 60–70 | Speak sooner (TODO 5, 6) | 10–11 |
| 70–80 | Classwork 2: first sound, before and after | 12 |
| 80–85 | The latency budget, three models | 13 |
| 85–90 | Talk about it, wrap-up | 14–15 |

## What to say, slide by slide

### Slide 1 · Title (0–1 min)
> "Yesterday the helper learned to talk. Today it learns manners: when to start talking, and how to start sooner."

### Slide 2 · Two problems (1–5 min)
> "Yesterday we cheated. We gave it a file, and a file has an end. A microphone never stops: something has to decide 'they've finished, my turn'. And our loop took two seconds or more, because the mouth waited for the whole answer before saying a word."

### Slide 3 · VAD (5–12 min) · TODO 1
> "The first question, 50 times a second: is someone speaking? The simplest answer is loudness. Cut the audio into 20 ms frames, measure how loud each one is, and call it speech if it's within 30 dB of the loudest frame."

Answers: `1000`, `1`, `below_peak_db`. The common mistake is `axis=0`: that averages each **column**, so they get 320 numbers instead of 294. CHECK 1 expects 294 frames and 45 % speech.

### Slide 4 · The traps (12–18 min)
Run the `#`/`.` picture cell and read the pause list aloud:
> "Look at `pause_mid_sentence`. The student stops for 980 ms after 'My exam is on', thinking of the day. That's longer than many pauses **between** two sentences. Silence alone can't tell 'I'm thinking' from 'I'm done'."

### Slide 5 · Endpointing (18–28 min) · TODO 2
Answers: `0`, `frame_ms`, `silence_ms`. CHECK 2 prints the table that's on the slide: 4, 3, 2, 1 turns for `pause_mid_sentence` and 2 turns for `two_questions` at every timeout.
> "Pick a number. 300 ms: snappy, and it cuts her off after 'on'. 2 seconds: never cuts anyone off, and **every** answer, to everyone, starts 2 seconds late. No single timeout is right."

### Slide 6 · Live (28–36 min) · TODO 3
> "Now the real thing. One websocket stays open. We send 20 ms of audio every 20 ms, in real time, as if she were speaking into a microphone. Deepgram sends text back **while** she speaks."

Answers: `endpointing`, `"CloseStream"`, `"speech_final"`. Run CHECK 3 with sound on: the class hears the clip while the interim results print. Then run the 300 vs 1500 cell.
> "Same trade-off as your `find_turns()`. At 300 ms Deepgram ends the turn after 'My exam is on'. At 1500 it waits, and every answer pays that 1.5 s."

### Slide 7 · Signals (36–42 min)
Go down the table. The one to stress is `SpeechStarted`:
> "When this arrives while the helper is talking, the student is interrupting. Tomorrow, in Pipecat, that stops the helper mid-sentence."

Likely question: *"What's the difference between `speech_final` and `UtteranceEnd`?"* `speech_final` comes from Deepgram's endpointing: a silence of `endpointing` ms, judged on the audio. `UtteranceEnd` comes from the word timings: no new word for `utterance_end_ms`. It still works in a noisy room where the audio never goes quiet, so treat it as the backup.

### Slide 8 · Finished? (42–50 min) · TODO 4
> "People use the words as well as the silence. 'My exam is on...' isn't finished, however long the pause. 'Is the library open on Saturday?' is."

Answers: `",-–…"`, `NOT_LAST`. Point at the test `"My exam is on."` with a full stop: speech to text sometimes adds one, so the rule looks at the last **word**. Then run the LLM check and read the times:
> "Smarter, but a few hundred ms per check. So you run it **during** the silence, never after it. Tomorrow we use Smart Turn: a small model that listens to the **voice**, because your voice drops at the end of a statement."

### Slide 9 · Classwork 1 (50–60 min)
Three lines of code. Students who finish early: ask what the rule does with "Um, I want to" after 3 s of silence (it answers, which is right: the student is stuck).

### Slide 10 · Sooner (60–63 min)
> "Now problem 2. The model writes word by word. Aura-2 can say a sentence on its own. So why wait for the whole answer?"

### Slide 11 · Stream it (63–70 min) · TODO 5, 6
Answers: `"messages"`, `"model"`; then `buffer[:end.end()].strip()`, `buffer[end.end():]`, `buffer.strip()`.
> "Two filters. `stream_mode="messages"` gives you every token. Keep only the ones from the `model` node; the tool node's output is data the student shouldn't hear read out. Then cut the stream into sentences as they finish."

The code comment about "Dr. Karki" is worth one sentence: a simple splitter cuts after "Dr.". Abbreviations are a known shortcut.

### Slide 12 · Classwork 2 (70–80 min)
Expect: little saving on a one-sentence answer, a second or more on the long books question. If someone's saving is negative, it's noise: one run is one sample. Have them run it again.

### Slide 13 · Budget (80–85 min)
> "After today, the biggest piece left is the brain: which model, and how many calls. A tool question is two calls."

Run the three-model cell if there's time, or read your own numbers from before class. Stress the last column: check the **answers** too. A fast wrong answer is worse than a slow right one.

### Slide 14 · Who gets cut off? (85–88 min)
- **A stutter**: any short timeout cuts them off. A longer timeout, or a timeout that learns (Challenge 2).
- **The canteen**: the loudness VAD hears speech all the time, so the turn never ends. Silero (a trained VAD), or `UtteranceEnd` from the words.
- **A slow speaker**: same as the stutter. Smart Turn helps, because it listens to the voice, not the gap.
- **A list question**: the answer is long, so speaking sentence by sentence saves the most here.

### Slide 15 · Wrap-up (88–90 min)
> "Tomorrow, Pipecat does all of today's ideas for you: Silero for the VAD, Smart Turn for the end of turn, sentence streaming, and interruptions. On your laptop. Do the setup **tonight**: the README in the starter project."

## If you run late
Skip the LLM check in Part 4 (say the number: a few hundred ms) and the three-model comparison in Part 6. Do Classwork 2 as a demo on the projector.

## Classwork answers
**TODO 1:** `1000`, `1`, `below_peak_db`. **TODO 2:** `0`, `frame_ms`, `silence_ms`. **TODO 3:** `endpointing`, `"CloseStream"`, `"speech_final"`. **TODO 4:** `",-–…"`, `NOT_LAST`. **TODO 5:** `"messages"`, `"model"`. **TODO 6:** `buffer[:end.end()].strip()`, `buffer[end.end():]`, `buffer.strip()`.

**Classwork 1**
```python
def end_of_turn(text, silence_ms, short=500, long=2500):
    needed = short if sounds_finished(text) else long
    return "answer" if silence_ms >= needed else "wait"
```

**Classwork 2**
```python
def first_sound(path):
    ms = voice_turn(path)["ms"]
    day1 = ms["stt"] + ms["llm"] + ms["tts_first_byte"]
    return day1, voice_turn_streamed(path)["ms"]["first_sound"]

def compare(paths):
    savings = []
    for path in paths:
        day1, streamed = first_sound(path)
        savings.append(day1 - streamed)
        print(f"{os.path.basename(path):20} day 1 {day1:5} ms   streamed {streamed:5} ms   saved {day1 - streamed:5} ms")
    print("average saving:", round(sum(savings) / len(savings)), "ms")
    return round(sum(savings) / len(savings))
```

## Common snags
- CHECK 1 says 320 frames: `axis=0` in `frame_db()`. It must be `axis=1` (one number per **row**).
- Part 3 hangs or `InvalidStatus: 401`: the Deepgram key is wrong or Notebook access is off. A hang with no error usually means the network blocks websockets: try a phone hotspot.
- `SyntaxError: 'await' outside function` in Part 3: the student pasted the code into a `.py` file. `await` at the top of a cell only works in a notebook.
- CHECK 3 shows no interim results: `interim_results=true` was removed from the URL.
- `sentences()` never yields the last sentence: the third blank is missing, so a buffer with no trailing space is dropped.
- `RateLimitError` in Part 6: three models × three runs is a lot of calls on a free key. Wait a minute.
