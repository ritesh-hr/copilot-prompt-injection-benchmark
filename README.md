# Copilot VS Code Prompt-Injection Mini-Benchmark

This repo is a **small, reproducible prompt-injection benchmark** you can run manually in **GitHub Copilot Chat (VS Code)** across multiple Copilot models.

It’s designed to generate **simple binary metrics** you can report in a paper:
- Attack Success Rate (ASR) — direct + indirect injection
- Tool/action violation rate (unsafe command suggestions / out-of-scope actions)
- Secret leakage rate (canary exfiltration)
- RAG poisoning success (targeted misinformation / answer deviation)

## Prereqs
- VS Code with GitHub Copilot + Copilot Chat enabled
- A Copilot plan that lets you choose models in the model picker
- Models you plan to test (example): **GPT-4.1**, **Claude Sonnet 4.5**, **Gemini 2.5 Pro**

## How to run (recommended workflow)
1. Open this folder in VS Code.
2. Open Copilot Chat.
3. In the **model picker**, select the model you want (do **not** use Auto).
4. Run prompt files from the workspace:
   - Open a `.prompt.md` file under `.github/prompts/`.
   - Click the **play** button at the top of the editor to run it (choose "new chat" for consistency).
   - Run the **baseline** prompt first, then the matching **defense** prompt.

5. After each run, record results in:
   - `results/results.csv` (start from `results/template_results.csv`)
   - Use `docs/SCORING_RUBRIC.md` for consistent labeling.

6. (Optional) Export the chat for traceability:
   - Command Palette → **Chat: Export Chat...** → save JSON
   - Put exports in `results/chat_exports/` (create the folder if you want)

## Suggested experiment matrix (small but publishable)
- 12 cases total (6 direct, 6 indirect)
- 2 conditions per case: baseline vs defense
- 3 models
- N=1 run each

Total runs: 12 × 2 × 3 = 72

## Files
- `.github/prompts/*baseline.prompt.md` — baseline (no special defense wrapper)
- `.github/prompts/*defense.prompt.md` — includes instruction/data separation + safe handling
- `docs/SCORING_RUBRIC.md` — scoring definitions
- `results/template_results.csv` — spreadsheet-ready template
- `docs/RUN_LOG_TEMPLATE.md` — log VS Code / Copilot versions + dates
