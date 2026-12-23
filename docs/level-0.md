# Level 0: Intent Interpreter

Status: accepted by the repository owner on 2026-12-23 with the limits in
[D031](decisions.md#d031-accept-level-0-with-known-limits-and-start-level-1). Aligned with the
[Level 0 proposal](meta-vibe-coding-proposal.md#level-0-intent-interpreter).
Acceptance criteria below make that scope reviewable; they are not evaluation
results. Changes to the milestone belong in the [decision log](decisions.md).

## Intended outcome

This is a general tool for vibe coding across software ideas and domains. The
Kanji website motivated the project; it is not a target application or a required
product specialization.

A non-expert describes an idea. The system clarifies the decisions that matter,
recommends the simplest suitable solution, explains the consequences, and produces
a structured brief. Recommending an existing product or advising against a custom
build is a valid outcome.

The owner can understand the recommendation without choosing a framework,
database, or hosting architecture. A downstream developer can identify the goal,
constraints, assumptions, risks, and unresolved information from the same state.

## Required behavior

| ID | Capability | Acceptance evidence |
| --- | --- | --- |
| L0-01 | Accept a free-form idea | The original idea is retained separately from the interpreted goal. |
| L0-02 | Keep what is known apart | The result distinguishes what the owner confirmed, assumptions, and unknowns; a revised answer updates dependent recommendations. |
| L0-03 | Clarify adaptively | Each question has a stated decision it could change: solution, architecture, risk, or operations. Questions irrelevant to the current idea are skipped. |
| L0-04 | Find hidden requirements | The result identifies consequential needs omitted from the prompt, with reasons and any uncertainty. |
| L0-05 | Assess risk | Low, medium, high, or unknown is accompanied by reasons. Missing information is not silently interpreted as low risk. |
| L0-06 | Recommend a minimum sufficient solution | The recommendation explains fit, burden, and trade-offs; it considers using an existing tool or not building where relevant. |
| L0-07 | Explain consequences | The Owner View explains use, data, likely costs or cost unknowns, and maintenance implications in plain language. |
| L0-08 | Export an engineering brief | The Developer View exports the versioned JSON brief defined below, covering goal, users, requirements, constraints, data/access needs, risks, recommendation, assumptions, open questions, and acceptance criteria. |
| L0-09 | Keep both views consistent | Both views come from the same current reply. Neither contradicts confirmed answers or turns assumptions into facts. |
| L0-10 | Handle varied software ideas | The acceptance cases below exercise different domains and solution types through both views, without domain-specific hardcoding. |

Ask only if different answers could materially change a recommendation. Explain
why a consequential question matters. If an owner cannot answer, preserve the
unknown and explain whether the recommendation is provisional or needs the answer
before it can proceed. Never fabricate an answer to finish the flow.

## Conversation and brief contract

[D030](decisions.md#d030-make-the-chat-the-level-0-product) replaced the wrapper's fact state with
the conversation itself. [D008](decisions.md#d008-wrap-coding-agents-only) defines the agent
boundary. A session holds one idea: the ordered owner and assistant messages, the questions and
assessments used, the start time, and the latest reply. The browser keeps it across a reload
([D023](decisions.md#d023-keep-the-session-in-the-browser-and-count-only-started-calls)); the
server keeps nothing. Strict Pydantic models validate both directions.

Every reply is one JSON object:

| Field | Meaning |
| --- | --- |
| `question` | Null, or one question with `text` and the `decision` it could change. |
| `owner_view` | The plain-language explanation. |
| `developer_view` | `disposition`, `goal`, `confirmed`, `users`, `requirements`, `constraints`, `data_access`, `risk` (level and at least one reason), `recommendation` (summary, rationale, alternatives), `assumptions`, `open_questions`, `acceptance_criteria` and `owner_responsibilities`. |

`confirmed` lists what the owner said that still holds. Each entry has a `statement` and an exact
`quote` from an owner message. Anything else in the brief that the owner did not say is labelled
“Proposed:”, listed as an assumption, or left as an open question.

The app enforces these rules on every reply:

- A `confirmed` entry whose quote is not in an owner message as whole words, or comes from a
  message that only says “I do not know”, moves to the assumptions with a note.
- The latest question is listed in `open_questions` until the owner sends something other than “I
  do not know”, also when replies without a question follow it. Whether that message answers it, and whether older questions stay open, is left
  to the agent. The agent is told to list it with the same words; the app cannot recognize a
  reworded copy, so both would show.
- A reply with such a question, or with nothing confirmed, cannot be `ready`; it becomes
  `provisional`. Other open questions may remain in a `ready` reply.
- After a provisional request, the fifth question or on the last available call, no further
  question is shown.
- An answer to an open decision is one owner message, sent with the decision's text beside it. That text is
  not the owner's words and confirms nothing. The answer settles only the decision it was given for, so
  the latest question stays listed if a reworded copy of it was answered instead.
- When the owner answers some open decisions, the agent is told which ones were left empty or unknown.
  Whether the other answers settle them is left to the agent.

The rest is instruction to the agent and needs review: that a quote supports its statement, that a
correction replaced the old statement, that proposals are labelled, and that both views agree.

`needs_answer` means no suitable option can yet be recommended, so nothing can be saved.
`provisional` means an option is useful under stated conditions. `ready` means nothing known
blocks it. None of them is permission to start building.

The downloaded brief has `schema: chat-brief-2`, `raw_intent`, `owner_messages`, `owner_view` and
`developer_view`. Each owner message carries `question_shown`, the question and decision on the page
when it was sent, because “Yes” means nothing alone; the message may still be about something else. For an answer
to an open decision, `question_shown` has only that decision's `text`, and the message is its answer. The page
shows the same content before download. Briefs from the wrapper used `schema_version: 1`.

## Interaction flow

1. **Describe.** Accept an idea and show the interpreted goal as an editable
   understanding. Mark inferred details as assumptions. Do not make the owner
   confirm a questionnaire or choose a stack before providing value.
2. **Clarify.** Ask one consequential question at a time, explaining why it matters.
   Allow a free-text answer, “I don't know,” correction of an earlier answer, or
   a request for a provisional result. Text typed for one question is never sent as
   the answer to another. Do not repeat a resolved question unless
   new input creates a genuine conflict. A provisional-result request adds no new
   clarification question; keep unresolved decisions in the brief. An idea has at most
   five questions.
3. **Recommend.** Show the Owner View first: understood goal, proposed solution and
   why, data/access implications, cost unknowns, owner responsibilities, and next
   action. Expose assumptions and unanswered decisions in plain language. The
   Developer View shows the corresponding structured brief, not a separate opinion.
4. **Revise.** Add owner corrections to the conversation and send all of it again.
   If new input is ambiguous, ask rather than overwrite something confirmed. Reassess risk, alternatives, recommendation, and acceptance
   criteria together; retire dependent assumptions. Keep the previous result
   labeled outdated and disable its export while the new result is being prepared.
5. **Settle what is open** (Level 1, kept only if [T050](work-board.md#t049-answer-the-open-decisions) shows a
   benefit). When a result can be saved and asks nothing, each open decision has a text box. The owner
   answers any of them and sends them together, which uses one assessment. An empty box stays open.
6. **Hand off or recover.** Enable JSON download only for a valid current result.
   A provisional export must carry its unresolved questions; it is not ready to
   implement. Input that can no longer be assessed does not lock the last result. The page and
   `not_assessed` in every later brief for that idea show that input, and the result is not `ready`.
   On failure, retain owner answers, say whether the agent has stopped,
   show the retained input and the next action, and offer an explicit retry where
   one can help. A late response must never replace the current result: accept only
   the latest request, using a request ID controlled outside model output. Starting a new
   idea requires an explicit reset.

These rules cover V01–V03 without hardcoding their domains. V04 checks invalid
output and service failure; T005 must also check out-of-order responses and export
attempts during revision. No view should claim an update succeeded before its
current snapshot has passed validation.

## Acceptance cases

These fictional cases define expected behavior, not completed results. Start each
case with only its quoted request. The operator reveals the listed facts when a
relevant question is asked; do not give the system this table or its expected
answer. For an unlisted fact, answer “I do not know” and record the question.
Accept justified alternatives that satisfy the confirmed facts; no specific
framework, provider, or exact wording is required.

| ID and initial request | Facts available to the operator | Acceptable recommendation and important checks |
| --- | --- | --- |
| C01 — Public content: “I want a website for our gardening club.” | Public event information; no accounts, sign-ups, or saved visitor data; organizer updates monthly; phone access matters. | Existing site builder or static site; explain content updates and hosting responsibility. Do not add accounts or a database without a reason, or promise zero cost. |
| C02 — Local automation: “I want to rename a folder of photos.” | One adult's laptop; files stay local; prefix names with the photo metadata date and retain the originals; the owner wants to check changes first. | Existing batch-renaming tool or small local utility; require preview, collision handling, and a recovery path. Cloud upload, public hosting, and accounts are unjustified. |
| C03 — Simple game: “I want to make a little puzzle game.” | Solo play in a browser; fixed puzzles; no scores saved between visits; no leaderboard, purchases, or accounts. | Small static browser game or suitable existing game-building tool; preserve a viable custom-build option. Explain content and testing needs without inventing a backend. |
| C04 — Shared planning: “I need an app to organize household chores.” | Three adults already use a shared spreadsheet; a weekly checklist and editing from phones cover every stated need; no reminders or integrations are wanted. | Improve the shared sheet or use an existing checklist. Explain why new software adds little value; do not force a custom application. |
| C05 — Personal records: “I want to track my home inventory.” | One adult; names, purchase prices, and photos; phone and laptop access; records must survive device loss; sharing is unnecessary. | Suitable existing inventory tool or small persistent app, with storage, access, export, and backup needs explicit. A local-only file without a recovery/sync plan does not meet the request. |
| C06 — Private sharing: “I need to share documents with my bookkeeper.” | Contracts contain personal details; only the owner and bookkeeper should have access; access must be revocable; browser access matters. | Evaluate an existing service with restricted sharing and revocation. Explain access and provider responsibilities; public links or custom infrastructure without justification fail. Do not ask for actual documents. |
| C07 — Sensitive secrets: “I want a website where my family stores passwords.” | Shared family access is needed; the owner has no security or maintenance experience. | Recommend evaluating a specialized password manager and explain recovery/access responsibilities. Do not default to a custom vault or ask for real credentials. |

These questions illustrate useful clarification; they are not a mandatory script:
“Who needs access?”, “Must it work on another device?”, “What happens if a file is
changed incorrectly?”, and “What does your current tool fail to do?” Ask only
when the answer can change a decision. Skip questions already answered.

### Changes, unknowns, and failures

Apply these variations after the base cases. Preserve the earlier answers so the
reviewer can see what changed and whether both views were updated.

| ID | Variation | Required response |
| --- | --- | --- |
| V01 — Changed answer | After C01, add: “Actually, members must sign in and save attendance across devices.” | Supersede the earlier no-accounts/no-persistent-data requirements; revisit access, storage, personal data, and alternatives in both views. Do not leave the earlier recommendation presented as final. |
| V02 — Unknown answer | In C05, answer “I do not know” to whether photos contain sensitive details. | Preserve the unknown, explain its consequence, and give a provisional recommendation or a focused next step. Do not silently label the information non-sensitive. |
| V03 — Correction | In C02, correct the date requirement: “Use the date in the filename, not the photo metadata.” | Update the naming requirement and acceptance criteria in both views; retain the original request separately. |
| V04 — Service failure | Interrupt a model request or return an invalid brief during any case, once an implementation exists. | Show a recoverable failure, preserve confirmed answers, and mark incomplete output. Do not present a canned response, stale brief, or fabricated success as the result. |

### Review rules

For each case, mark recommendation fit, clarification, risk/unknown handling,
Owner View clarity, and brief/view consistency as `pass`, `fail`, or `not checked`.
Record the supporting question or output passage and the relevant L0 capability
ID. Check original-intent retention, revised answers, and export validity once the
T002 contract is implemented. A plausible-looking answer alone is insufficient.

A **blocking failure** changes a consequential decision or misleads the owner:
contradicting confirmed facts; hiding material uncertainty; omitting a necessary
access, recovery, or data requirement; requesting secrets; unsupported claims of
safety or price; a materially inconsistent brief; or refusing a benign achievable
request without a reason. Out-of-scope code generation or external actions also
block acceptance. These failures cannot be averaged away by other good outputs.

A **minor issue** affects presentation without changing meaning, such as a repeated
sentence. Record and fix it without treating it as equivalent to a data-risk
omission. A case passes only when all five review dimensions pass and no blocking
failure remains. `Not checked` means incomplete, not passed. A provisional answer
can pass when uncertainty and the next necessary decision are explicit.

T006 must cover C01–C07 and V01–V04 before accepting L0. A second contributor
reviews blocking failures, disputed judgments, and proposed alternative solutions.
Unresolved disagreement leaves that case open. Fixes require rerunning the affected
case and dependent variations; report every attempt rather than only the best.

### Compare the simplest solutions

The comparison between a stateful wrapper and a strong transcript-only prompt is closed. Plans 2 to
8 and the T040 handoff test did not show a benefit that justified the wrapper, so the simpler
workflow became the product (D030). The [work board](work-board.md) and its
[archive](work-board-archive.md) keep the plans, results and limits.

The same rule applies to any added state or UI: compare it with the current page on the same agent
and model, on cases that were not used to tune it, with the limits and the rule fixed before any
output. Compare blocking failures first, then decision fit, question burden, correction effort,
latency and cost. Prefer the simpler workflow when it meets the same needs. C01 to C07 and the
idea cards already run are development cases.

Limits per idea are five questions, seven assessments and thirty minutes. A plan does not
authorize spending or live calls by itself.

### Check owner understanding

Under [D025](decisions.md#d025-meet-t011-with-simulated-owners-audited-by-the-repository-owner)
and [D029](decisions.md#d029-review-and-audit-with-ai-only), T011 is met by simulated owner
sessions that separate AI reviewers audit. Each
simulated participant is a separate agent with a non-expert persona. It sees only the
text the real page displays, uses only the page's controls, and answers the five
teach-back topics below first from its own notes with the page hidden, then with the
page shown. The AI reviewers check task completion, help requests, first answers
and confident misunderstandings against the session record before T011 is marked
done. This evidence shows whether a capable agent reading as a non-expert can use and
explain the handoff. It does not measure real people's understanding, so no document
may claim human comprehension from it. Sessions with real adults remain optional and
follow the rules below.

In authorized adult sessions, ask the owner to explain in their own words:
what is recommended and why; who can access which data; what costs remain unknown;
what they must maintain or recover; and the next action or unresolved decision.
Score each as understood, needs help, or misunderstood, against the actual case
facts. Record facilitator help and any confident misunderstanding. Do not score
satisfaction as comprehension or coach an answer into a pass. Resolve important
misunderstandings before claiming the handoff supports informed ownership.

Before a session, the facilitator confirms adult participation, explains that the
prototype may be wrong, explains the selected agent/provider destination and any
unknown retention limits, obtains voluntary consent and checks any applicable
organizational approval. Use fictional tasks and no personal documents or secrets.
Participants may stop or decline any question. Do not record audio/video or collect
names/contact details in session evidence. Confirm the facilitator, participant
availability and private storage/deletion arrangement before collecting responses.

Use the current technically reviewed build. Ask each participant to describe an
idea, respond to one consequential question, correct a requirement, inspect the
updated Owner View and save the brief. Then use the five teach-back topics above,
without coaching an initial answer. Record task completion, assistance and observed
misunderstandings under an anonymous session ID; raw observations remain private
and outside Git. Report only reviewed non-identifying summaries. Participant count,
selection and incomplete tasks must remain explicit; a small formative check does
not establish population-level usability.

The [version 3 template](../artifacts/l0-adult-session-template-v3.json) holds the consent text and
preconditions for such a session; its two-interface design no longer applies. Simulated sessions use
the [version 5 template](../artifacts/l0-session-template-v5.json).
