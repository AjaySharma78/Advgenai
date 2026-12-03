# Deploy your MCP servers on Render

On your computer the servers live at `http://127.0.0.1:8000/mcp`: only your computer can reach them.
On Render they get an internet address, like `https://books-mcp.onrender.com/mcp`, so any app anywhere can use them:
Claude Code on another laptop, a classmate's agent, or a Colab notebook.

You deploy **two web services** from the same folder: the books server and the notes server.
(The third server, the LangChain docs, is already on the internet.)

## What the code already does for Render

| On Render | What the code does |
|---|---|
| Render gives the server a port in `PORT` and expects it on `0.0.0.0` | `if os.getenv("PORT"): mcp.run(transport="http", host="0.0.0.0", port=...)` |
| Anyone on the internet could find the address | if `MCP_TOKEN` is set, the server refuses every request without that password |
| Keys must not be in the code | `GOOGLE_API_KEY` and `MCP_TOKEN` are set in Render, not in a file |

## 1. Before you start

1. **The folder must be on GitHub.** Render deploys from a GitHub repository. Push this folder (with `qdrant_books/`).
   Never push your `.env` file (`.gitignore` already leaves it out).
2. **Make a password** for your servers, a long random text:
   ```
   python -c "import secrets; print(secrets.token_urlsafe(24))"
   ```
   Keep it secret, like a key.
3. **A Render account**: render.com (you can sign in with GitHub). The free plan is enough.

## 2. Deploy the books server

In the Render dashboard: **New** -> **Web Service** -> connect your GitHub repository, then fill in:

| Setting | Value |
|---|---|
| Name | `books-mcp` (your address becomes `https://books-mcp.onrender.com`; Render adds letters if the name is taken) |
| Root Directory | the folder's path inside the repository, for example `week-3/mcp-test` |
| Language | Python 3 |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `python books_server.py` |
| Instance Type | Free |

**Environment Variables** (on the same page, or later: the service -> **Environment** -> **Add variable**):

| Key | Value |
|---|---|
| `PYTHON_VERSION` | `3.14.10` (Render's default today, and tested with this folder; it keeps the version fixed later) |
| `GOOGLE_API_KEY` | your Google key (the server embeds each question) |
| `MCP_TOKEN` | your password from step 1 |

Click **Deploy Web Service**. The build takes a few minutes. It is ready when the log shows
`Uvicorn running on http://0.0.0.0:10000` and Render says the service is live.

## 3. Deploy the notes server

The same steps, with:

| Setting | Value |
|---|---|
| Name | `notes-mcp` |
| Start Command | `python notes_server.py` |
| Environment Variables | `PYTHON_VERSION` = `3.14.10` and `MCP_TOKEN` = the same password (no Google key needed) |

## 4. Test them from your computer

Add the addresses (with `/mcp` at the end) and the password to your `.env`:

```
BOOKS_URL=https://books-mcp.onrender.com/mcp
NOTES_URL=https://notes-mcp.onrender.com/mcp
MCP_TOKEN=your-password
```

Then:

```
python test_mcp.py http
```

You should see the same output as on your computer: the agent now uses servers on the internet.

**Claude Code** (an app on your computer, servers on the internet):
```
claude mcp add --transport http books https://books-mcp.onrender.com/mcp --header "Authorization: Bearer your-password"
claude mcp add --transport http notes https://notes-mcp.onrender.com/mcp --header "Authorization: Bearer your-password"
```

## Good to know (free plan)

| Fact | What it means for you |
|---|---|
| A free service **sleeps after 15 minutes** without requests | the first request after that takes **about a minute**; if a client gives up, run it again |
| 512 MB of memory | the books server uses about 300 MB: it fits |
| The disk is **wiped** when the service restarts, redeploys or sleeps | `notes.txt` on Render is lost each time. A real app keeps notes in a database |
| 750 free hours a month per account | a sleeping service uses no hours |
| Every push to GitHub redeploys the service | change the code, push, wait for the new deploy |

**Safety**
- The address is public: the password (`MCP_TOKEN`) is what keeps strangers out. Change it in Render after class.
- `StaticTokenVerifier` (one fixed password) is fine for a class demo. A real product uses logins (OAuth);
  FastMCP supports them, for example sign-in with GitHub or Google.
- ChatGPT accepts servers with OAuth or with no login at all, not a fixed password, so it cannot use these servers as they are.
