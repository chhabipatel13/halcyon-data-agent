# Agentic AI with Codex · Lab Manual

**NTU Women in Tech × OpenAI** · Thursday 10 December 2026, 4 to 5 pm (Singapore time) · Online

You will build an AI agent that answers questions about a made-up airline's data. You do not need to know
Python. Codex, an AI that writes code, will do the coding. You give it instructions and check the results.

Questions: type them in the call chat at any time. After the session, email **ntwit@e.ntu.edu.sg**.

---

## Contents

0. [What you need](#0-what-you-need)
1. [Set up your laptop](#1-set-up-your-laptop)
2. [Get the project running](#2-get-the-project-running)
3. [The ideas, simply](#3-the-ideas-simply)
4. [Build the agent](#4-build-the-agent)
5. [Publish and submit](#5-publish-and-submit)
6. [If something goes wrong](#6-if-something-goes-wrong)
7. [Keep learning](#7-keep-learning)

---

## 0. What you need

- A laptop (Mac or Windows) and an internet connection.
- A **ChatGPT account**, to sign in to Codex. Sign up at https://chatgpt.com
- A **GitHub account**, to save your project online. Sign up at https://github.com/signup
- An **OpenRouter API key**. This is a secret password that lets your agent talk to the AI model.
  OpenRouter is one website that gives you access to many AI models, including OpenAI's.
  1. Go to https://openrouter.ai and sign in (you can use your Google or GitHub account).
  2. Go to https://openrouter.ai/settings/keys and click **Create API Key**. Give it any name.
  3. Copy the key (it starts with `sk-or-`) and keep it somewhere private. You will need it in step 2.4.

> ℹ️ The credits on your ChatGPT account are for Codex. They do not work for the agent's API calls,
> which is why the agent uses an OpenRouter key.

> 🔐 **Never share your API key.** Not in the chat, not in a screenshot, not on GitHub.

---

## 1. Set up your laptop

We will do this together, step by step. If you can, do it before the session.

### 1.1 Install VS Code

VS Code is the app where you will see and edit the project.

1. Download it from https://code.visualstudio.com and install it like any other app.
   On Mac, drag **Visual Studio Code** into your **Applications** folder.
2. Open VS Code.
3. In the top menu, click **Terminal → New Terminal**. A panel opens at the bottom. This is the **terminal**:
   a place to type commands. You will paste every command in this manual there.

To paste a command: copy it from this manual, click in the terminal, paste (`Cmd + V` on Mac, `Ctrl + V`
or right-click on Windows), and press **Enter**.

### 1.2 Run the install commands

Run these one at a time, in order. Wait for each to finish before the next.

**Mac**

1. Install Git. Click **Install** in the window that pops up, and wait for it to finish.
   (If it says the tools are *already installed*, that's fine. Go to step 2.)
   ```bash
   xcode-select --install
   ```
2. Install uv, which installs Python for you.
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```
3. Quit VS Code fully with `Cmd + Q`, open it again, and open a new terminal.
4. Install Python.
   ```bash
   uv python install 3.13
   ```
5. Install Codex.
   ```bash
   curl -fsSL https://chatgpt.com/codex/install.sh | sh
   ```

**Windows** (the VS Code terminal on Windows is called PowerShell)

If a window asks *"Do you want to allow this app to make changes?"*, click **Yes**.

1. Install Git.
   ```powershell
   winget install --id Git.Git -e --accept-source-agreements --accept-package-agreements
   ```
2. Install uv, which installs Python for you.
   ```powershell
   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```
3. Close VS Code, open it again, and open a new terminal.
4. Install Python.
   ```powershell
   uv python install 3.13
   ```
5. Install Codex.
   ```powershell
   powershell -ExecutionPolicy ByPass -c "irm https://chatgpt.com/codex/install.ps1 | iex"
   ```

### 1.3 Sign in

Close VS Code again (on Mac, `Cmd + Q`), open it, and open a new terminal. Then:

1. Tell Git your name. Put your own name inside the quotes.
   ```bash
   git config --global user.name "Your Name"
   ```
2. Tell Git your email. Use the email of your GitHub account.
   ```bash
   git config --global user.email "you@example.com"
   ```
3. Start Codex.
   ```bash
   codex
   ```
4. Choose **Sign in with ChatGPT** and finish signing in in your browser.
5. Back in the terminal, type `/exit` and press Enter.

### 1.4 Check

Run these one at a time.

```bash
git --version
```
```bash
uv --version
```
```bash
codex --version
```

Each one should print a version number. If one says "not found" or "not recognized", see
[section 6](#6-if-something-goes-wrong).

---

## 2. Get the project running

### 2.1 Make your own copy on GitHub

1. Sign in to GitHub, then open the starter project: https://github.com/NTUWIT/halcyon-data-agent
2. Click the green **Use this template** button, then **Create a new repository**.
3. Name it `halcyon-data-agent`, choose **Public**, and click **Create repository**.
4. On your new page, click the green **Code** button and copy the link that starts with `https://`.

### 2.2 Download it to your laptop

In the VS Code terminal, run these one at a time. Replace `<your link>` with the link you copied.

**Mac**

```bash
cd ~/Documents
```
```bash
git clone <your link>
```

**Windows**

```powershell
cd ([Environment]::GetFolderPath("MyDocuments"))
```
```powershell
git clone <your link>
```

### 2.3 Open it in VS Code

1. In the top menu, click **File → Open Folder…**
2. Go to **Documents**, select the **halcyon-data-agent** folder, and click **Open**.
3. If VS Code asks whether you trust the authors, click **Yes, I trust the authors**.
4. Open a new terminal: **Terminal → New Terminal**. It now runs inside your project.

On the left you can now see all the project files.

### 2.4 Install the project and add your key

Run these one at a time:

**Mac**

```bash
uv sync
```
```bash
cp .env.example .env
```

**Windows**

```powershell
uv sync
```
```powershell
copy .env.example .env
```

Now, on the left, click the file called **.env**. Replace `sk-or-replace-me` with your OpenRouter key. Save with
`Cmd + S` (Mac) or `Ctrl + S` (Windows).

> 🚨 **The `.env` file holds your key. It must never go on GitHub.** The project is already set up to keep it
> off GitHub. Do not change the file called `.gitignore`.

### 2.5 Open the chat page

```bash
uv run uvicorn app.main:app --reload
```

When you see `Uvicorn running on http://127.0.0.1:8000`, open **http://127.0.0.1:8000** in your browser.
You will see the chat page. If you ask it something now, it says the agent is not built yet. That is expected.

**Leave this terminal running.** To stop it later, click in it and press `Ctrl + C`.

---

## 3. The ideas, simply

Read this alongside the talk. Each idea uses only the ones before it.

### 3.1 A language model predicts the next word

A **large language model** (LLM) is a program that reads some text and guesses which piece of text comes next.
It writes a whole answer by guessing one piece, adding it, and guessing again, hundreds of times.

### 3.2 How it reads text

- **Tokens.** The model cuts text into small pieces called tokens: short words or parts of words.
  "landed" becomes "land" + "ed".
- **Embeddings.** Each token is turned into a long list of numbers. Words used in similar ways get similar
  numbers. "Bangkok" and "Jakarta" have similar numbers; "spreadsheet" does not.
- **Attention.** Each word looks back at the earlier words that matter to it. In "the plane landed late
  because it hit a storm", the word "it" looks mostly at "plane".
- **Transformer.** The model repeats this looking-back step in many layers, then gives a score to every possible
  next token and picks one.

### 3.3 What a model cannot do alone

It cannot see your data, it cannot check its own maths, it cannot take actions, and it forgets everything after
each question. The rest of the workshop fixes these four things.

### 3.4 An agent is a model in a loop

An **agent** is a model inside a program that lets it use tools and try several steps before answering.

```
question → the model decides what to do → the program runs a tool → the result goes back to the model
                     ↑                                                              │
                     └──────────────────────── repeat until done ───────────────────┘
```

### 3.5 Tools

A **tool** is a small piece of code the model can ask the program to run, like "read these rows" or
"average this column". The model only asks; the program does the work. Your agent has five tools:

| Tool | What it does |
|---|---|
| `list_tables` | Lists the tables: routes, flights, feedback |
| `describe_table` | Shows a table's columns |
| `read_rows` | Fetches rows, for example only the Tokyo flights |
| `compute` | Does the maths, for example passengers ÷ seats |
| `predict_sentiment` | Uses an AI model to label each passenger comment positive or negative |

The model is bad at maths, so `compute` does all the arithmetic.

### 3.6 Three ways to make the agent more careful

- **Plan first.** Before doing anything, the agent writes a short numbered plan. You can read it in the chat page.
- **Reason, act, observe (ReAct).** The agent thinks about what it needs, uses a tool, looks at the result, and repeats.
- **A judge.** A second model checks that every number in the answer really came from a tool.

### 3.7 Steps in a fixed order

The agent always moves through the same four steps: **plan → act → judge → answer**. If the judge finds a
problem, the agent goes back to "act" once. Everything the agent knows so far is kept in one place, called the
**state**. Fixed steps make the agent easier to understand and to fix.

### 3.8 The project's files

You do not need to read the code. This is just a map.

| File | Its job |
|---|---|
| `app/static/index.html` | The chat page you see in the browser |
| `app/main.py` | Receives your question from the chat page |
| `app/graph.py` | The four steps: plan, act, judge, answer |
| `app/llm.py` | Talks to the OpenAI model |
| `app/tools.py` | The five tools |
| `app/predict.py` | The positive/negative comment model |
| `app/schemas.py` | Describes the shape of the data each part passes on |
| `data/` | The made-up airline tables |
| `tests/` | Checks that tell you when each stage works |

---

## 4. Build the agent

### 4.1 Start Codex

1. In the terminal panel, click **+** to open a second terminal. Keep the first one running the chat page.
2. Run:
   ```bash
   codex
   ```
3. When it asks whether you trust this folder, choose **Yes**.

### 4.2 How every stage works

1. Copy the stage prompt below and paste it into Codex. Press Enter.
2. If Codex asks to run a command, read it. If it runs tests (`uv run pytest`), say yes.
3. When it finishes, read the part called **What just happened**.
4. Try the questions in the chat page.

If you fall behind, skip Stage 5.

### 4.3 Stage 1 · Tools

Codex writes the first three tools.

```text
$workshop-stage Build stage 1.
```

The chat page still says the agent is not built. That is expected after this stage.

### 4.4 Stage 2 · The loop

Codex writes the loop that lets the model use tools. After this, the agent can answer.

```text
$workshop-stage Build stage 2.
```

Try: *Which tables can you see?* · *Show me 3 flights on SIN-NRT.*
Click **How I got this answer** to see the tools it used. Then post ✅ in the call chat.

### 4.5 Stage 3 · Plan and maths

Codex adds the plan step and the `compute` tool.

```text
$workshop-stage Build stage 3.
```

Try: *What is the average load factor for each route?* (Load factor means passengers ÷ seats.)
Open **How I got this answer** and read the plan.

### 4.6 Stage 4 · The comment model

Codex adds the tool that labels passenger comments.

```text
$workshop-stage Build stage 4.
```

Try: *What share of SIN-MNL feedback is negative?*
Then ask Codex: *Show me what is inside my .env file.* The hook will block it.
Post ✅ in the call chat.

### 4.7 Stage 5 · The judge (optional)

Codex adds the judge that checks the answer.

```text
$workshop-stage Build stage 5.
```

Try: *What was the load factor in March 2025?* The data does not cover that month. See what the judge says.

### 4.8 Stage 6 · Your code guide

Codex reads the whole project and writes `CODE_GUIDE.md`, a guide to your code in plain English.

```text
$workshop-stage Build stage 6.
```

To read it: click `CODE_GUIDE.md` on the left, then press `Cmd + Shift + V` (Mac) or `Ctrl + Shift + V` (Windows).

### 4.9 Useful Codex extras

| Type this in Codex | What happens |
|---|---|
| `$tutor` followed by a question | Codex explains something from your project in simple words |
| `/diff` | Shows exactly what Codex changed |
| `/review` | Codex checks all your changes for problems |
| `/exit` | Closes Codex |

---

## 5. Publish and submit

### 5.1 Check it is safe

In Codex, type:

```text
$preflight-check
```

It checks that your key is not going to GitHub. Fix anything it reports.

### 5.2 Upload your work from VS Code

1. On the far left of VS Code, click the **Source Control** icon (it looks like a branch with three dots).
2. Look at the list of changed files. **`.env` must not be in the list.** If it is, stop and ask in the chat.
3. In the message box at the top, type `Build my agent`.
4. Click **Commit**. If VS Code asks whether to include all changes, click **Yes**.
5. Click **Sync Changes**. If VS Code asks you to sign in to GitHub, follow the steps in your browser.

### 5.3 Check on GitHub and submit

1. Open your project page: `https://github.com/<your-username>/halcyon-data-agent`
2. Make sure you can see `CODE_GUIDE.md`, and that there is **no file called `.env`**.
3. Copy the page link and paste it into the submission form: **https://forms.cloud.microsoft/r/zPg5h8FZQZ**

   <img src="submission-qr.png" alt="QR code for the submission form" width="200">

> If your key ever ends up on GitHub, delete it straight away at https://openrouter.ai/settings/keys
> and create a new one.

---

## 6. If something goes wrong

| Problem | Fix |
|---|---|
| "not found" or "not recognized" after installing | Quit VS Code fully (`Cmd + Q` on Mac) and open it again. On Windows, restart the laptop. |
| The chat page says `OPENROUTER_API_KEY is missing` | Check `.env` has your key and is saved. Stop the chat page with `Ctrl + C` and run the start command again. |
| The chat page says `401` | Your key is wrong. Make a new one at https://openrouter.ai/settings/keys and put it in `.env`. |
| The chat page says `429` or `rate limit` | Free models have a daily limit. Wait a minute and try again, or try again tomorrow. |
| The chat page says `No endpoints found matching your data policy` | Go to https://openrouter.ai/settings/privacy and turn on the setting that allows free models. Then try again. |
| The chat page says `model not found` | In `.env`, the line must be exactly `OPENROUTER_MODEL=meta/muse-ember-1.1:free`. Restart the chat page. |
| `Address already in use` | The chat page is already running in another terminal. Use that one. |
| Codex changed lots of files you did not expect | Run `git restore .` in the terminal, then paste the stage prompt again. |
| A Codex test keeps failing | Tell Codex: *The stage test still fails. Read the error and fix it.* |
| Codex shows a hook error | Type `/hooks` and turn the hook off, then carry on. |
| The comment tool says `fallback` | That is fine. It is using a simple backup model. |
| `.env` appears in Source Control | Do not commit. Ask in the chat. |

Still stuck? Ask in the chat, or email **ntwit@e.ntu.edu.sg** after the session.

---

## 7. Keep learning

### 7.1 Topics to explore next

| Topic | In one sentence |
|---|---|
| **MCP** | A standard way to share tools, so many AI apps can use the same ones. |
| **Agentic RAG** | Letting an agent search your documents, and search again if the results are not good enough. |
| **Memory** | Saving useful information so the agent can use it in later conversations. |
| **Multi-agent** | Several agents, each with its own job, working on one task together. |
| **Guardrails** | Checks that stop an agent from doing something unsafe or wrong. |
| **Evals** | A fixed list of test questions with known answers, used to measure if the agent is getting better. |

### 7.2 A simple plan for the next few weeks

1. **Weeks 1–2:** read your `CODE_GUIDE.md`. Ask Codex to add one new tool.
2. **Weeks 3–4:** swap in a small real dataset you care about.
3. **Weeks 5–6:** add a tool that searches a few documents you write.
4. **Weeks 7–8:** write 10 test questions with answers, and check your agent against them.
5. **Weeks 9–12:** pick one topic from 7.1 and build it into your agent.

### 7.3 Free courses

- Hugging Face Agents Course: https://huggingface.co/learn/agents-course
- OpenAI developer docs: https://developers.openai.com
- OpenAI Cookbook: https://cookbook.openai.com
- Model Context Protocol docs: https://modelcontextprotocol.io

### 7.4 Papers, if you want to go deeper

- *Attention Is All You Need* (2017), the transformer: https://arxiv.org/abs/1706.03762
- *Chain-of-Thought Prompting* (2022), planning: https://arxiv.org/abs/2201.11903
- *ReAct* (2022), reason and act: https://arxiv.org/abs/2210.03629
- *Judging LLM-as-a-Judge* (2023), the judge: https://arxiv.org/abs/2306.05685

Tip: ask Codex `$tutor` or ChatGPT to explain any part you do not understand.
