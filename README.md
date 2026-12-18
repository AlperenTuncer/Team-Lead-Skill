# Team Lead · a skill for AI agents

Türkçe sürüm: [tr/README.md](tr/README.md)

Turns an AI agent from someone who works alone into a **team lead**. The lead splits the work into subtasks, gives each task to the right role and model, has independent agents audit the outputs, and reports only progress and the result to you. It does not do the work itself. It manages it.

The work does not have to be code. It fits any job that has several parts and needs an independent pair of eyes:

| Type of work | Example | How the team works |
|---|---|---|
| Research | "Compare these three tools and write a sourced report" | Researchers gather in parallel, the writer merges, the critic tests the claims against the sources |
| Writing and documents | Proposal, guide, presentation text, blog post | The planner outlines, the writers draft the sections, the critic checks consistency |
| Data and analysis | Clean the tables, summarize, report the findings | One agent computes, an agent from the other side recomputes the result and compares |
| Video and visuals | Edit review, cover image, scene list | Gemini watches and listens, the lead compares its observations with its own review |
| Software | New feature, bug fix, migration | Coders write, a control command and a critic from the other side audit |

It works with three providers: **Claude** (Claude Code), **Codex** (OpenAI Codex CLI) and **Gemini** (Antigravity CLI, `agy`). Any of them can be the lead: whichever session you open the skill in is the lead. The work is shared between two sides (a "pair"): Claude + Codex, Codex + Gemini or Claude + Gemini. With only one provider it still works, but there is no cross review.

Written for macOS, Linux and Windows; what was actually tested is listed below.

## How the team is organized

```mermaid
flowchart TD
    U(["You"])
    L["<b>Team Lead</b><br/>plans, assigns, checks, reports<br/>never does the work itself"]
    U -->|"goal"| L

    subgraph EKIP["Workers · parallel waves, split between two sides (e.g. Claude + Codex)"]
        R["<b>Researcher</b><br/>small model"]
        P["<b>Planner</b><br/>large model"]
        C["<b>Coder / Writer</b><br/>medium model"]
        V["<b>Verifier</b><br/>runs it for real"]
    end
    L -->|"one brief per task"| EKIP

    G["<b>Control gate</b><br/>check command + test lock<br/>(software work)"]
    K["<b>Critic</b><br/>from the other side<br/>large model, read-only"]
    O["<b>Observer · Gemini</b><br/>video, audio, images"]
    F["<b>Fixer</b><br/>not from the critic's side<br/>at most 2 rounds"]
    A["<b>Auditor</b><br/>largest model, fresh context<br/>looks at the whole work"]
    S(["Team Lead reports to you"])

    C --> G
    C -.-> O
    G -->|"passed"| K
    G -->|"failed"| F
    K -->|"findings"| F
    F -.->|"check again"| G
    K -->|"no findings"| A
    O -.->|"observation"| A
    A -->|"approved"| S
```

The lead sits at the top and is the only one who talks to you. Workers never approve their own work: whatever one side produces, the other side reviews. The Auditor is a fresh pair of eyes that checks the whole job before the lead tells you it is done; if it asks for a fix, the work goes back to a Fixer, and if it still does not approve after one more round, the lead asks you.

## What it does

- **Splits the work into waves.** Tasks in the same wave do not depend on each other and do not touch the same file, so they run in parallel.
- **Matches roles and models.** Search and summarizing go to the small model, routine writing to the mid-size model, planning and critique to the large model. Roles: researcher, planner, writer, coder, critic, verifier, observer, auditor.
- **Cross review.** If one side did the work, the other side reviews it. Whoever did the work does not approve it.
- **Acceptance criteria.** Each task's definition of "done" is written up front; the critic tests the output against that criterion instead of saying "looks good".
- **Gemini as eyes and ears.** Watching video, reviewing animation and audio, and generating images go to Gemini.
- **Auditor.** Before the work is finished, the largest model looks at the whole thing with fresh context: was the goal met, do the parts contradict each other, did any work silently drop out.
- **Quota balance.** It splits the work roughly equally between the two sides and uses the side whose quota is running low less.
- **Work record.** At the end of every run it leaves a short record under `.team/log/` in the work folder; the next session continues from there.

If the work is software, two more safeguards apply:

- **Control gate.** Every coding task first has to pass a command you choose (such as `npm test` or `dotnet build`); work that fails does not even reach the critic.
- **Test lock.** A coder cannot change the tests and then claim "it passed"; a task that touches a test file automatically counts as a failure.

## Installation

```bash
git clone https://github.com/AlperenTuncer/Team-Lead-Skill.git
```

Copy the `team-lead` folder into the lead's skills folder:

| Lead | macOS / Linux | Windows (PowerShell) |
|---|---|---|
| Claude Code | `cp -r Team-Lead-Skill/team-lead ~/.claude/skills/` | `Copy-Item -Recurse Team-Lead-Skill\team-lead $HOME\.claude\skills\` |
| Codex | `cp -r Team-Lead-Skill/team-lead ~/.codex/skills/` | `Copy-Item -Recurse Team-Lead-Skill\team-lead $HOME\.codex\skills\` |
| Gemini (Antigravity) | `cp -r Team-Lead-Skill/team-lead ~/.gemini/skills/` | `Copy-Item -Recurse Team-Lead-Skill\team-lead $HOME\.gemini\skills\` |

If the agent does not see the skill on its own, put the folder wherever you like and write this at the start of the session: "Read `<path>/team-lead/SKILL.md` and work as the team lead."

To use it in a single project only, copy the folder into that project's skills folder (`.claude/skills/` in Claude Code).

The Turkish version of the skill lives in `tr/ekip-lideri`; install it the same way if you want it (copy `Team-Lead-Skill/tr/ekip-lideri`).

## Usage

```
/team-lead Compare the return processes of three shipping companies and write a sourced report
```

```
/team-lead Prepare a customer proposal from the meeting notes in this folder
```

```
/team-lead Add a returns flow to the order module
```

Or in plain words: "work as the team lead", "split the work among agents". You can also name the pair yourself: "work with Codex and Gemini".

The lead first checks which sides are installed, shows you the plan and the estimated number of agents, and starts only after you approve.

## Requirements

| What | Required? | Note |
|---|---|---|
| Claude Code, Codex CLI or Antigravity CLI | At least one | As the lead. If a second one is installed, cross review is done |
| A second provider | No | Without it the critic is a different model from the same side, and the report says "no cross review" |
| Antigravity CLI (`agy`) | No | For Gemini; without it, visual/audio review shows up in the report as "not verified" |
| `Workflow` tool | No | Only when Claude Code is the lead, on a large project; without it the lead runs the waves itself |
| CodexBar | No | For reading quota on macOS; without it the lead asks you about the quota |
| Python 3 | No | For `agent-pulse.py`; no extra packages needed |
| Git Bash (Windows) | No | For the test lock; without it the lead checks the test files itself |

## Make it yours

- **Model names.** The equivalence table in `SKILL.md` and the `CODEX` / `MODEL` constants in the Workflow template carry the model names of the day they were written. Replace them with the models in your own plan. The Gemini column is a placeholder (like `<gemini-large>`): write the names from your own setup.
- **Style.** For writing, state the tone, length and format you want up front; the lead adds it to every agent's task text. For code the default is "minimal, plain, readable"; if a `CLAUDE.md` / `AGENTS.md` in the folder says a different style, the lead uses that.
- **Cost.** Research, planning and writing tasks take one agent each, and the auditor one more. In the worst case a coding task runs 6 agents (the one who writes, the critics, the fixers). If the total goes over 10, the lead asks for approval. For small work it does not build a team; it asks you.

## Things to know

- **Your data leaves your machine.** Work given to Claude goes to Anthropic, work given to Codex goes to OpenAI, work given to Gemini goes to Google. The lead asks before calling a counterpart for the first time; for company or customer data, also ask which services are approved.
- **Many agents means a lot of quota.** This skill is designed to raise quality, not to be cheap.
- **Language.** The skill text and the briefs sent to agents are in English; the lead talks to you in your language. A Turkish version of the skill lives in `tr/ekip-lideri`.
- **Irreversible actions.** For sending, publishing, deleting, committing, pushing and database changes, the lead always asks for approval.
- **The skill text's examples are mostly from software.** The "Kinds of work" section at the start of `SKILL.md` explains, for each type of work, how to test acceptance and gives non-code equivalents of the software terms (control command, test lock, diff); on non-code work the lead applies those. Tasks that cannot be tested by a machine show up in the report as "not machine-verified".
- **No team for small work.** For a one-paragraph text or a few lines in a single file, the lead asks "shall I just do this directly?"
- **The skill text was written with Claude as the example lead.** Another lead applies the same rules by translating them to its own tools (the "Leader and sides" section explains this). The Workflow template only works in Claude Code and with the Claude + Codex pair.

## What was tested, what was not

This repository was developed on a single macOS machine:

| Part | Status |
|---|---|
| Claude Code lead, Codex counterpart, software work (macOS) | In daily use |
| A full run on research-only or writing-only work | Not tried with this skill |
| `codex exec` and `agy -p` call patterns (read and write mode) | Tried on macOS |
| `agent-pulse.py`, macOS | Tried with real running processes |
| `agent-pulse.py`, Windows | Command detection and status logic tested with sample Windows process data; not run on a real Windows machine |
| Calling Claude from another lead with `claude -p` | Not tried |
| A full run with Codex or Gemini as the lead | Not tried |
| PowerShell equivalents | Not tried |
| Loading the skill from `~/.codex/skills` and `~/.gemini/skills` | Not tried |

If you find a problem in a part that was not tested, open an issue.

## `agent-pulse.py`

Shows whether the Codex, Gemini (`agy`) and Claude (`claude -p`) processes running in the background, and Claude Code sub-agents, are stuck. It only reads; it never stops a process and never calls a model.

```bash
python3 ~/.claude/skills/team-lead/agent-pulse.py --hide-finished
```

On Windows:

```powershell
py -3 "$HOME\.claude\skills\team-lead\agent-pulse.py" --hide-finished --log .\run.log
```

Other flags: `--threshold` (seconds of silence before an agent counts as stuck, default 180), `--window` (hours of Claude Code sub-agent history to look at, default 3), `--watch` (repeat every N seconds) and `--json` (machine-readable output).

An exit code of 1 means at least one agent is stuck; the line gives the reason (waiting on stdin, quota exhausted, waiting for approval, login required).

Windows does not say which file a process's output is redirected to. So there, the output file is read from the `-o <file>` value on the command line and from the files you pass with `--log`; if you pass no `--log`, the script looks only at elapsed time and CPU use.

## Contributing

This is an open-source project under the MIT license: use it, change it, fork it. Pull requests and issues are welcome, especially for the parts marked "not tested" above. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT. See [LICENSE](LICENSE).
