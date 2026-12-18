# Contributing

Pull requests are welcome. This is a small project maintained in spare time, so a short, focused PR gets merged much faster than a large one.

Türkçe yazabilirsin: issue ve PR açıklamaları Türkçe ya da İngilizce olabilir.

## What helps most

The README has a table called "What was tested, what was not". Anything in the "not tested" rows is the most useful place to help:

- Running the skill on **Windows** (PowerShell equivalents, `agent-pulse.py`)
- Running it with **Codex** or **Gemini** as the lead
- Calling Claude from another lead with `claude -p`
- A full run on **non-code work** (research, writing, data)

If you tried one of these, open an issue or PR saying what you ran, on which OS and tool versions, and what happened. A report that something works is as useful as a bug report.

## How to send a change

1. Fork the repository and create a branch.
2. Make your change. Keep one topic per PR.
3. Run the checks below.
4. Open a pull request and say what you changed, why, and how you tested it. If you could not test something, say so.

## Checks before you open a PR

```bash
python3 -m py_compile team-lead/agent-pulse.py
```

```bash
python3 team-lead/agent-pulse.py --hide-finished
```

If you changed the Workflow template inside `team-lead/SKILL.md`, make sure the JavaScript block still parses (extract it, replace `export const meta` with `const meta`, wrap it in an `async function`, and run `node --check` on it).

## Rules of thumb

- **English is the main version** (`team-lead/`, `README.md`). The Turkish version lives in `tr/`. If you change a rule in one, please change it in the other too; if you cannot write Turkish, say so in the PR and it will be translated before merging.
- **Do not claim what you did not test.** If you add a platform or a tool, add a row to the "What was tested" table with the honest status.
- **Model names go stale.** Prefer placeholders or a note on how to look the name up over hard-coding a name you cannot verify.
- **No secrets, no private data**: no API keys, tokens, company code or personal paths in examples.
- **Keep the safety rules**: the lead asks before irreversible actions and before sending data to another provider. PRs that remove these will not be merged.

## Reporting a problem

Open an issue with: what you asked the lead to do, which tools were installed (Claude Code, Codex CLI, Antigravity CLI) and their versions, your OS, and the relevant part of the output. Remove anything private first.

## License

By contributing you agree that your contribution is licensed under the MIT License of this repository.
