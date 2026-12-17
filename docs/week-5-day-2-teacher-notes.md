# Teacher notes · Week 5 Day 2 · Observability: open the trace

**Deck:** `week-5/class-2.html` (15 slides) · **Notebook:** `week-5/class-2.ipynb` · **Answers:** `week-5/class-2_solution.ipynb`
**Big idea:** Day 1 asked "is this change safe to ship?" (evals, before). Today asks "it's live and a student complains: what did it actually do?" (traces, after).

## Before class (10 min)
- Run `class-2_solution.ipynb` top to bottom once with your own `GROQ_API_KEY`, so you have real traces to point at. Only ~15 agent runs, so rate limits rarely bite.
- Optional: set `LANGSMITH_API_KEY` and run the LangSmith cell, to show the same spans in a real tool (project `advgenai-week5`). Skip it if time is short; nothing depends on it.
- Have the Week 4 solutions ready on the Week 4 page (now linked) in case students ask about the assignment.

## Timing (90 min)

| Min | Slides | Notebook | What happens |
|---|---|---|---|
| 0–5 | 1–2 | Setup | Recap Day 1 (eval suite, gate). The complaint "it said Rs 1,500". The answer alone cannot say which of 6 steps broke. |
| 5–15 | 3–4 | Part 1 | Log vs metric vs trace. A span = one model or tool call with time, tokens, input, output, error. Walk the 6-span trace on slide 4. |
| 15–30 | 5 | Part 2 · TODO 1 | Build the `Tracer` callback. Key point: start and end events share a `run_id`; that is how you pair them. Link to Week 4's Meter (one event; this listens to five). |
| 30–37 | 6 | Part 3 · TODO 2 | `summarise(trace)`. Two lessons: time is in the models (tools ~0 ms), and input tokens **grow** on every call because each call re-reads the whole conversation. |
| 37–45 | 7–8 | Part 4 | Incident A (slow `get_timetable`, ~4 s: the server's fault, answer was right so Day 1's suite passed it). Incident B (`get_fee` errors repeatedly: a migration renamed keys to `exam_fee`; the tool's fault). |
| 45–55 | 9 | Classwork 1 | Students find the first wrong step themselves. |
| 55–65 | 10 | Part 5 · TODO 3 | Metrics: error rate, p50, p95, tokens per run, grouped by **version**. "When a metric jumps, first ask: what changed?" |
| 65–72 | 11–12 | Part 6 · TODO 4 | Flags without an expected answer (`tool_error`, `ungrounded`, `too_many_tools`, `crashed`), then alert rules. "An alert says when to look; the trace says where." |
| 72–82 | 13 | Classwork 2 | Cost alert on `handbook_helper`. |
| 82–87 | 14 | Your call | Pairs discuss what to store (privacy, sampling, retention). |
| 87–90 | 15 | Wrap-up | Complaint → trace → first wrong span → whose fault. Tomorrow: retries, fallbacks, prompt injection, redaction. |

If you run late, cut the LangSmith demo and shorten Part 5's explanation; keep both classworks.

## Classwork answers

**Classwork 1: find the first wrong step**
- Trace `mystery_helper` on "I am student S101. How much do I pay in total: the exam fee plus my library fine?" and `show()` it.
- First wrong span: `check_loans`, output `S101 has no books on loan.`
- `bad_tool = "check_loans"`, `fault = "tool"`. The model used the data correctly; the data was wrong.
- The bug: `.lower()` turns `S101` into `s101`, which isn't a key.
- Push students to **not read the tool's code first**. The skill is reading the trace.
- Early finishers: fix `check_loans_today`, retrace, and name the Day 1 eval case that would have caught it (`fine-s101`, answer must contain 1700).

**Classwork 2: cost alert**
```python
baseline = metrics([t for t in TRACE_LOG if t["version"] == "v1"])["tokens_per_run"]
MY_RULES = ALERT_RULES + [("tokens 50% above v1", "tokens_per_run", 1.5 * baseline)]
for q in TRAFFIC[:3]:
    traced_run(handbook_helper, q, version="v1-handbook")
handbook_traces = [t for t in TRACE_LOG if t["version"] == "v1-handbook"]
fired = check_alerts(metrics(handbook_traces), MY_RULES)
```
Why so many tokens: the handbook is in the system prompt, and every model call re-reads it (Part 3).

## Discussion prompts and what good answers sound like
- **Incident B, which flag/alert?** `tool_error` flags it at once; the error-rate alert (>5%) fires first in production.
- **One metric on the wall?** Usually p95 latency or error rate. Accept any with a reason; push back on "average latency" (averages hide the slow ones).
- **What could go wrong keeping traces?** Questions contain names, emails, phone numbers; tool outputs hold fees, loans, grades. Answers: redact before storing (Day 3), sample (1 in 10 loses rare bugs), set retention and limit who can read.

## Common snags
- Spans never close or show up twice: they paired start/end by something other than `run_id`.
- p95 equals the max on small samples: expected with 8 runs; say so.
- `ungrounded` flag misfires on numbers in the question: the rule allows numbers from the question **or** tool outputs.
- `RateLimitError`: wait a minute and rerun the cell; the notebook already retries.

## Lines worth saying out loud
- "Your eval suite passed Incident A. Evals check answers; traces check how you got there."
- "Fix the thing that broke. If the tool's data is wrong, don't touch the prompt."
- "Every flagged trace is a free eval case for Day 1's gate."
