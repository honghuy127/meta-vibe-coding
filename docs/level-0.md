# Level 0: Intent Interpreter

What the page must do. Accepted by the repository owner on 2026-12-23 with the limits in
[D031](decisions.md#d031-accept-level-0-with-known-limits-and-start-level-1). Later levels must not break it. A change here needs an entry in the
[decision log](decisions.md).

## Intended outcome

Somebody who is not a programmer describes an idea. The page clarifies what matters, recommends the simplest solution that fits, explains what it means
and saves a plan. Recommending an existing product, or advising against building, is a valid result.

The owner never has to choose a framework, database or host. A developer finds the goal, limits, assumptions, risks and open questions in the same plan.
This holds for all kinds of ideas; nothing is written for one field only.

| Word | Meaning here |
| --- | --- |
| Owner | The person with the idea |
| Brief | The saved plan, a JSON file |
| Owner View, Developer View | The same result in plain words and as exact fields |
| Assessment | One call to the coding agent |
| Provisional | Useful, but only under the conditions it names |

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

Ask only if the answer could change the recommendation, and say why it matters. If the owner does not know, keep that visible and say whether the
recommendation can still be used. Never make up an answer to get to the end.

## Conversation and brief contract

The conversation itself is the only record
([D030](decisions.md#d030-make-the-chat-the-level-0-product)). [D008](decisions.md#d008-wrap-coding-agents-only) defines the agent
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

The rest is instruction to the agent and needs review: that a quote supports its statement, that a
correction replaced the old statement, that proposals are labelled, and that both views agree.

`needs_answer` means no suitable option can yet be recommended, so nothing can be saved.
`provisional` means an option is useful under stated conditions. `ready` means nothing known
blocks it. None of them is permission to start building.

The downloaded brief has `schema: chat-brief-2`, `raw_intent`, `owner_messages`, `owner_view` and
`developer_view`. Each owner message carries `question_shown`, the question and decision on the page
when it was sent, because “Yes” means nothing alone; the message may still be about something else. The page
shows the same content before download. Briefs from the wrapper used `schema_version: 1`.

## Interaction flow

1. **Describe.** The owner enters an idea. The page shows how it was understood and marks what was assumed. There is no questionnaire and no choice of
   technology first.
2. **Clarify.** The page asks one question at a time and says why. The owner can answer freely, say "I don't know", correct something earlier or ask for a
   provisional result.
   - Text typed for one question is never sent as the answer to another.
   - A settled question comes back only if something new contradicts the answer.
   - A request for a provisional result brings no further question. What is undecided stays in the brief.
   - An idea has at most five questions.
3. **Recommend.** The Owner View comes first: the goal, the solution and why, who sees which data, unknown costs, what the owner has to look after and the
   next step. Assumptions and open questions are visible. The Developer View shows the same result as exact fields.
4. **Revise.** A correction joins the conversation, and all of it is sent again. Risk, alternatives, recommendation and conditions are judged anew, and
   assumptions that depended on the old answer go. If a new entry is unclear, the page asks instead of overwriting something confirmed. Until the
   new result is there, the old one is marked outdated and cannot be saved.
5. **Save or recover.** Only a valid, current result can be saved. A provisional one carries its open questions and is not ready to build.
   - Input that can no longer be assessed does not lock the last result. The page and `not_assessed` in every later brief show it, an answer
     together with its question, and the result is not `ready`.
   - After an error the page keeps the owner's words, says whether the agent has stopped and what to do next, and offers another try where that can help.
   - A late reply never replaces the current result. The app matches replies to requests with its own number.
   - A new idea starts only when the owner asks for it.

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
| V04 — Service failure | Interrupt a model request or return an invalid brief during any case. | Show a recoverable failure, preserve confirmed answers, and mark incomplete output. Do not present a canned response, stale brief, or fabricated success as the result. |

### Review rules

For each case, mark recommendation fit, clarification, risk/unknown handling,
Owner View clarity, and brief/view consistency as `pass`, `fail`, or `not checked`.
Record the supporting question or output passage and the relevant L0 capability
ID. Also check that the original idea is kept, that changed answers arrive and that the export is valid. An answer that only looks plausible is not enough.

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

Level 0 was accepted on C01 to C07 and V01 to V04. A second reviewer looks at blocking failures, disputed judgments and proposed alternatives. A case
stays open while reviewers disagree. After a fix, run the affected case and the variations that depend on it again, and report every attempt.

### Compare the simplest solutions

Anything new that adds state or screens is compared with the current page: same agent and model, cases that were not used to tune it, and limits and rule
fixed before any result is seen. Compare blocking failures first, then fit, number of questions, effort for corrections, time and cost. The simpler way
wins when it meets the same needs. C01 to C07 and the idea cards already used count as development cases. A plan for a comparison does not permit
spending or live calls.

This rule replaced the first wrapper with the current chat ([D030](decisions.md#d030-make-the-chat-the-level-0-product)); the
[archive](work-board-archive.md) has the results.

### Check owner understanding

Five topics show whether an owner understood the result. They explain in their own words:

1. what is recommended and why;
2. who can see or change which data;
3. which costs are still unknown;
4. what they have to look after or recover;
5. what comes next, or what is still undecided.

Each is scored as understood, needs help or misunderstood, against the facts of the case. Help and confident mistakes are recorded. Being satisfied does
not count as understanding.

**With simulated owners.** This is how it is done today
([D025](decisions.md#d025-meet-t011-with-simulated-owners-audited-by-the-repository-owner),
[D029](decisions.md#d029-review-and-audit-with-ai-only)). Each owner is a separate agent that plays a non-expert. It sees only what the real page shows and uses only
its controls. It explains the five topics first with the page hidden, then with the page in view. Separate AI reviewers compare this with the
record ([template](../artifacts/l0-session-template-v5.json)). This shows whether a capable agent in that role can use and explain the result. It says nothing
about real people, and no document may claim that it does.

**With real people.** None has been held. It needs the repository owner's decision first. Then:

- Take adults only, and made-up tasks. No personal documents or secrets, no recordings, names or contact details.
- Tell them beforehand that the prototype can be wrong, where their text goes and what is not known about how long it is kept. They agree freely, and can
  stop or skip any question. Check whether an organization has to approve.
- Settle who leads the session and where notes are kept and deleted.
- They describe an idea, answer a question, correct something, read the result and save it, then explain the five topics without coaching.
- Notes stay private and outside Git, under a number instead of a name. Publish only a reviewed summary with the number of people, how they were
  found and what they did not finish. A few sessions find problems; they do not speak for everybody.

The [session template](../artifacts/l0-adult-session-template-v3.json) has a consent text and conditions. Its comparison of two pages no longer applies.
