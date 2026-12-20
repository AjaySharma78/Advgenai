# Week 6, Day 3: the campus helper, live

The helper from Weeks 4 and 5 answers out loud, in your browser, in real time. [Pipecat](https://docs.pipecat.ai) does the ears, the mouth and the turn-taking. The brain is still our LangChain agent.

This runs **on your laptop**, not in Colab: a live microphone needs a program that keeps running.

## Before class (about 15 minutes, at home)

1. **Install uv.** It installs the right Python for you, so you do not need to install Python yourself.
   - macOS or Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`
   - Windows (PowerShell): `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`

   Close the terminal and open a new one, then check that `uv --version` prints a version.
2. **Get this folder.** Either `git clone https://github.com/AjaySharma78/Advgenai.git`, or download the zip from the repository page (green **Code** button, then **Download ZIP**) and unzip it. Then:
   ```
   cd Advgenai/week-6/voice-agent
   ```
3. **Add your two keys.** Copy `.env.example` to a new file named `.env`, then paste your Groq key (console.groq.com) and your Deepgram key (console.deepgram.com) after the `=` signs.
4. **Check everything:**
   ```
   uv run check_setup.py
   ```
   The first run downloads Python 3.12 and the libraries (about 500 MB, a few minutes). Every line should say `PASS`.

**Without uv:** you need Python 3.11, 3.12 or 3.13. Make a virtual environment, then install with pip:
```
python3 -m venv .venv
source .venv/bin/activate          (Windows: .venv\Scripts\activate)
pip install -r requirements.txt
python check_setup.py
```
After that, type `python` wherever this page says `uv run`.

## In class

```
uv run bot.py
```
Wait for `Bot ready!`, then open **http://localhost:7860/client** in Chrome. Allow the microphone, click **Connect** and talk. **Wear headphones**: without them, the helper hears itself and interrupts itself. Stop the bot with **Ctrl+C**.

`bot.py` has blanks (`___`) for you to fill, numbered TODO 1 to 6 in the order of the slides. If you are stuck, `uv run bot_solution.py` runs the finished bot.

| File | What it is |
|---|---|
| `bot.py` | the voice pipeline, with blanks: **you edit this one** |
| `bot_solution.py` | the same file, finished |
| `campus.py` | the college data, the 8 tools (with `pay_fee`), the voice prompt, `clean_ids()` and `parse_yes_no()`. Nothing to fill in. |
| `check_setup.py` | the before-class check |

## What to try

- Ask *"When is the machine learning exam?"*, then interrupt the answer halfway: it stops at once.
- Say your id in pieces: *"I am S one zero one. Which books do I have?"*
- *"My exam is on... Thursday, I think."* Pause in the middle: does it wait for you?
- *"I am S101. Pay my lab fee."* It asks first. Try *"yes"*, *"no wait"* and *"hmm"*.
- Read the terminal: each service logs its time to first byte (`TTFB`), and `VOICE-TO-VOICE` is the time from the end of your turn to the first sound.

## If something goes wrong

| What you see | What to do |
|---|---|
| `NOT YET` in `check_setup.py` | do what the line under it says |
| The page loads but nothing hears you | allow the microphone: click the icon on the left of the address bar, then reload. On macOS also check System Settings, Privacy & Security, Microphone, for Chrome. |
| The helper keeps interrupting itself | wear headphones, or turn the speaker volume down |
| `address already in use` / port 7860 | an old bot is still running: stop it with Ctrl+C, or run `uv run bot.py --port 7861` and open that port instead |
| `401` or `Unauthorized` in the log | a key in `.env` is wrong or has a space; run `uv run check_setup.py` |
| `NameError: name '___' is not defined` when you connect | a blank is still empty; the warning at start-up says how many |
| The first answer is slow | normal: the first connection loads the speech models; later turns are faster |
| Nothing works in Safari or Firefox | use Chrome |
