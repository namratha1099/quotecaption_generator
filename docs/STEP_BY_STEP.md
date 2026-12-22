# Step-by-step guide: build, run and publish this project (all free)

Commands are shown for **Mac/Linux**. Where Windows differs, it is shown on the next line as `Windows:`.
Use **Git Bash** or **PowerShell** on Windows.

---

## Part 1: Install the free tools (one time, about 30 minutes)

| Tool | Get it from | Check it worked |
|------|-------------|-----------------|
| Python 3.10+ | python.org (Windows: tick "Add Python to PATH") | `python --version` |
| Git | git-scm.com | `git --version` |
| VS Code | code.visualstudio.com (+ the "Python" extension) | open it |
| Ollama | ollama.com | `ollama --version` |
| GitHub account | github.com | sign in |
| GitHub CLI (optional, for creating issues) | cli.github.com | `gh --version` |

Then download a small free model (about 2 GB, once):

```bash
ollama pull llama3.2:3b
ollama run llama3.2:3b "Say hello in five words"
```

Tell Git who you are (once):

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

---

## Part 2: Run the project on your laptop

**1. Unzip the project** into a folder such as `Documents/quote-caption-generator` and open that folder in VS Code
(File > Open Folder). Open the terminal inside VS Code (Terminal > New Terminal).

**2. Create a virtual environment** (a private box of packages for this project):

```bash
python -m venv .venv
source .venv/bin/activate
# Windows: .venv\Scripts\activate
```

You should see `(.venv)` at the start of the terminal line. Do this activate step every time you open a new terminal.

**3. Install the packages:**

```bash
pip install -r requirements-dev.txt
```

**4. Create your settings file:**

```bash
cp .env.example .env
# Windows: copy .env.example .env
```

The defaults already use Ollama with `llama3.2:3b`, so you don't need to change anything.

**5. Run the tests** (they use a fake model, so they pass even without Ollama):

```bash
pytest -v
```

Expected: `22 passed`.

**6. Start the web app:**

```bash
streamlit run streamlit_app.py
```

Your browser opens at http://localhost:8501. Type a theme like `first rain`, pick a mood and voice, and click **Generate**.
The first run can take 10–30 seconds while Ollama loads the model.

**7. Try the API too** (in a second terminal, with the virtual environment activated):

```bash
uvicorn app.main:app --reload
```

Open http://localhost:8000/docs. This is a free interactive API page: click **POST /generate > Try it out > Execute**.

**8. Run the evaluation** (needs Ollama running):

```bash
python -m eval.run_eval --limit 5     # quick check
python -m eval.run_eval               # all 20 cases
```

It prints a pass rate for every rule and saves a CSV in `eval/results/`. Keep these numbers for your README.

---

## Part 3: Put it on GitHub

**1. Create an empty repository on GitHub**
github.com > **New repository** > name `quote-caption-generator` > Public > **do not** add a README,
.gitignore or license (the project already has them) > **Create repository**.

**2. Push the code** (from the project folder, replacing `YOUR-USERNAME`):

```bash
git init
git add .
git status            # check that .env and .venv are NOT listed
git commit -m "Initial commit: quote and caption generator MVP"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/quote-caption-generator.git
git push -u origin main
```

If Git asks for a password, sign in through the browser window it opens, or create a
**Personal Access Token** (GitHub > Settings > Developer settings > Tokens) and paste that as the password.

**3. Watch CI run**: open the **Actions** tab on GitHub. The CI workflow runs lint and all tests.
A green tick means it passed. Add the badge to your README (Part 6).

---

## Part 4: Work like a company team (recommended for learning)

You can push everything at once (Part 3), but you will learn far more, and your GitHub history will look
professional, if you rebuild it ticket by ticket.

**1. Create the issues and milestones** (needs the GitHub CLI):

```bash
gh auth login
bash scripts/create_issues.sh
```

Or create them by hand from `scripts/create_issues.sh` (each `issue` line = one issue).

**2. Create a board**: on GitHub, **Projects > New project > Board**, add the 14 issues, and use the columns
To do / In progress / Done.

**3. For each issue, follow the same loop:**

```bash
git checkout main && git pull
git checkout -b feature/QCG-4-generation-pipeline     # one branch per issue
# ...write or type the code for this ticket, run pytest...
git add .
git commit -m "QCG-4: add generation pipeline with JSON retry"
git push -u origin feature/QCG-4-generation-pipeline
```

Then on GitHub: **Compare & pull request** > write what changed and how you tested it >
add `Closes #4` (the issue number) > wait for the green CI tick > **Merge** > delete the branch.

**Which files belong to which ticket** (build in this order):

| Ticket | Files |
|--------|-------|
| QCG-1 | `pyproject.toml`, `requirements*.txt`, `.gitignore`, `.env.example`, `.github/workflows/ci.yml` |
| QCG-2 | `app/config.py`, `app/llm_client.py` |
| QCG-3 | `prompts/v1.txt`, `prompts/examples.json`, `app/prompt_builder.py` |
| QCG-4 | `app/schemas.py`, `app/generator.py` (start without safety and originality) |
| QCG-5 | `eval/eval_set.csv`, `eval/run_eval.py` |
| QCG-6 | `streamlit_app.py` |
| QCG-7 | `tests/conftest.py`, `tests/test_generator.py`, `tests/test_components.py` |
| QCG-8 | `app/safety.py`, `data/blocked_terms.txt` |
| QCG-9 | `app/originality.py`, `data/known_quotes.txt` |
| QCG-10 | `app/main.py`, `app/storage.py` |
| QCG-11 | the logging lines in `app/generator.py` |
| QCG-12 | `prompts/v2.txt` (you write this, see Part 7) |
| QCG-13 | `Dockerfile`, `.dockerignore`, deployment (Part 5) |
| QCG-14 | `tests/test_api.py`, `docs/UAT.md` |

**4. Close each sprint**: when all Sprint 1 issues are done, create a release on GitHub
(**Releases > Draft a new release**, tag `v0.1.0`). After Sprint 2, release `v1.0.0`.

---

## Part 5: Deploy a free live demo (Streamlit Community Cloud)

Streamlit's cloud can't reach Ollama on your laptop, so the live demo uses a **free cloud API**.

**1. Get a free API key** from either:
- **Groq**: console.groq.com > API Keys > Create, or
- **Google Gemini**: aistudio.google.com > Get API key.

Check the provider's model list and pick a current, small, fast text model name. Free-tier limits change;
check them on the provider's site.

**2. Test the cloud model locally first**: edit `.env`:

```
LLM_PROVIDER=groq
LLM_MODEL=<model name from the Groq console>
LLM_API_KEY=<your key>
```

Run `streamlit run streamlit_app.py` and generate once. Then switch `.env` back to Ollama if you like.

**3. Deploy**: go to share.streamlit.io > sign in with GitHub > **Create app** > choose your repo,
branch `main`, main file `streamlit_app.py`. Under **Advanced settings**, choose Python 3.11 and paste
your secrets:

```toml
LLM_PROVIDER = "groq"
LLM_MODEL = "<model name>"
LLM_API_KEY = "<your key>"
```

Click **Deploy**. In a few minutes you get a public link. Put it at the top of your README.

Note: the free cloud's disk resets on restart, so saved feedback there is temporary. That is fine for a demo.

**Optional: run the API in Docker** (free Docker Desktop):

```bash
docker build -t quote-generator .
docker run -p 8000:8000 --env-file .env -e LLM_BASE_URL=http://host.docker.internal:11434/v1 quote-generator
# On Linux add: --add-host=host.docker.internal:host-gateway
```

---

## Part 6: Make the repo portfolio-ready

1. **Demo GIF**: record 20–30 seconds of the app with ScreenToGif (Windows) or Kap (Mac), both free.
   Save it as `docs/demo.gif` and it appears at the top of the README.
2. **Results table**: paste your eval numbers (Part 2, step 8) into the README "Evaluation" section.
3. **CI badge**: in the README, replace `YOUR-USERNAME` in the badge line.
4. **About box**: on the repo page, click the gear next to **About**, add a description, the live link and
   topics: `genai`, `llm`, `prompt-engineering`, `streamlit`, `fastapi`, `ollama`.
5. **Pin it** on your GitHub profile (Profile > Customize your pins).
6. **Share it**: a short LinkedIn post with the GIF, what you built, one thing you learned and the link.

---

## Part 7: Improve it like a real team (sprint 3 ideas)

1. **Prompt v2**: copy `prompts/v1.txt` to `prompts/v2.txt`, change one thing (for example, ban repeated
   opening words or add more examples), set `PROMPT_VERSION=v2`, run the eval, and compare v1 and v2 in the README.
2. **Better safety**: run a free moderation model in Ollama (for example `ollama pull llama-guard3`) and
   call it in `app/safety.py`.
3. **Better originality**: compare meanings with `sentence-transformers` embeddings instead of letters.
4. **More known quotes**: load a public-domain quotes dataset from Hugging Face into `data/known_quotes.txt`.
5. **Human scores**: ask 3–5 friends to fill the `tone_score` and `usefulness_score` columns in an eval CSV.

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `Can't reach the model` / 503 | Open the Ollama app or run `ollama serve`; check `ollama list` shows your model |
| `model not found` | `LLM_MODEL` must match `ollama list` exactly |
| `ModuleNotFoundError` | Activate the virtual environment, then `pip install -r requirements-dev.txt` |
| `python` not found (Mac) | Use `python3` and `pip3` |
| Windows: activate script blocked | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` in PowerShell once |
| Very slow replies | Close heavy apps, or try a smaller model such as `qwen2.5:1.5b` |
| Often "invalid output" errors | Small models sometimes break JSON; lower creativity or try a bigger model |
| Pushed `.env` by mistake | Delete the key at the provider immediately, create a new one, remove `.env` from Git |
