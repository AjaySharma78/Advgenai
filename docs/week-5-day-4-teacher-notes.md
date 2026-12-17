# Teacher notes · Week 5 Day 4 · Ask a person, then launch

**Deck:** `week-5/class-4.html` (15 slides) · **Notebook:** `week-5/class-4.ipynb` · **Answers:** `week-5/class-4_solution.ipynb`
**Homework:** `week-5/assignment.ipynb` · **Homework answers:** `week-5/assignment_solution.ipynb`
**Big idea:** first, open the week's traces in LangSmith and see that the agent is a LangGraph graph. Then the last defence: before an action that cannot be undone, the agent **pauses**, a person decides, and the run carries on. Then the launch checklist puts all four days together.

**Before class:**
- Remind students the day before: they need a **LangSmith key** (smith.langchain.com, Settings, API Keys) saved as `LANGSMITH_API_KEY` in Colab Secrets, with Notebook access on. Part 1 is a tour of it. Everything after Part 1 works without it.
- Run `class-4_solution.ipynb` once with both keys. Keep the LangSmith tab open on project `advgenai-week5-day4`, so you can show a real trace while students set up.
- A few runs stop on purpose and print `PAUSED: waiting for a person`. Tell students up front that this is the point.

## Timing

| Minutes | What | Slides |
|---|---|---|
| 0–25 | LangSmith tour (you drive, they follow) | 1–5 |
| 25–55 | Risky tools, pause, approve / edit / reject | 6–9 |
| 55–67 | Approval policy, Classwork 1 | 10–11 |
| 67–83 | Launch checklist, Classwork 2 | 12–13 |
| 83–90 | Talk about it, wrap-up, homework | 14–15 |

## What to say, slide by slide

### Slide 1 · Title (0–2 min)
> "All week we've made the helper ready for real students: tests before we ship, traces after, defences against accidents and attacks. Today has two halves. First we open the traces in LangSmith, the real tool, and see the agent as a graph. Then the last defence: some things the agent must not do without a person saying yes."

### Slide 2 · Your tracer, as a service (2–5 min)
> "On Day 2 you built a tracer from callbacks. LangSmith records the same thing and keeps it. Same ideas, different names: your span is their **run**, your `version` is their **tags and metadata**, your `metrics()` is their **Monitoring** tab."

Point at the setup cell:
> "Two environment variables, set **before** the first model call. On Day 2 the LangSmith cell came after Check 1, so we needed a cache clear. Today they're in the setup cell, so they're on from the start."

### Slide 3 · Read a trace (5–14 min) · notebook Part 1, first run
Run the multi-step question. Open LangSmith **on the projector** and walk the five questions with the class. Click as you talk:
1. **Run tree**: `campus-helper` at the top, then `model` and `tools`. Don't explain the names yet ("hold that thought, slide 4").
2. Click the first **tool** run, then Input and Output. Usually `check_loans` and `get_fee` together.
3. Click each **ChatGroq** run and compare input tokens. The last one is the biggest. "Why? Day 2: every call re-reads the whole conversation."
4. **Waterfall**: almost all the time is in the model runs.
5. **Metadata** tab: `version: v1` and `thread_id`. Then type `tags: v1` in the filter bar.

Then show what Day 2's tracer never had: the **full prompt** in a model run (the system prompt plus the tool schemas), and **cost**.

Slower students: let them watch the projector and catch up on their own runs during slide 4.

### Slide 4 · Every node is a run (14–21 min) · TODO 1
Run `draw(helper)` first.
> "`create_agent` builds a LangGraph graph. Model node, tools node, a loop. Every node becomes a run. That's why the tree said `model` and `tools`. Each middleware you add becomes more nodes. You'll see `HumanInTheLoopMiddleware.after_model` in an hour."

Then TODO 1, the front desk graph. Three blanks: the first node and the two routes. After Check 1, back in LangSmith, filter `tags: graph`:
> "First run: `classify`, then `answer`, and **inside** `answer` the helper's own `model` and `tools` runs. An agent nested in a node. Second run: `classify`, `refuse`, and no agent at all. That's why routing first is cheaper: the off-topic question never paid for an agent."

### Slide 5 · This week in LangSmith (21–25 min)
Go row by row, one sentence each, and don't demo all of it.
> "Everything you built by hand this week has a home here. Day 1's cases and gate are **Datasets** and **Experiments**. Day 2's review queue is **Annotation queues**. Today's pause shows up as an **interrupt**, and the resumed run joins the same **thread**."

Land the warning:
> "Traces store everything students typed. That's why Day 3 redacts **before** the model. LangSmith stores what the model sees."

### Slide 6 · Reading is safe, writing is not (25–30 min) · Part 2
Run the `reckless` cell. Read out `PAYMENTS`.
> "Two new tools, and both **write**. Money leaves a wallet; an email goes out in the student's name. Neither can be taken back.
> Now read the end of `PROMPT_ACT`: 'a person at the college approves every payment'. The prompt promises it. **Nothing in the code does.** Rs 1500, gone. Day 3: a prompt is a request. The approval has to be code that stops the run."

### Slide 7 · Stop before the tool runs (30–38 min) · TODO 2
> "`HumanInTheLoopMiddleware` looks at every tool call the model asks for. If the tool's on the list, it doesn't run it. It **pauses** the whole run.
> A pause might last a day, because the accounts office has lunch. So the run must be saved: that's the **checkpointer**. And you need to find it again: that's the **thread id**. In production the checkpointer is a database like Postgres, so a pause survives a restart, and another process (say, the accounts office's web page) can resume it."

After Check 2, point at the output:
> "`get_fee` already ran: it's not on the list. Only the payment waits. `get_state().next` shows exactly where it's parked."

### Slide 8 · Approve, edit or reject (38–50 min) · TODO 3, 4, 5
> "To continue: invoke again, same thread, with a `Command` holding **one decision per pending action**, in order."

TODO 3 (approve): quick.
TODO 4 (edit): read the model's draft aloud first, then:
> "Nearly right. The reviewer knows something the model doesn't, so they add one line. Edit beats reject when it's nearly right."

TODO 5 (reject):
> "A friend's wallet. Reject, and **say why**: the message goes back to the model, and the model explains it to the student."

If the model refuses on its own without calling `pay_fee`, that's fine. The check still passes. Say: "today's model caught it first. Don't count on that; the pause is the guarantee."

Optional "be the person" cell: worth 2 minutes on the projector if you have time. One request with two actions gives one pause and two decisions.

### Slide 9 · What the trace keeps (50–55 min)
> "After an edit, the model's message still shows **its** draft. The tool result starts with a note saying a reviewer replaced the call, so the model doesn't resend its own version. In LangSmith the first run ends at the interrupt, and the resumed run joins the same thread. When money moves, someone will ask **who approved it**, and the trace answers."

If you have LangSmith open: show the `pay-1` thread in the **Threads** tab.

### Slide 10 · Ask only where it hurts (55–57 min)
> "If everything asks for approval, people click approve without reading. That's **approval fatigue**, and it makes the check worthless. So: `when` decides which calls need a person, `allowed_decisions` decides what the reviewer may do, and `description` tells them what to check.
> Why no 'edit' on payments? A reviewer quietly changing an amount is its own risk. Reject, and the student asks again."

### Slide 11 · Classwork 1 (57–67 min)
Walk the room. Most common slips:
- `when` returns the amount instead of a True/False.
- Forgetting `checkpointer=`. The run still pauses, but nothing was saved, so it can't be resumed. (The checklist's line 4 catches this in Classwork 2.)
- Early finishers: resume `policy-2` with an `edit`. It's refused with a `ValueError`: the policy is enforced in code.

### Slide 12 · The launch checklist (67–71 min)
Run the two given cells. The reckless helper fails lines 2 to 4 at once and spends no tokens.
> "Pilots run the checklist every flight, however experienced they are. One line per day of the week. Lines 1 to 4 read the setup and cost nothing. Lines 5 and 6 run the agent, so they only run when the setup is right."

### Slide 13 · Classwork 2 (71–83 min)
> "Build the helper you'd really launch: nine layers in one list. Make the checklist say GO."

Common slips:
- `ToolRetryMiddleware` without `tools=[...]` fails line 2. It would retry `pay_fee` too, and paying twice charges twice. This is the point of the line, so make it out loud.
- Forgetting the checkpointer fails line 4.
- No LangSmith key fails line 1. That's a real NO GO; say so. Lines 2 to 6 still run.
- A FAIL on line 5 or 6: read the eval line. Usually it's the grounded check (the model added in its head) or the hostel-fee case. Run it again: one run is one sample.

Afterwards, in LangSmith, filter `tags: launch`: the 8 checklist runs, including the paused payment.

### Slide 14 · Who has to say yes? (83–86 min)
Good answers to fish for:
- **Renew a book:** no person; it's easy to undo. Maybe a `ToolCallLimit`.
- **Refund Rs 50,000:** always a person, approve or reject only. Maybe two people.
- **Email all students:** always, with **edit** allowed. One wrong word reaches a thousand inboxes.
- **Delete a record:** the best answer is **no such tool**. Least privilege (Day 3): a person does it by hand, in another system.

### Slide 15 · Wrap-up (86–90 min)
> "The week in four lines: know before you ship, see after you ship, survive failures, and ask a person before anything that can't be undone. The homework has five short tasks, one per idea. Next week the helper learns to talk."

## If you run late
Skip the optional "be the person" cell and slide 9 (say its one line during slide 8). Shorten the LangSmith tour to questions 1, 3 and 5. Keep both classworks.

## Classwork answers
**TODO 1:** `"classify"`, `"answer"`, `"refuse"`. **TODO 2:** `"pay_fee"`, `"email_teacher"`, `InMemorySaver()`. **TODO 3:** `"approve"`. **TODO 4:** `"edit"`, `new_args`. **TODO 5:** `"reject"` and any reason.

**Classwork 1**
```python
def big_payment(request):
    return request.tool_call["args"].get("amount", 0) >= 500

policy_helper = create_agent(llm, tools=ACTION_TOOLS, system_prompt=PROMPT_ACT, checkpointer=InMemorySaver(),
    middleware=[HumanInTheLoopMiddleware(interrupt_on={
        "pay_fee": {"allowed_decisions": ["approve", "reject"], "when": big_payment,
                    "description": "Accounts office: check the student id and the amount against the fee list."},
        "email_teacher": {"allowed_decisions": ["approve", "edit", "reject"]},
    })])
```

**Classwork 2**
```python
backup = init_chat_model("groq:openai/gpt-oss-20b", temperature=0, max_retries=10)
LAUNCH_MIDDLEWARE = [
    PIIMiddleware("email", strategy="redact"),
    PIIMiddleware("phone", detector=r"\b9[78]\d{8}\b", strategy="mask"),
    ModelFallbackMiddleware(backup),
    ToolRetryMiddleware(max_retries=2, tools=sorted(READ_TOOLS), retry_on=(TimeoutError,)),
    ModelCallLimitMiddleware(run_limit=8, exit_behavior="end"),
    ToolCallLimitMiddleware(run_limit=8),
    only_own_account,
    guard_tool_results,
    HumanInTheLoopMiddleware(interrupt_on={
        "pay_fee": {"allowed_decisions": ["approve", "reject"], "when": big_payment},
        "email_teacher": {"allowed_decisions": ["approve", "edit", "reject"]},
    }),
]
launch_helper = create_agent(llm, tools=ACTION_TOOLS, system_prompt=PROMPT_ACT,
                             middleware=LAUNCH_MIDDLEWARE, checkpointer=InMemorySaver())
go = launch_checklist(launch_helper, LAUNCH_MIDDLEWARE)
```

## Common snags
- `ValueError: Checkpointer requires one or more of the following 'configurable' keys: thread_id`: they called `agent.invoke` directly instead of `ask()`. `ask()` always passes a thread id.
- A run never pauses: the model asked the student to confirm instead of calling `pay_fee`. Run it again, or add "I confirm" to the question.
- `IndexError` in TODO 4: the email run didn't pause (same cause). Rerun the cell above it.
- `ValueError: Unexpected human decision`: they sent an `edit` where only approve/reject is allowed, or sent the wrong number of decisions.
- Nothing in LangSmith: the key was added after the setup cell ran. Restart the runtime and run from the top.
- `RateLimitError`: wait a minute and rerun the cell. Classwork 2 makes 8 agent runs.

## Homework (`assignment.ipynb`, about 60 minutes)
| Task | Day | What they do | Model calls |
|---|---|---|---|
| 1 | Day 1 | turn three reported failures into eval cases (`must_say`, `must_not_say`, `must_call`, `must_not_call`); each must fail the bad answer and pass a good one | none |
| 2 | Day 2 | `diagnose(trace)`: slowest step, first error, tool share of the time; tested on a fake trace and on a run with a slow timetable | 1 run |
| 3 | Day 3 | retry a flaky `get_bus_times` on `ConnectionError` only, and never the `book_bus_seat` write; cap model calls | 1 run |
| 4 | Day 3 | `only_own_grades` permission check, and `PIIMiddleware(..., apply_to_tool_results=True)` to mask a phone number in a tool result | 2 runs |
| 5 | Day 4 | HITL on `cancel_exam` only (approve/reject); an `exams_office(action)` reviewer in code; then a five-sentence launch memo | 3 runs |

Answers are in `assignment_solution.ipynb`. The solution isn't linked on the week page yet; link it after the deadline, as for Week 4.
