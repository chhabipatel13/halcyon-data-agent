# Before the workshop: set up your laptop

**NTU Women in Tech × OpenAI** · Thursday 10 December 2026, 4 to 5 pm (Singapore time)

This takes about 20 minutes. Do the steps in order. You don't need to understand them.
If you get stuck, don't worry. We will do it together at the start of the session.

---

## Part A: Make your accounts

1. Make a ChatGPT account: https://chatgpt.com
2. Make a GitHub account: https://github.com/signup
3. Get your OpenRouter API key. OpenRouter is one website that gives you access to many AI models, including OpenAI's.
   1. Go to https://openrouter.ai and sign in (you can use your Google or GitHub account).
   2. Go to https://openrouter.ai/settings/keys and click **Create API Key**. Give it any name.
   3. Copy the key (it starts with `sk-or-`) and save it somewhere private, like a note on your laptop.

> 🔐 **Never share your API key.** Not in the chat, not in a screenshot, not on GitHub.

---

## Part B: Install VS Code

1. Download VS Code from https://code.visualstudio.com and install it.
   - **Mac:** open the download, then drag **Visual Studio Code** into your **Applications** folder.
2. Open VS Code.
3. In the top menu, click **Terminal → New Terminal**. A panel opens at the bottom. This is the **terminal**.

**How to run a command:** copy it, click in the terminal, paste (`Cmd + V` on Mac, `Ctrl + V` on Windows),
then press **Enter**. Wait until it finishes before the next one.

---

## Part C: Install the tools

Follow **only** the section for your laptop.

### Mac

1. Install Git. A window pops up: click **Install** and wait.
   (If it says the tools are *already installed*, that's fine. Go to step 2.)
   ```bash
   xcode-select --install
   ```
2. Install uv.
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```
3. Quit VS Code fully with `Cmd + Q`. Open it again. Click **Terminal → New Terminal**.
4. Install Python.
   ```bash
   uv python install 3.13
   ```
5. Install Codex.
   ```bash
   curl -fsSL https://chatgpt.com/codex/install.sh | sh
   ```
6. Quit VS Code fully with `Cmd + Q`. Open it again. Click **Terminal → New Terminal**.

### Windows

If a window asks *"Do you want to allow this app to make changes?"*, click **Yes**.

1. Install Git.
   ```powershell
   winget install --id Git.Git -e --accept-source-agreements --accept-package-agreements
   ```
2. Install uv.
   ```powershell
   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```
3. Close VS Code. Open it again. Click **Terminal → New Terminal**.
4. Install Python.
   ```powershell
   uv python install 3.13
   ```
5. Install Codex.
   ```powershell
   powershell -ExecutionPolicy ByPass -c "irm https://chatgpt.com/codex/install.ps1 | iex"
   ```
6. Close VS Code. Open it again. Click **Terminal → New Terminal**.

---

## Part D: Sign in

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
5. Back in the terminal, type `/exit` and press **Enter**.

---

## Part E: Check it worked

Run these one at a time. Each should print a version number.

```bash
git --version
```
```bash
uv --version
```
```bash
codex --version
```

✅ All three printed a number? You're ready for tomorrow.

❌ One says **"not found"** or **"not recognized"**? Close VS Code and open it again, then try once more.
On Windows, restart your laptop and try again. Still stuck? Leave it. We'll fix it with you at the start.