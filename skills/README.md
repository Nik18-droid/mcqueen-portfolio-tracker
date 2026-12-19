# Using the analysis skill with any AI

`portfolio-gates/SKILL.md` is the full method: portfolio health check, 11 Safe Gates, holding review, market radar, report card, decision journal.

| AI | How to load it |
|---|---|
| Claude (claude.ai) | Zip the `portfolio-gates` folder. Settings > Capabilities > Skills > Upload. |
| Claude Code | Copy the folder into `~/.claude/skills/` (or your project's `.claude/skills/`). |
| ChatGPT | Create a Project or custom GPT and paste SKILL.md into its instructions (or attach it as a file). |
| Gemini | Create a Gem and paste SKILL.md into its instructions. |
| Copilot, Perplexity, others | Attach SKILL.md and AI_INSTRUCTIONS.md at the start of the chat and say "follow these files". |

Then ask, for example: "Run a portfolio health check on my tracker", "Run the 11 gates on HDFC Bank", "Review my NVDA holding", "Radar: quality stocks near 52-week lows".
