# Teacher notes · Week 6 Day 3 · The helper goes live

**Deck:** `week-6/class-3.html` (16 slides) · **Starter project:** `week-6/voice-agent/` (`bot.py`, README) · **Answers:** `week-6/voice-agent/bot_solution.py`
**Big idea:** Days 1 and 2 built the voice loop one clip at a time. Live, the microphone never stops, so listening, thinking and speaking overlap. Pipecat handles that: a **pipeline** of processors passing **frames**. Our LangChain agent becomes one processor. Then we add what only a live agent needs: interruptions, a smarter end of turn, ids that survive the ears, and a spoken yes before money moves.

There is no notebook today. Students edit `bot.py` on **their own laptops**.

## Before class

**Two days before:** send students the link to `week-6/voice-agent/README.md` and ask them to do its "Before class" part **at home**:
1. Install **uv**. It downloads Python 3.12 by itself, so students don't need Python installed.
2. Get the repository (git clone or the ZIP) and `cd Advgenai/week-6/voice-agent`.
3. Copy `.env.example` to `.env` and paste their **Groq** and **Deepgram** keys (the same two as Days 1 and 2).
4. Run `uv run check_setup.py`: every line should say `PASS`.

The first `uv run` downloads about **500 MB** and took about 4 minutes on a home connection. Thirty laptops doing it together on campus Wi-Fi will take most of the lesson, so it must happen at home.

Tell them to bring **headphones**. A wired pair is safest; Bluetooth headsets sometimes switch to a low-quality "call" mode.

**Your own checklist:**
- [ ] Week 6 is merged to `main`. The week page's **Starter project** button links to `main/week-6/voice-agent`.
- [ ] On the projector laptop: `uv run check_setup.py` passes, then `uv run bot_solution.py`. Open `http://localhost:7860/client` in **Chrome**, allow the microphone, and have one full conversation, including a payment ("I am S101. Pay my lab fee." then "yes").
- [ ] Plan your demo audio. The room has to hear the helper, but room speakers plus the laptop microphone makes the helper interrupt itself. Use a **headset microphone** and send the laptop's sound to the room speakers, or keep the volume low and speak close to the mic.
- [ ] Keep the terminal next to the browser on the projector: the metrics (slide 8) and the `VOICE-TO-VOICE` lines are printed there.
- [ ] Every student uses **their own** keys. One shared Groq key hits its rate limit within minutes with a class this size.
- [ ] Have a plan for students whose laptop can't install (locked-down work laptops, very old Windows): pair them with a neighbour.

## Timing

| Minutes | What | Slides |
|---|---|---|
| 0–15 | Clips to live; **everyone runs `bot_solution.py`** | 1–3 |
| 15–24 | Frames and the pipeline (TODO 1) | 4–5 |
| 24–30 | Ears and mouth (TODO 2) | 6 |
| 30–38 | Our agent as a processor (TODO 3) | 7 |
| 38–46 | Metrics and barge-in (demo) | 8–9 |
| 46–52 | Smart Turn (TODO 4) | 10 |
| 52–64 | Voice-safe ids (TODO 5), **first run of their own bot**, spoken yes (TODO 6) | 11–12 |
| 64–76 | Classwork 1 | 13 |
| 76–86 | Classwork 2 | 14 |
| 86–90 | Your call, wrap-up | 15–16 |

Students' own `bot.py` can't answer until TODOs 1 to 5 are filled: the blanks in `bot()` fail when the browser connects, and the ones in `reply()` fail on the first question. Until slide 11, demo with `bot_solution.py` on the projector, and let students run the solution if they want to hear a feature.

## What to say, slide by slide

### Slide 1 · Title (0–1 min)
> "Two days of clips: record, then transcribe, then think, then speak. Today the helper goes live: your microphone, in your browser, in real time. Same brain."

### Slide 2 · Three things at once (1–4 min)
> "Live, the microphone keeps sending audio while the helper thinks and while it talks. You could write that with threads and queues. Pipecat is an open-source framework that already did: streaming ears and mouth, voice detection, turn-taking, interruptions. It does the plumbing. The brain stays ours."

### Slide 3 · Hear the finished bot first (4–15 min)
Everyone runs `check_setup.py`, then `bot_solution.py`, and has one exchange. Walk the room. Most problems here are a missing `.env`, the microphone permission, or no headphones (see "What goes wrong live"). Once most of the room is talking to it, say "Ctrl+C, open `bot.py`" and move on. Don't wait for the last laptop: a neighbour can share.

### Slide 4 · Everything is a frame (15–19 min)
> "Pipecat has one idea. Everything is a **frame**: 20 ms of audio, a transcript, 'the user's turn is over', a piece of the answer, 'stop talking now'. A **processor** gets a frame, does its one job and pushes frames on. A pipeline is a list of processors."

Point at `LLMContextFrame`: "that's the one our agent waits for. It means the student has finished."

### Slide 5 · The pipeline (19–24 min) · TODO 1
Answers: `user_aggregator`, `CampusAgent()`, `assistant_aggregator`.
> "Look where the assistant aggregator is: **after** the speaker. It writes down what was actually played. Interrupt the helper halfway, and the sentences you never heard never enter the history. Hold that thought until slide 9."

### Slide 6 · Ears and mouth (24–30 min) · TODO 2
Answers: `"nova-3-general"`, `KEYTERMS`, `"aura-2-thalia-en"`.
> "Same models as Day 1. The difference is that each one keeps a websocket open for the whole call, like your `stream_clip()` on Day 2, so words arrive while you are still talking."

Any Aura-2 voice works (`aura-2-andromeda-en`, `aura-2-apollo-en`, ...). Let students pick.

### Slide 7 · The agent as a processor (30–38 min) · TODO 3
Answers: `"model"`, `LLMTextFrame`.
Open `CampusAgent` in `bot_solution.py` on the projector and read `process_frame` and `reply` with the class:
> "Pipecat has its own LLM services, and they're fine for a bare model. We wrap the agent from Weeks 4 and 5 instead: same tools, same prompt, same human-in-the-loop middleware. Each piece of the answer goes on the moment the model writes it, and the TTS starts speaking at the first full sentence. That's Day 2's `voice_turn_streamed()`, done for you."

Likely question: *"Why skip the `tools` node?"* Its messages are tool results ("lab fee: Rs 800, pay by 15 January"). They're for the model to read, not for the student to hear.

### Slide 8 · Metrics (38–41 min)
Show the terminal on the projector after one question. The `📊 ... TTFB` lines are printed at DEBUG level, which the runner shows by default. `1.4 s` on the slide is an example: read your own.
> "On Day 1 you added the stages up. Here they overlap: the mouth starts while the brain is still writing. Compare your VOICE-TO-VOICE with your Day 1 total."

### Slide 9 · Barge-in (41–46 min)
Demo on the projector: ask "When is the machine learning exam, and what's in the timetable on Monday?" and talk over the answer. It stops at once.
> "Three things happened. Silero, the voice detector, heard you start. An interruption frame went through the pipeline: the audio queue was emptied and our `reply()` was cancelled mid-sentence. And because the assistant aggregator sits after the speaker, the history holds only the sentences you heard. Ask 'what were you saying?' and it knows where you stopped it."

Precisely: Deepgram's voice sends no word timings, so the cut is at a sentence. The sentence it was in the middle of counts as heard; the ones after it don't.

### Slide 10 · Smart Turn (46–52 min) · TODO 4
Answer: `LocalSmartTurnAnalyzerV3()`.
> "Day 2's punchline: no silence timer is right for both 'My exam is on... Thursday, I think' and 'Is the library open on Saturday?'. Smart Turn is a small open model, about 8 MB, that ships inside Pipecat and runs on your laptop's CPU. It listens to the last few seconds of your **voice**: the pitch drops at the end of a finished sentence and stays up in a pause."

It is also Pipecat's default. We write it out so students can see it and swap it in Classwork 1.

### Slide 11 · Voice-safe ids (52–57 min) · TODO 5
Answer: `clean_ids`.
Students' own bot can run from here (TODO 6 only matters when paying). Have them run `uv run bot.py` and say "I am S one zero one. Which books do I have?"
> "Two layers. Keyterms make the ears expect S101. When they still write 'S 101', `clean_ids()` fixes it in code, before the agent sees it. It's the Week 5 lesson again: don't hope the model copes; make sure."

### Slide 12 · A spoken yes (57–64 min) · TODO 6
Answers: `"yes"`, `"approve"`, `"reject"`.
> "Week 5 Day 4: `pay_fee` pauses the run until a person decides. Here, the person is the student, out loud. The helper reads back the amount, the item and the wallet, and only a clear yes pays. 'No', 'wait', 'hmm' and 'pay it' all reject. Why is 'pay it' unclear? It's an instruction, not an answer to 'shall I pay 800 rupees?'"

Test together: "I am S101. Pay my lab fee." then "yes", then a second payment and "no wait".

### Slide 13 · Classwork 1 (64–76 min)
Students try three end-of-turn rules: a 0.3 s timer, a 1.5 s timer and Smart Turn. They say the same two sentences each time and note whether they were cut off and the `VOICE-TO-VOICE` time. Expect:
- **0.3 s timer:** cuts "My exam is on..." in half; the helper answers a question nobody finished asking.
- **1.5 s timer:** waits through the pause, but every answer starts about a second later.
- **Smart Turn:** usually waits through the pause *and* answers the finished question quickly. Usually, not always: a very long pause still ends the turn.

### Slide 14 · Classwork 2 (76–86 min)
"Unclear" should ask again and stay paused, not cancel. The answer is below. The key point: return **without** clearing `self.paused`, so the next utterance is still treated as the answer.

### Slide 15 · Should this be interruptible? (86–88 min)
- **The payment question:** many teams make it uninterruptible. If the student talks over "800 rupees", they never heard the amount they're agreeing to.
- **A long list:** let them cut in. That's the point of barge-in.
- **Two people near the mic:** Pipecat can't tell voices apart by default. This is a real limit of kiosks and speakerphones.
- **Who speaks first:** our bot greets. On a phone line, people expect it; in an app with a button, maybe not.

### Slide 16 · Wrap-up (88–90 min)
> "The helper is live: a pipeline of frames, interruptions that keep the history honest, a turn model that listens to the voice, and money that only moves on a clear yes. Tomorrow is the last day: fine-tuning a small model with LoRA, in Colab. Switch your runtime to a T4 GPU before class."

## If you run late
Do slides 8 and 9 as one 4-minute demo. Make Classwork 1 a demo (you swap the rule on the projector; the class votes on whether it cut you off). Keep Classwork 2: it's the one that changes the payment flow.

## Answers

**TODO 1:** `user_aggregator`, `CampusAgent()`, `assistant_aggregator`. **TODO 2:** `"nova-3-general"`, `KEYTERMS`, `"aura-2-thalia-en"`. **TODO 3:** `"model"`, `LLMTextFrame`. **TODO 4:** `LocalSmartTurnAnalyzerV3()`. **TODO 5:** `clean_ids`. **TODO 6:** `"yes"`, `"approve"`, `"reject"`.

**Classwork 1** (one change in `bot()`, then restart the bot each time)
```python
turns = UserTurnStrategies(stop=[SpeechTimeoutUserTurnStopStrategy(user_speech_timeout=0.3)])   # then 1.5
turns = UserTurnStrategies(stop=[TurnAnalyzerUserTurnStopStrategy(turn_analyzer=LocalSmartTurnAnalyzerV3())])
```

**Classwork 2** (in `reply()`, at the top of the `if self.paused:` block, after `said = ...`)
```python
            if parse_yes_no(said) == "unclear":                    # ask again, and stay paused
                await self.push_frame(LLMFullResponseStartFrame())
                await self.push_frame(LLMTextFrame("Sorry, was that a yes or a no?"))
                await self.push_frame(LLMFullResponseEndFrame())
                return
```
Test: "I am S101. Pay my lab fee.", then "hmm?" (it asks again), then "yes" (one receipt).

## What goes wrong live

| Symptom | Cause and fix |
|---|---|
| The helper keeps interrupting itself | It hears its own voice through the speakers. Headphones, or turn the volume down. |
| The page loads, but nothing hears you | Microphone permission: the icon left of the address bar, then reload. On macOS, also System Settings → Privacy & Security → Microphone → Chrome. Check the right microphone is picked in the page. |
| `NameError: name '___' is not defined` when connecting | A blank is still empty. The bot prints how many at start-up. |
| `401` / `Unauthorized` in the log | A key in `.env` is wrong or has a space or quotes. `uv run check_setup.py` says which. |
| `address already in use` | An old bot is still running in another terminal. Ctrl+C it, or `uv run bot.py --port 7861`. |
| The first answer takes several seconds | The first connection loads Silero and Smart Turn and opens the Deepgram sockets. Later turns are faster. |
| Long silences, then an answer | Groq rate limit (429). The agent retries with back-off. Usually a shared key: everyone must use their own. |
| It answers before the student finishes | They're still on the 0.3 s timer from Classwork 1, or the pause was very long. |
| It asks "shall I pay?" twice | The model asked for confirmation itself before calling `pay_fee`, then our code asked again. Say yes twice. The prompt tells the model not to, but it sometimes does. |
| "S101" is heard as "as one oh one" and not fixed | `clean_ids()` knows "s", "es" and "ess". Add the new spelling to the pattern in `campus.py`: a good extension for fast students. |
| Safari or Firefox: no audio | Use Chrome. |
| Windows: Ctrl+C doesn't stop it | Press it again, or close the terminal. |
