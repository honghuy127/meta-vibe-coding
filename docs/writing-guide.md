# Writing guide

Write so that a person can decide something and an agent can find the facts without guessing. Documents in this repository are in English.
Examples and quotes may use the language of the people they are for.

## Sound like a helpful colleague

- **Start with what matters:** the result, the decision, or what the reader should do. Reasons and background come after it.
- **Use everyday words** and short, complete sentences. Say who does what.
- **Explain a technical term** the first time, or use an ordinary word for it.
- **Leave out** introductions that say nothing, summaries that repeat, and advertising such as "robust", "seamless" or "powerful".
- **Read it aloud.** If it sounds like a form or a brochure, write it again.

| Instead of | Write |
| --- | --- |
| "Leverage a robust, scalable solution." | "Use a static site. The lessons need no accounts and save nothing." |
| "The system is secure." | "We checked that the example holds no passwords. Nobody has tested the running app for security." |
| "We need to configure persistence." | "To keep your progress on a new device, the service has to store it." |
| "Tests pass, so users understand the risks." | "The software tests pass. Whether people understand the risks has not been tested." |

## Know who is reading

| Reader | Needs | Avoid |
| --- | --- | --- |
| **An owner**, on the page | What it means for use, data, money and control; one question they can answer | Choices between technologies |
| **A developer or building agent** | Exact fields, limits, conditions and open questions; the same name for the same thing | "Etc.", "as usual", silent assumptions |
| **A contributor** | Where to start, which file counts, how to check | Copies of what another document says |
| **A coding agent** | Rules it can check, exact commands, what needs a person's yes | General advice such as "write good code" |

Different readers get different words, never different facts.

## Be honest about what you know

- Keep apart what was measured, what was decided, what is planned and what is assumed.
- Report a check with what was run, what came out and what it does not show. If it was not run, write that.
- Give the source for a claim from outside, close to the claim. Give a date for prices, versions and everything else that changes.
- Mark invented examples as invented. No private records and no real credentials, not even in screenshots.
- `Must` is a requirement, `should` a recommendation, `may` an option.

## Make it easy to scan

- One title per file, then headings without skipping a level. Capitalize only the first word and names.
- Lists for things of the same kind, tables to compare, paragraphs for reasoning. Say it in one of them, not in all.
- Links say where they lead: "the [decision log](decisions.md)", not "click here". Use relative links inside the repository.
- Commands can be copied and work as written. Name the language of a code block.
- Dates are `YYYY-MM-DD`. Add the time zone when the hour matters.
- Break lines where it suits you, but do not break links, commands or tables for it.

## Keep it small

Change the document that already covers the subject. Add a new one only for a different purpose or reader; routine work needs no plan,
summary or report of its own.

Delete what is out of date instead of adding a correction below it. Git keeps the old text. Decisions and evidence stay, because later work
depends on them. If a document gets hard to use, remove repetition first and split it second.

## Before you finish

- Can a newcomer see what exists, what is only planned and what to do next?
- Is anything out of date, said twice or unexplained?
- Do links, headings and commands work?
- Does another document now say something different?
