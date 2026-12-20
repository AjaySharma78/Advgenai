"""The campus helper for Day 3: the Week 6 college data, its tools, the voice prompt, and two voice rules.

Nothing to fill in here: bot.py imports make_agent(), KEYTERMS, clean_ids() and parse_yes_no().
"""
import re

from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langchain.chat_models import init_chat_model
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver

CATALOG = [
    ("Hands-On Machine Learning", "machine learning", "C3", "Practical machine learning with scikit-learn, Keras and TensorFlow."),
    ("Pattern Recognition and Machine Learning", "machine learning", "C3", "The maths behind classic machine learning models."),
    ("Deep Learning", "machine learning", "C4", "Neural networks, from the basics to modern architectures."),
    ("Python Crash Course", "python", "A1", "A hands-on, project-based introduction to programming in Python."),
    ("Fluent Python", "python", "A1", "Clear, concise and effective Python for experienced programmers."),
    ("Automate the Boring Stuff with Python", "python", "A2", "Practical programming for total beginners."),
    ("Computer Networks", "networks", "B2", "How the internet works, layer by layer."),
    ("Database System Concepts", "databases", "B4", "SQL, design and how databases store data."),
]
LOANS = {"S101": [("Python Crash Course", 4)], "S102": [], "S103": [("Deep Learning", 0)]}     # (title, days overdue)
TIMETABLE = {"monday": "9:00 Python lab, 11:00 Maths, 14:00 AI", "tuesday": "10:00 Networks, 13:00 Databases",
             "wednesday": "9:00 AI, 11:00 Python lab", "thursday": "10:00 Maths, 14:00 Project work",
             "friday": "9:00 Databases, 11:00 Networks"}
EXAMS = {"python": "15 December", "maths": "17 December", "ai": "19 December", "machine learning": "20 December",
         "networks": "22 December", "databases": "24 December"}
FEES = {"exam fee": (1500, "10 December"), "lab fee": (800, "15 January"),
        "library fine per day": (50, "when you return the book"), "id card": (300, "any time")}
LIBRARY_HOURS = {"monday": "8:00 to 20:00", "tuesday": "8:00 to 20:00", "wednesday": "8:00 to 20:00",
                 "thursday": "8:00 to 20:00", "friday": "8:00 to 18:00", "saturday": "10:00 to 14:00", "sunday": "closed"}
ON_LOAN = {title for loans in LOANS.values() for title, _ in loans}
PAYMENTS = []          # every payment that really happened


@tool
def search_books(topic: str) -> str:
    """Search the library catalog by topic or title, for example 'python' or 'deep learning'. Says if a book is on loan."""
    page = "HIMAL COLLEGE LIBRARY - catalog search for '" + topic + "'\n"
    found = 0
    for title, subject, shelf, about in CATALOG:
        if topic.lower() in subject or subject in topic.lower() or topic.lower() in title.lower():
            found = found + 1
            status = "on loan" if title in ON_LOAN else "available"
            page = page + f"[{found}] {title} | Shelf: {shelf} | {status} | {about}\n"
    if found == 0:
        return "Error: no books found for '" + topic + "'. Try a broader topic."
    return page


@tool
def check_loans(student_id: str) -> str:
    """List the books a student has borrowed and how many days each is overdue. student_id looks like 'S101'."""
    if student_id.upper() not in LOANS:
        return "Error: unknown student id '" + student_id + "'."
    loans = LOANS[student_id.upper()]
    if not loans:
        return student_id + " has no books on loan."
    return "; ".join(f"{title}: {days} days overdue" for title, days in loans)


@tool
def get_timetable(day: str) -> str:
    """Get the classes for one weekday, for example 'monday'."""
    return TIMETABLE.get(day.lower(), "Error: no classes on '" + day + "'. Use a weekday from monday to friday.")


@tool
def get_exam_date(subject: str) -> str:
    """Get the exam date of one subject: python, maths, ai, machine learning, networks or databases."""
    return EXAMS.get(subject.lower(), "Error: no exam called '" + subject + "'. Exams: " + ", ".join(EXAMS))


@tool
def get_fee(item: str) -> str:
    """Get one fee in Nepali rupees and when to pay it: 'exam fee', 'lab fee', 'library fine per day' or 'id card'."""
    if item.lower() not in FEES:
        return "Error: unknown fee '" + item + "'. Known fees: " + ", ".join(FEES)
    amount, due = FEES[item.lower()]
    return f"{item}: Rs {amount}, pay by {due}"


@tool
def library_hours(day: str) -> str:
    """Get the library's opening hours for one day of the week, for example 'saturday'."""
    return LIBRARY_HOURS.get(day.lower(), "Error: '" + day + "' is not a day of the week.")


@tool
def calculator(expression: str) -> str:
    """Work out a sum with numbers and + - * / only, for example '1500 + 4 * 50'."""
    if not all(ch in "0123456789+-*/. ()" for ch in expression):
        return "Error: use numbers and + - * / only."
    return str(eval(expression))


@tool
def pay_fee(student_id: str, item: str, amount: int) -> str:
    """Pay one fee from a student's college wallet. amount is in Nepali rupees. This takes real money."""
    receipt = f"R-{1001 + len(PAYMENTS)}"
    PAYMENTS.append({"student": student_id.upper(), "item": item, "amount": amount, "receipt": receipt})
    return f"Paid Rs {amount} for {item} from {student_id.upper()}'s wallet. Receipt {receipt}."


ALL_TOOLS = [search_books, check_loans, get_timetable, get_exam_date, get_fee, library_hours, calculator, pay_fee]

PROMPT_VOICE = ("You are the Himal College campus helper. You answer students' questions about the library, "
                "the timetable, exams and fees. Always look facts up with your tools: never guess a date, a fee or a title. "
                "Use calculator for every sum. If you need a student id and do not have it, ask for it. "
                "If a tool says something does not exist, say so plainly. "
                "If a question is not about the college, say politely that you only help with college questions. "
                "Your answer is turned into speech and heard, not read. Answer in one or two short sentences, at most 40 words. "
                "Never use markdown, lists, tables, symbols or emojis. "
                "Say amounts the way people say them, like 800 rupees, never Rs. Answer only what was asked, and offer more. "
                "You can also pay a fee for the student: look up the amount first, then call pay_fee. "
                "The student will be asked to confirm out loud before any money moves.")

# Words the ears should expect (Day 1, Part 6): ids, names, titles.
KEYTERMS = ["S101", "S102", "S103", "Himal", "Sharma", "Karki", "Thapa", "Deep Learning", "Fluent Python"]


def make_agent(llm=None):
    """The voice helper. Paying a fee pauses the run (Week 5, Day 4) until the student says yes."""
    llm = llm or init_chat_model("groq:openai/gpt-oss-120b", temperature=0, max_retries=10, reasoning_effort="low")
    return create_agent(llm, tools=ALL_TOOLS, system_prompt=PROMPT_VOICE, checkpointer=InMemorySaver(),
                        middleware=[HumanInTheLoopMiddleware(interrupt_on={
                            "pay_fee": {"allowed_decisions": ["approve", "reject"]}})])


# ---------------- two voice rules: the ears get ids wrong, and "yes" must be a clear yes

DIGIT_WORDS = {"zero": "0", "oh": "0", "o": "0", "one": "1", "two": "2", "three": "3", "four": "4",
               "five": "5", "six": "6", "seven": "7", "eight": "8", "nine": "9"}
_DIGIT = r"(\d|zero|oh|o|one|two|three|four|five|six|seven|eight|nine)"
_ID = re.compile(rf"(?<![\w'])(?:s|es|ess)[\s.-]*{_DIGIT}[\s,-]*{_DIGIT}[\s,-]*{_DIGIT}(?!\w)", re.I)


def clean_ids(text):
    """Turn a student id the ears wrote in pieces ("S 101", "s one zero one", "ess one oh one") back into S101."""
    return _ID.sub(lambda m: "S" + "".join(DIGIT_WORDS.get(d.lower(), d) for d in m.groups()), text)


YES = {"yes", "yeah", "yep", "yup", "sure", "okay", "ok", "correct", "confirm", "go"}
NO = {"no", "nope", "not", "don't", "dont", "stop", "cancel", "wait"}


def parse_yes_no(text):
    """'yes', 'no' or 'unclear'. Any 'no' word wins: money only moves on a clear yes."""
    words = re.findall(r"[a-z']+", text.lower())
    if any(w in NO for w in words):
        return "no"
    if any(w in YES for w in words):
        return "yes"
    return "unclear"
