# Work board

This is the shared task tracker until the team explicitly chooses another one.
Keep rows short and use a task note below when a handoff needs more context.
Dates use `YYYY-MM-DD`; the initial snapshot is 2026-10-28.

## How to use it

Before substantial work, add or claim a row with a concrete outcome and affected
paths. Give each concurrent contributor an identifiable owner. For an agent,
include the requesting human when a decision needs a human owner. Coordinate
changes to this file; re-read the latest version before editing it.

Statuses are `ready`, `active`, `blocked`, `review`, `done`, and `dropped`. Ready tasks have
enough scope to begin. A blocked task names the dependency or question that must
be resolved. Review means the result exists but needs the required review. Done
means the acceptance evidence and required review are recorded. Dropped means a later
decision made the work unnecessary; it was not accepted.

## Next phase: put the tool where it is used

The [Level 3 plan](meta-vibe-coding-proposal.md#level-3-put-the-tool-where-it-is-used) was approved on 2026-12-23. Its first step, T059, showed
what agents leave out when a tool should reach its users. T060 added words for that to the page. In T061 two agents used them to
bring a tool to a stand-in host, correct it, go back and take it down. In T062 the card game was on a real host for a short
time. Level 3 now waits for the owner's decision.

## Finished phase: check and correct what the agent built

Level 2 was accepted with known limits on 2026-12-23 ([D034](decisions.md#d034-accept-level-2-with-known-limits)). T056 showed that a fresh agent finds most
defects in a finished tool, T057 added the words for it to the page, and in T058 the whole loop passed on two new ideas.

## Finished phase: a brief that a coding agent can build from

Level 0 was accepted with known limits on 2026-12-23, and Level 1 approved
([D031](decisions.md#d031-accept-level-0-with-known-limits-and-start-level-1)). T048 measured the saved briefs, T049 and T050
tried a step for open decisions and dropped it, and T051 added words for the handover. In T054 two coding agents built working
tools from saved briefs, and in T055 the brief kept one of them from missing an access limit. The [scope](meta-vibe-coding-proposal.md#level-1-a-brief-that-a-coding-agent-can-build-from)
lists the options.

## Finished phase: choose one interface, then close Level 0

Updated 2026-12-22. This replaces the 2026-11-14 sequence, whose steps 1 to 3 are done
and whose step 4 became the simulated sessions of D025. Reviews and audits are now done
by AI reviewers under [D029](decisions.md#d029-review-and-audit-with-ai-only).

The evidence did not justify the wrapper, so the chat became the product on 2026-12-22
([D030](decisions.md#d030-make-the-chat-the-level-0-product)). Steps 1 to 4 are done. The first
readiness review of step 5 said not ready, and the acceptance cases then failed on 5 of 10 results
(T044). They now all pass with both reviewers (T045, T046). The code was then checked three more times (T047).
The owner accepted Level 0 on 2026-12-23.

| Order | Task | Work | Exit evidence |
| --- | --- | --- | --- |
| 1 | T039 | Close the open reviews with AI: the v3 session audit (T011), plan 8's disputed ratings and stops, and the code behind D022 to D028. Correct documents that contradict the current behavior. | Every worksheet field has an AI rating or a stated disagreement; T011, T037 and T038 are done or name a defect. No product calls. |
| 2 | T040 | Test the handoff. The v3 record holds one saved brief per interface for each of four idea cards. Give each brief alone to a fresh coding agent, ask for an implementation plan, and count consequential decisions it had to invent or got wrong. | Rubric frozen before any output; eight plans with two reviews each. At most 24 agent calls, no retries. |
| 3 | T041 | Apply the rule fixed here: keep the wrapper only if its briefs lead to fewer consequential errors than the chat's, and the reviewers agree on that. Otherwise the chat becomes the product. | A decision entry with the recommendation, confirmed by the repository owner because it changes scope. |
| 4 | T042 | Build the choice and remove the other interface from the product. If the chat wins, its brief must first separate what the owner confirmed from assumptions, which L0-02 requires and `chat-brief-1` does not. If the wrapper wins, do T043, shorten the result and stop placing the pending question above it. Either way, fix the two open page defects in the [T039 note](#t039-ai-review-of-2026-12-22). | Tests pass, AI code review is recorded, and one simulated run on new idea cards uses the current CLI. The v3 run is the size guide: 31 product calls, $2.68 reported, 24 minutes. |
| 5 | T032 | Check every Level 0 criterion against the evidence and give a readiness verdict. If it passes, propose Level 1, starting from T040's handoff test. | AI readiness review, then the owner's decision on Level 0. |

Limits to keep in view: T040 has one brief per card and interface, written for different
personas, on cards already seen in development. It can expose a clear difference but
cannot prove a small one, so a tie goes to the simpler workflow. This plan does not
authorize live calls, a release, spending or access to personal data.

## Tasks

| ID | Outcome | Status | Owner | Affected paths | Dependency / evidence / next action |
| --- | --- | --- | --- | --- | --- |
| T001 | Initialize shared docs and contribution conventions | review | Codex, requested by repository owner | Root docs, `docs/`, `.github/`, `.gitignore`, `.editorconfig` | Foundation prepared; see notes below. Repository owner to review conventions. |
| T002 | Define state and engineering brief contracts, including unknowns and answer changes | review | Codex, requested by repository owner | `docs/level-0.md`, D005 | Versioned JSON state/export, fact provenance, dispositions, and validation rules drafted. Self-reviewed; document checks pass, runtime validation is T005. |
| T003 | Design clarification and synchronized owner/developer flows | review | Codex, requested by repository owner | `docs/level-0.md`, D005 | Idea → clarification → recommendation → revision → export/recovery specified. Covers unknown answers, stale results, and late responses. Self-reviewed; implementation and user review remain. |
| T004 | Choose the simplest viable solution and document setup | review | Codex, requested by repository owner | D008, README, Level 0 scope, proposal | Agent-only architecture selected by owner. OpenCode, Claude Code, and Codex wrappers replace direct transports in T012; live access and permissions need verification. |
| T005 | Implement the Level 0 prototype | review | Codex, requested by repository owner | `src/meta_vibe_coding/`, `tests/`, dependency files, README | State, browser flow, corrections, JSON export and T012 agent wrappers are implemented. T006 records live development checks; product acceptance remains incomplete. |
| T006 | Review demos and identify readiness gaps | review | Codex with separate reviewer, requested by repository owner | `artifacts/`, `src/`, `tests/`, README, Level 0 scope, this board | Development evidence remains in T016/T017. T019 completed seven frozen pairs: one provisional case passed, eleven technical stops and two substantive failures. Variations remain unreached; T020 owns repairs. Product acceptance and owner comprehension remain incomplete. |
| T007 | Initialize GitHub repository metadata | done | Codex, requested by repository owner | GitHub repository settings, labels, milestone; `docs/work-board.md` | Description, seven topics, three work-area labels, and [Level 0 milestone](https://github.com/honghuy127/meta-vibe-coding/milestone/1) saved and verified through the GitHub API on 2026-10-28. |
| T008 | Define code, writing, filename, and directory conventions | review | Codex, requested by repository owner | `CONTRIBUTING.md`, `docs/writing-guide.md`, `AGENTS.md`, `README.md`, this board | Existing guides updated; no new files. Checks passed across 11 Markdown files: relative links/anchors, headings, fences, and whitespace. Self-reviewed; repository owner to review conventions. |
| T009 | Improve the solution proposal and delivery plan using research skills | review | Codex, requested by repository owner | Proposal, Level 0 plan, work board, decision log, README | D003 applied; proposal condensed, sources checked, and acceptance tasks linked. Strict Markdown checks and local render review completed; owner review pending. |
| T010 | Define product acceptance cases and the simplest-solution comparison | review | Codex, requested by repository owner | `docs/level-0.md`, proposal, README, D004 | Seven general cases and four variations defined, with acceptable alternatives, blocking failures, comparison limits, and teach-back checks. Strict Markdown checks pass for all 11 documents; whitespace and acceptance-table checks pass. Self-reviewed, owner review pending. No complete product case evaluation; T005 records the local timeout smoke attempts. |
| T011 | Check whether owners understand and can use the L0 handoff; under D025 met by simulated owners audited by AI under D029 | done | Claude Code facilitates on the repository owner's behalf; requested by repository owner | Private anonymous session observations outside Git; reviewed summary here | Both T039 reviewers rate the v3 simulated run “met with caveats”: 40 of 40 tasks and 8 of 8 corrections. With the page shown 33 of 40 explanations were understood, 2 needed help and 5 were wrong, mostly on cost and backup; from notes alone 11 were understood. This does not support a claim of informed ownership or human comprehension. S01 stays formative. See the [T039 note](#t039-ai-review-of-2026-12-22). |
| T012 | Replace direct inference with coding-agent wrappers | done | Codex with separate wrapper reviewer, requested by repository owner | `src/`, `tests/`, artifacts organization, README, proposal, Level 0 scope, decisions, agent guidance | OpenCode, Claude Code, and Codex CLI wrappers implemented; direct clients/runner removed. Native help/version and mocked contracts checked. See note for review and remaining live verification. |
| T013 | Self-audit the pending implementation before commit | done | Codex, requested by repository owner | Source, tests, package/lock files, docs, artifact provenance | Audited all 33 tracked/untracked candidate files against D008; fixed owner-confirmation, stale-question/ID, readiness, and instruction-boundary issues. Independent fix review passed; see note. No commit or live inference. |
| T014 | Make the fictional pilot repeatable after the cooldown | done | Codex with separate reviewer, requested by repository owner | `src/meta_vibe_coding/pilot.py`, `tests/test_pilot.py`, `.gitignore`, README, this board | Opt-in runner prepared and independently reviewed. Default check sends no inference; serving requires cooldown expiry and a current pricing check. Exclusive claims prevent allowance resets. 101 pytest and ten UI checks pass; T006 acceptance remains incomplete. |
| T015 | Verify the packaged pilot and rehearse the full flow offline | done | Codex with separate reviewer, requested by repository owner | `tests/test_pilot.py`, this board | Built/installed `0e9ebaa` offline; all 12 packaged files match. Full source suite: 102 pass. All 16 pilot tests also pass against the wheel, independently verified. Process doubles only; no new model calls or held-out cases. |
| T016 | Check independent constraints across corrections | done | Codex, requested by repository owner | `src/meta_vibe_coding/prompt.txt`, development evidence, README, Level 0 scope, this board | Committed prior snapshot as `bff1f17`. Four-call fresh Codex/Luna check retained analytics/payments/registration exclusions while accounts changed, kept unknowns and honored provisional control. Source and evidence reviews passed; 124 tests pass. Claims are limited to these three prohibitions; other semantic gaps remain in T017. |
| T017 | Align clarification and views with known state | done | Codex, requested by repository owner | Agent contract/prompt, core/views and tests, relevant scope and evidence | Committed prior changes as `fc13d10`. Added fact-bound questions, retained quoted unknowns and canonical text/null goal; source/evidence reviews passed. Four-call browser check verified visible goal, retained button/free-text unknowns, scoped data and export. 146 Python and 12 UI tests, document and dependency checks pass; brief schema 1 unchanged. No frozen cases. |
| T018 | Prepare the frozen acceptance run and matched baseline | done | Codex with separate reviewer, requested by repository owner | Evaluation entry point/tests, `artifacts/`, README, Level 0 scope, this board | Frozen bytes preserved; matched plan and no-inference rehearsal recorded. Source review passed after provenance fixes; 163 Python and 12 UI tests, strict Markdown and whitespace pass. No acceptance scores at this stage; T019 records the later authorized run. |
| T019 | Execute and review the bounded matched comparison | done | Codex with separate reviewer, requested by repository owner | Native parsing/stream capture and tests, `artifacts/`, README, Level 0 scope, this board | Owner authorized 98 native calls; all fourteen first attempts closed using 33. Source/raw/rendered-view reviews passed; one provisional case passes, eleven technical stops and two substantive failures. No retry, fallback, purchase or participant session. 166 Python and 12 UI tests pass. See result and T020. |
| T020 | Repair observed output and requirement-contract gaps | done | Codex with separate reviewer, requested by repository owner | Native contract/agent/prompt, evaluation preview, fresh fixtures/tests, relevant docs | D010 implemented and independently reviewed. Explicit question targets, quoted source linkage and private Codex schema file preserve canonical guards and brief schema 1. All 194 Python and 12 UI tests, dependency, strict Markdown/link and whitespace checks pass. T019 bytes are intact. Scripted fixtures do not establish live discovery or acceptance; see notes. |
| T021 | Verify the revised native contract and prepare a fresh comparison | done | Codex, requested by repository owner | Agent development evidence, versioned evaluation plan, relevant docs | Investigation reviewed; 195 Python tests pass. Version 2 plan freezes schemas/runtime and records exposed-case limits. Independent plan/harness review passed after provenance fixes; 15 offline harness checks pass. |
| T022 | Execute and review the revised matched comparison | done | Codex with separate reviewer, requested by repository owner | Version 2 result artifact, README, Level 0 scope, work board | All fourteen first attempts closed using 50 of 98 calls; server stopped. Five wrapper protocol/state stops, one coordinator-related baseline expiry, eight delivered final responses. Independent evidence review passed; semantic gaps and remaining view checks are explicit. Exposed regression only; Level 0 unaccepted and T019 preserved. |
| T023 | Reduce duplicate native records and clarify partial/unknown updates | done | Codex with separate reviewer, requested by repository owner | Native contract/prompt, tests, README/scope/decisions/board | Checkpoint committed as 73089ca. D011 implements native contract 2 with fact changes, attached evidence and key-only questions; original-state guards and brief 1 preserved. Independent design/code/docs review passed; 213 Python and 12 UI tests, strict Markdown/link and whitespace checks pass. No live calls during implementation; committed as 84280c7 before T024. |
| T024 | Verify native contract 2 on fresh development examples | done | Codex with separate reviewer, requested by repository owner | Bounded live development evidence, relevant docs | T023 committed as 84280c7. Five of five fresh calls completed on Codex 0.166.0/Luna; seeded carry/partial/unknown/correction/no-change HTTP stages replay exactly. Independent review passed 53 checks. Semantic wording limits and no browser/unseeded/reliability claim are recorded below. No retry/fallback/purchase. |
| T025 | Verify an unseeded owner-to-brief flow | done | Codex with separate reviewer, requested by repository owner | Fresh fictional development evidence, relevant docs | T024 committed as 2d0c27d. Five actual UI-driven Codex/Luna calls completed from empty facts through corrections and provisional closeout. Independent review passed 54 evidence checks, including both rendered views and actual download. Semantic findings remain below; no retry/fallback/purchase or acceptance claim. |
| T026 | Clarify proposed workflow rules and preserve consequential caveats | done | Codex with separate reviewer, requested by repository owner | `models.py`, `core.py`, `prompt.txt`, browser controller, targeted tests, relevant docs | T025 committed as 63ac46e. D012 retains one stale pending assessment and adds proposal/caveat/source-coverage guidance. Independent design/code/docs review passed; 224 Python and 12 UI tests, dependency and document checks pass. Native 2/brief 1 and historical evidence preserved; no live calls or demonstrated semantic improvement. |
| T027 | Verify revised assessment continuity on a fresh development flow | blocked | Codex with separate reviewer, requested by repository owner | Fresh live development evidence, README/scope/board | T026 committed as deb5997. Three actual UI calls completed before browser failure. Independent review passed 35 evidence and 17 archive checks, retaining stale access facts and missing new requirements as failures. Attempt closed; unused two calls cannot be reused. Remaining live stages/download need working browser access and a new reviewed plan/allowance. |
| T028 | Investigate stale corrections and omitted fact updates | done | Codex with separate reviewer, requested by repository owner | Core question/unknown guards, prompt, browser controller, targeted regressions, relevant docs | T027 committed as e364da7. D013 implements unresolved question targets, protected settled unknown actions and correction/extraction guidance. Independent design/code/docs review passed; 236 Python and 14 UI tests plus dependency/docs checks pass. Native 2/brief 1 and all 20 historical artifacts preserved; no live calls or demonstrated extraction improvement. |
| T029 | Prepare fresh correction verification | done | Codex with separate reviewer, requested by repository owner | Frozen development plan/harness artifact, README/scope/decisions/board | T028 committed as 37c25a0. Frozen craft-club plan and HTTP/read-only replay harness prepared; 56 offline, 19 independent and 14 final reconciliation checks pass. Zero native calls; proposed cap five requires later execution instruction/settings review. T027 stays partial and closed. |
| T030 | Execute the fresh correction check and review recorded views | done | Codex with separate reviewer, requested by repository owner | Bounded result evidence, recorded-view checks, relevant docs | Owner authorized all four Level 0 completion gates on 2026-11-02, including T029's reviewed maximum five-call check. Use exact plan/source and saved ChatGPT login; no API key, new purchase, fallback, retry or reused allowance. Five HTTP calls and replay views/download retained in the [result](../artifacts/2026-11-02-codex-luna-correction-verification.json); 67 independent mechanical checks pass. Blocking mixed owner/agent confirmed fact remains a failure. Generic prompt revision reviewed; 236 Python and 14 UI checks pass. Source frozen for T031; no semantic improvement or acceptance claimed. |
| T031 | Complete current-version Level 0 acceptance and comparison | blocked | Codex with separate case author, operator and reviewer; requested by repository owner | `scripts/`, tests, native Claude schema delivery, D015 and D016 fixes, plans 4 to 6, results, relevant docs | [Plan 7](../artifacts/l0-comparison-plan-v7.json) now has all fourteen first attempts closed using 39 calls after reviewed recovery. Original [28-call partial evidence](../artifacts/2026-11-03-claude-sonnet-acceptance-v7.json) is unchanged. Six wrapper continuity stops and one baseline quota stop remain failures; separate semantic review and scoped adjudication are complete. The [complete archive](../artifacts/2026-11-05-claude-sonnet-acceptance-v7-complete.json) binds the final journal. D021 follows this frozen run; Level 0 remains unaccepted. |
| T032 | Review Level 0 readiness and obtain owner sign-off | done | Claude Code prepared it; one Claude and one Codex reviewer; authorized by repository owner on 2026-12-22. The owner decides. | `src/meta_vibe_coding/`, `scripts/`, `tests/`, [reviews](../artifacts/2026-12-22-ai-review-t032.json), [four sessions](../artifacts/2026-12-22-simulated-owner-sessions-v4-rerun.json), this board | Verdict: not ready. After T046 all case results pass with both reviewers. The owner accepted Level 0 with known limits on 2026-12-23 (D031). See [note](#t032-level-0-readiness). No push, release or public deployment authorized. |

| T033 | Execute the plan for remaining Level 0 gaps | blocked | Codex with separate author/operator/reviewer; repository owner handles human gates | Core/models/contracts/prompt, evaluation, targeted tests, new v7 and human-review artifacts, README/scope/decisions/board | Continuity guard implemented/reviewed; all v7 attempts now closed and T035 browser correction/recovery/download completed. N06 blocking omission confirmed on 2026-11-04. Remaining correction semantics, failure usability, independent adult evidence and acceptance/sign-off follow the updated next-phase sequence above. Historical evidence below is retained. |

| T034 | Rehearse owner sessions with AI readers | done | Codex coordinates three separate AI reader contexts and an evidence reviewer; requested by repository owner | Synthetic rehearsal artifact, README, Level 0 scope, decisions and this board | Three separate-context AI readers completed the [synthetic rehearsal](../artifacts/2026-11-04-ai-owner-rehearsal.json); first answers and separate evidence review retained. Source/view/hash checks pass. No actual participants, product calls, browser tasks or downloads; T011/T032 remain incomplete. |

| T035 | Finish frozen attempts, repair continuity and sharing checks, verify browser flow and full-interface AI walkthrough | active | Codex with separate recovery/operator/code/evidence reviewers; requested by repository owner | Recovery/result artifacts first; then core/prompt/tests, browser evidence and existing docs | Owner authorized all three next steps on 2026-11-04. Frozen v7 execution/review complete; D021 implemented and separately reviewed, 366 Python and 14 UI tests pass. Browser access recovered; live check stopped on a real continuity failure after two calls. Full-interface AI reading completed as synthetic only. A focused prompt example is added. The new bounded check completed within caps: the unknown reply was accepted, the correction survived declared-timeout recovery, and the actual download matches the export. Open: a stale access question after the correction, unclear call-counter labels, and no AI reading of this flow's final page. Separate evidence review passed. See [current evidence](#t035-frozen-comparison-repair-and-browser-verification). No human acceptance inferred. |

| T036 | Refresh the next-phase plan from current evidence | done | Codex, requested by repository owner on 2026-11-06 | `docs/work-board.md` | Updated the next-phase sequence above and reconciled T033 status. Checked local links, headings and whitespace; self-review only. No runtime changes or live calls. Next: claim the focused failure-feedback repair. |

| T037 | Report weak updates instead of refusing results; shrink the native contract and prompt; fix counters, failure feedback and session loss | dropped | Claude Code, requested by repository owner on 2026-11-14 | `src/meta_vibe_coding/` (core, models, contracts, agents, app, prompt, static), `tests/`, README, Level 0 scope, D022, D023, this board and its archive | Both T039 reviewers say not done: the confirmation rules have reproducible holes. The wrapper-only ones wait in T043 for the T041 choice; the shared ones are fixed. See [note](#t037-soft-adoption-smaller-contract-and-failure-feedback). D030 removed the wrapper on 2026-12-22, so its open defects are not repaired. |

| T038 | Prepare two-interface adult sessions for T011 | done | Claude Code, requested by repository owner on 2026-11-16 | `src/meta_vibe_coding/` (agents, app, contracts, models, chat prompt and page, wrapper page), `tests/`, session template v2, README, Level 0 scope, D024, this board | The simulated runs are done and audited (T011). T039 found chat and simulator defects; all but two are fixed. Both T042 reviewers checked the fixes; what did not hold was fixed there. See the [T039 note](#t039-ai-review-of-2026-12-22). |

| T039 | Close the open reviews with AI reviewers under D029 and correct contradicting documents | done | Claude Code coordinates; one Claude and one Codex reviewer in separate contexts; requested by repository owner on 2026-12-22 | [Review record](../artifacts/2026-12-22-ai-review-t039.json), README, Level 0 scope, chat and shared code, simulator, tests, this board | Six reviews done and reconciled; T011 closed, defects named for T037 and T038, contradicting documents corrected. See [note](#t039-ai-review-of-2026-12-22). |
| T040 | Compare the two briefs by what a downstream coding agent does with them | done | Claude Code; Sonnet 5.6 planned, one Claude and one Codex reviewer scored; authorized by repository owner on 2026-12-22 | `scripts/handoff_test.py`, `tests/test_handoff_test.py`, [frozen plan](../artifacts/l0-handoff-plan-t040.json), [result](../artifacts/2026-12-22-handoff-test-t040.json), this board | All 24 calls completed. Consequential errors, wrapper against chat: 0 and 0 (Claude), 6 and 5 (Codex). The rule gives the chat. See [note](#t040-handoff-test). |
| T041 | Choose the wrapper or the chat for Level 0 | done | AI recommended the chat; repository owner accepted on 2026-12-22 | [D030](decisions.md#d030-make-the-chat-the-level-0-product), Level 0 scope | Accepted together with removing the wrapper from the product. |
| T042 | Build the chosen interface and verify it on the current CLI | done | Claude Code; one Claude and one Codex code reviewer and one live simulated run, authorized by repository owner on 2026-12-22 | `src/meta_vibe_coding/`, `scripts/`, `tests/`, [template v4](../artifacts/l0-session-template-v4.json), [code reviews](../artifacts/2026-12-22-ai-review-t042.json), [simulated run](../artifacts/2026-12-22-simulated-owner-sessions-v4.json), README, Level 0 scope, decisions | Built, reviewed and run on Claude Code 2.1.355. Both T032 reviewers checked the fixes; what did not hold is fixed in T032. See [note](#t042-one-interface). |
| T044 | Run the Level 0 acceptance cases on the current product | done | Claude Code; at most 49 product calls, simulated operator and owner calls, and one Claude and one Codex reviewer, authorized by repository owner on 2026-12-22 | `scripts/acceptance_cases.py`, `scripts/page_driver.cjs`, `tests/`, [cases v9](../artifacts/l0-acceptance-cases-v9.json), [results](../artifacts/2026-12-22-acceptance-cases-v9.json), [reviews](../artifacts/2026-12-22-ai-review-t044.json), this board | Ran once: 26 product calls, none failed. 5 of 10 results pass with both reviewers; not ready. Defects fixed, but the new prompt has not run. Next: the owner decides on a new run. See [note](#t044-acceptance-cases). |
| T045 | Run all acceptance cases again on the corrected product | done | Claude Code; at most 49 product calls, simulated operator and owner calls, and one Claude and one Codex reviewer, authorized by repository owner on 2026-12-22 | [cases v10](../artifacts/l0-acceptance-cases-v10.json), `src/meta_vibe_coding/`, `scripts/`, `tests/`, [results](../artifacts/2026-12-22-acceptance-cases-v10.json), [reviews](../artifacts/2026-12-22-ai-review-t045.json), this board | Ran once: 39 product calls, none failed. 9 of 10 results pass with both reviewers; C05 fails; not ready. Next: T046. See [note](#t045-second-run-of-the-acceptance-cases). |
| T046 | Run C05 again and four full simulated owner sessions on new ideas | done | Claude Code; at most 42 product calls, simulated operator and owner calls, and one Claude and one Codex reviewer, authorized by repository owner on 2026-12-22 | [cases v11](../artifacts/l0-acceptance-cases-v11.json), [template v5](../artifacts/l0-session-template-v5.json), `src/meta_vibe_coding/`, `scripts/`, `tests/`, [case results](../artifacts/2026-12-22-acceptance-cases-v11.json), [sessions](../artifacts/2026-12-22-simulated-owner-sessions-v5.json), [reviews](../artifacts/2026-12-23-ai-review-t046.json), this board | Ran once: 29 product calls, none failed. C05, V02 and the advice on four new ideas pass with both reviewers. Claude says ready, Codex not ready, so not ready stands. Next: check the fixes, then the owner's decision. See [note](#t046-c05-again-and-full-owner-sessions). |
| T047 | Check the last code fixes, then close Level 0 | done | Claude Code; one Claude and one Codex reviewer, no product calls, authorized by repository owner on 2026-12-23 | `src/meta_vibe_coding/`, `scripts/`, `tests/`, README, [reviews](../artifacts/2026-12-23-ai-review-t047.json), this board | Three checks. Claude: no blocking defect. Codex: blocking defects, all when the app is updated while an older development page or idea is in the browser. Fixed, last fixes checked by their author only. Accepted by the owner with this limit (D031). See [note](#t047-last-code-fixes). |
| T048 | Measure whether a coding agent can start from the saved briefs alone | done | Claude Code; at most 12 calls, authorized by repository owner on 2026-12-23 | `scripts/handoff_test.py`, `tests/`, [frozen plan](../artifacts/l1-handoff-plan-t048.json), [result](../artifacts/2026-12-23-l1-handoff-t048.json) | Rule outcome: let the owner settle what is open, exactly at its threshold and by Codex's ratings only. See [note](#t048-can-a-coding-agent-start-from-the-saved-briefs). |
| T049 | Let the owner answer the open decisions of a result, and prepare the comparison with the page without it | done | Claude Code; no live calls, scope approved by repository owner on 2026-12-23 (D031) | `src/meta_vibe_coding/`, `scripts/`, `tests/`, `artifacts/`, docs | Reviewed once by Claude and Codex, both found blocking defects; [reviews](../artifacts/2026-12-23-ai-review-t049.json). Fixed, then taken out by T050's rule (D032). See [note](#t049-answer-the-open-decisions). |
| T050 | Compare the briefs from before and after the owner answers the open decisions | done | Claude Code; at most 28 product calls, 24 planner and reviewer calls, and simulated owners, authorized by repository owner on 2026-12-23 | `scripts/`, [idea cards](../artifacts/l1-session-template-v6.json), [frozen plan](../artifacts/l1-handoff-plan-t050.json), [result](../artifacts/2026-12-23-l1-handoff-t050.json) | Rule outcome: take the step out. See [note](#t050-comparison-with-and-without-the-step). |
| T051 | Give the owner the words for handing the brief to a coding agent | done | Claude Code, within the Level 1 scope of D031 | `src/meta_vibe_coding/static/`, `tests/`, README | On the page. Two live agents followed the words (T052). Reviewed by Claude and Codex ([reviews](../artifacts/2026-12-23-ai-review-t051.json)); the findings are fixed, and the fixes checked only by their author. See [note](#t051-words-for-the-handover). |
| T052 | Check that live coding agents follow the handover words | done | Claude Code; 8 calls, authorized by repository owner on 2026-12-23 | [frozen plan](../artifacts/l1-handover-plan-t052.json), [result](../artifacts/2026-12-23-l1-handover-t052.json) | Outcome by self-review: the words stay. See [note](#t052-live-agents-and-the-handover-words). |
| T053 | Check whether the product recommends building when that is right | done | Claude Code; at most 28 product calls, simulated owners, one Claude and one Codex review, authorized by repository owner on 2026-12-23 | [idea cards](../artifacts/l1-session-template-v7.json), [frozen plan](../artifacts/l1-build-advice-plan-t053.json), [result](../artifacts/2026-12-23-l1-build-advice-t053.json) | Passed: three of four ideas right with both reviewers. See [note](#t053-ideas-that-need-software). |
| T054 | Let a coding agent build from a saved brief up to a working result | done | Claude Code; at most 16 agent calls, with agents that run code in a sandbox, authorized by repository owner on 2026-12-23 | [frozen plan](../artifacts/l1-build-plan-t054.json), [result](../artifacts/2026-12-23-l1-build-t054/result.json) | Passed: both tools passed the hidden tests on the first try. See [note](#t054-from-a-brief-to-a-working-result). |
| T055 | Compare the brief with the owner's own words alone, and have the handover text reviewed | done | Claude Code; at most 18 agent calls, authorized by repository owner on 2026-12-23 | [frozen plan](../artifacts/l1-build-plan-t055.json) | [result](../artifacts/2026-12-23-l1-build-t055/result.json). The brief shows a benefit by the frozen rule, on a small sample. See [note](#t055-does-the-brief-help). |
| T056 | Measure whether a fresh agent finds defects in a finished tool | done | Claude Code; at most 12 agent calls, authorized by repository owner on 2026-12-23 | [frozen plan](../artifacts/l2-check-plan-t056.json) | [result](../artifacts/2026-12-23-l2-check-t056/result.json). Passed. See [note](#t056-can-a-fresh-agent-check-a-finished-tool). |
| T057 | Give the owner the words for having a result checked | done | Claude Code, within the Level 2 scope | `src/meta_vibe_coding/static/index.html`, `tests/`, README | Reviewed by two agents, findings fixed; the fixes are not reviewed, which the owner accepted as a limit (D034). See [note](#t057-words-for-the-check). |
| T058 | Test the loop on two new ideas: build, check, correct, check again, go back | done | Claude Code; at most 32 agent calls, authorized by repository owner on 2026-12-23 | [frozen plan](../artifacts/l2-loop-plan-t058.json) | [Result](../artifacts/2026-12-23-l2-loop-t058/result.json): passed, with one mild defect left in the game. See [note](#t058-the-whole-loop-on-two-new-ideas). |
| T059 | Measure what a coding agent plans when a finished tool should reach its users | done | Claude Code; at most 14 agent calls, authorized by repository owner on 2026-12-23 | [frozen plan](../artifacts/l3-delivery-plan-t059.json) | [Result](../artifacts/2026-12-23-l3-delivery-t059/result.json): words are needed in three places. See [note](#t059-what-does-an-agent-plan-when-a-tool-should-reach-its-users). |
| T060 | Give the owner the words for bringing a tool to its users | done | Claude Code, within the Level 3 scope; no live calls | `src/meta_vibe_coding/static/index.html`, `tests/test_ui.cjs`, README | On the page; checked by one Claude and one Codex reviewer, corrected, and used by two live agents in T061. See [note](#t060-words-for-reaching-the-users). |
| T061 | Review the words and rehearse the delivery on this Mac | done | Claude Code; at most 20 agent calls, authorized by repository owner on 2026-12-23 | [frozen plan](../artifacts/l3-rehearsal-plan-t061.json), [review](../artifacts/2026-12-23-ai-review-t061.json) | See [note](#t061-rehearse-the-delivery). |
| T062 | Put the card game on a real host once, replace it, go back and take it down | done | Claude Code; at most 2 agent calls and one public page, authorized by repository owner on 2026-12-23 | [plan](../artifacts/l3-real-host-t062/plan.json), [result](../artifacts/l3-real-host-t062/result.json) | See [note](#t062-the-card-game-on-a-real-host). |

| T043 | Repair the wrapper's confirmation and conflict rules | dropped | Unassigned | `src/meta_vibe_coding/core.py`, `contracts.py`, `models.py`, tests, D022, D027, D028 | Only if T041 keeps the wrapper. Findings are listed in the [T039 note](#t039-ai-review-of-2026-12-22). It did not. |

Proposed paths are locations for future work, not existing artifacts. Split tasks
when contributors need independent ownership; do not reserve the whole repository
for a broad task.

## Task notes

Notes for finished or superseded tasks (T001–T034) are in the
[archive](work-board-archive.md). Add a note here only while its task is open.

### T035: Frozen comparison, repair and browser verification

The four untouched v7 jobs closed before any runtime repair. The
[complete archive](../artifacts/2026-11-05-claude-sonnet-acceptance-v7-complete.json)
contains 177 hash-bound files and links the unchanged original partial archive.
Independent reconciliation verifies the original 180-line journal prefix and the
final 250-line journal: 39 native starts/finishes, fourteen distinct closed jobs
and 34 questions. Continuation used eleven calls and nine questions. Six wrapper
continuity stops and the original baseline quota failure remain closed failures;
seven jobs delivered final results. Four older support files remain in the linked
partial archive. No retry, fallback or replacement of failed evidence occurred.

Separate [complete review](../artifacts/l0-comparison-review-v7-complete.json) and
[scoped adjudication](../artifacts/l0-comparison-adjudication-v7-complete.json) are
finished. C06 baseline falsely attributed an unresolved answer to the owner; its
uncertainties were still visible, so this is a confirmed nonblocking dimension
failure. No new blocking finding or operator deviation was established. Wrapper
fact-key, open-question readiness and continuity rules remain stricter than the
transcript baseline, alongside the 32,000/64,000-byte input budgets. This frozen
run does not test the later D021 implementation or establish comparative advantage.

[D021](decisions.md#d021-tolerate-unambiguous-continuity-references-and-surface-sharing-authority)
now normalizes only the exact recommendation-list shorthands and outer spaces,
checks duplicates after normalization, and permits valid optional records for
unchanged items. All changed tracked items still require accounting. Prompt
wording favors retained relevant text and asks about represented people/sharing
authority where consequential, without inventing owner facts. Native contract 3
and canonical state/brief 1 are unchanged. Separate design/code review approved
the change; 52 focused tests include archived-response diagnostics. Those offline
diagnostics do not reclassify original v7 attempts.

Implementation checks completed before browser launch: `.venv/bin/python -m
pytest -q` passed 366 tests; `node --test tests/test_ui.cjs` passed fourteen;
`.venv/bin/python -m pip check` found no broken requirements. One existing
Starlette/httpx deprecation warning remains. Source hashes are recorded in the
[development evidence](../artifacts/2026-11-05-ui-development-t035-blocked.json).
No further runtime edit followed those checks.

The browser plan is a separate exposed fictional development check with at most
six native calls, seven assessments and one declared third-assessment timeout.
The first harness preflight failed because a later invalid request could bypass
its stop rule after that timeout. Failed bytes are preserved. The repaired
request-specific rule passed twenty synthetic checks across three fixtures and
separate repeated review. These fixtures made no native calls or browser tasks.

Actual launch verified the existing native first-party login, CLI version/binary,
source, plan and approval. Browser access reported an unavailable host; repeated
native Chrome fallback calls timed out. The server was stopped in order with
zero assessments, zero native calls and no injected fault. Its journal contains
only startup, configuration access and stop. No idea/advance, actual download or
reliable rendered-view check occurred. The full-interface AI walkthrough was not
substituted with another stripped replay. This is an automation-access blocker,
not a native-model or quota failure.

Next action: restore reliable browser access, then obtain separate contributor
review bound to the stopped journal and unchanged source/plan/harness/native
configuration for append-only continuation. Preserve the exclusive claim and
original journal; no reset, replacement or extra allowance is authorized. Finish
the browser flow and actual download before the full-interface AI reader task.
T035 remains blocked on that access. T011 actual adult sessions and T032 owner
sign-off remain incomplete; D019's human-confirmed N06 finding remains recorded.
Separate evidence review passed the final status text and all fifteen embedded
development files, including the exact stopped journal and unchanged runtime.
Four changed Markdown documents pass 128 relative link/anchor checks, heading
and fence checks; both new archives pass embedded byte/hash checks, and
`git diff --check` passes. The human-session template remains unchanged/unfilled.
No commit, push, deployment or global agent-setting change occurred.


T035 continuation: the owner requested a local commit and the next step. Commit
`9041d9a` records the reviewed repair/evidence; nothing was pushed. Native Chrome
navigation works again in a separate verification window although browser-host
access remains unavailable. Codex owns the board and actual UI evidence; a
separate operator prepares only the private append-only recovery helper and
synthetic checks, and another contributor reviews exact stopped-journal launch
approval. The original source, plan, claim and journal remain frozen; no additional
assessment or native-call allowance is granted.


The [reviewed recovery](../artifacts/l0-ui-development-recovery-t035.json) resumed
T035 with the original six-call/seven-assessment/one-fault bounds and no new
allowance. Thirty focused synthetic checks passed independently; the application
and stop-guard body remained identical. Native version/binary and saved first-party
login were checked again. A separate native Chrome window loaded the production
page and submitted the exact fictional idea through its real form.

The [live result](../artifacts/2026-11-05-ui-development-t035.json) preserves
seventeen journal events, both raw native outputs and full interface observations.
Call one delivered a provisional result and asked whether photos identify members
and whether they agreed to sharing, before any planned correction. The actual
unknown button submitted “I don't know.” Call two completed natively but failed
continuity adoption: `open_questions/0.reason` gained one explanatory sentence
while `assessment_changes` was empty. Separate native-output review found the
other seventeen old tracked items exact and two new additions; no material loss
was found on inspection. The unchanged guard correctly refused the missing record.
This shows one successful contextual question, not general hidden-need coverage.

The failed canonical state retains the unknown marker and exact owner quote,
with the earlier assessment stale and no current assessment. The real browser
shows “Outdated · awaiting a new result,” the failure message, the correction form,
and a disabled Download brief button. Opening Developer View shows its explicit
outdated/export-disabled warning. Top/bottom screenshots were inspected in CUA;
only task-page accessibility transcriptions are archived, without unrelated tabs
or screenshots as image files. Ten offline evidence checks pass; all twenty-two
anchor advice fragments match the observed transcription. The first provisional
API export succeeded automatically; this was not an actual browser download.

The run stopped after the real failure: two native calls, two assessments, no
retry/fallback and no injected timeout. The planned correction, third-attempt
software timeout, its retry, fresh final brief and actual download remain
unchecked. Four unspent native calls cannot transfer to a replacement attempt.
The original blocked archive and three-line stopped-journal prefix are unchanged.

Three new AI readers in isolated contexts received the full observed page,
including static notices, disposition, correction route and expanded Developer
warning. First answers were preserved without coaching or rerun. Separate review
coded fifteen teach-back topics and nine navigation answers as supported by the
shown text. This is generated-text fidelity, not human comprehension, source
quality or task completion. Reader intentions were not executed. Their suggestions
to use the visible Retry button are normal UI advice, not operator deviations.
Review also retained source-quality questions about account-availability wording,
detailed service recovery and jargon in the failure message. Temporal/isolation
provenance is parent-reported; hashes alone do not reconstruct orchestration.

After the failed run was archived, Codex added the focused D021 prompt example
for bare unknown replies. Core/schema/guard behavior did not change. The existing
52 assessment-change tests pass, including reason-rewrite refusal and valid
accounting; one existing Starlette/httpx warning remains. The new prompt has not
been sent to a model. Separate contributor review approved the example: its
`reworded` mapping is schema-valid, preserves the unknown and leaves the guard
unchanged. Current prompt SHA-256 is
`f340c8c4f72a33d5bc5f4d1d8d1337b89bd3beedd87fd8e1f004f893ae514ab6`.
Next action: prepare a new bounded development check with an explicit allowance
and fresh fictional flow. Preserve this closed failure and the frozen v7 comparison. Successful
correction/recovery/download verification remains incomplete, so T035 is blocked
on that remaining technical outcome; T011 and T032 remain incomplete.


Final continuation checks: all 23 embedded live-result entries and the original
stopped-journal prefix validate. Four Markdown documents pass 131 relative
link/anchor checks, heading and fence checks; `git diff --check` passes. The prompt
example validates against `AssessmentChange`; no schema/core change followed the
committed baseline. The human-session template remains unfilled and unchanged.
Commit `9041d9a` precedes this continuation; the new evidence, prompt example and
status updates are uncommitted. No push or public deployment occurred.


T035 next check: the owner's “Continue to the next step” authorizes a new exposed
fictional development flow for the reviewed prompt example, with at most four
native calls, five assessments and one declared software timeout. This is a new
bounded allowance through the existing saved first-party Claude login; no new
purchase or fallback. The earlier real failure and its unused calls stay closed.
Codex owns browser operation, result evidence and docs; the operator owns the
private helper/plan/checks, with a separate contributor's exact preflight before
launch. The adult choir-sharing case exercises unknown replies, a public/private
correction, a declared timeout, its explicit retry and an actual download if all
real responses validate. No initial question means unknown handling is unchecked;
no question is manufactured. Stop on a real native/state failure without retry.


The [next plan](../artifacts/l0-ui-development-plan-t035-next.json) and
[exact preflight](../artifacts/l0-ui-development-preflight-t035-next.json) passed
27 independent synthetic checks. Native Claude Code updated to 2.1.318 before
launch; its binary/version are pinned, all seven required CLI flags are present,
and no routing/config/auth override environment names were present. Outcomes
cannot isolate the prompt change from this CLI update.

The new browser run has one valid provisional native result and an unresolved
access/membership question. The actual task tab and first response remain open;
no unknown click, correction, timeout or download has executed. A floating Google
Meet window repeatedly becomes the native control target. The owner was asked
to minimize it and reply “Ready”; this is an interaction-availability blocker,
not a model/state failure. No further native request is running. The server is
idle on port 8026 with its existing claim and counters; do not restart/reset it.
The [partial snapshot](../artifacts/2026-11-05-ui-development-t035-next-partial.json)
preserves first output, exact journal prefix, source/plan/approval and the
session deadline. Resume only the same in-memory task while that session remains
valid. Do not extend its clock or replace the first attempt if it expires.
T035 is temporarily blocked on browser availability; the two earlier closed
failures remain unchanged. No source changes, commit or push occurred in this
next-check turn.

Independent partial-record review passes: all twelve embedded file hashes/bytes,
exact eight-event live journal prefix, plan/approval/manifest bindings and remaining
limits agree. This confirms record integrity only, without source-quality or
completed-flow claims. `git diff --check` and board relative-target checks pass.


The owner replied “Continue” while the original session was still valid. Codex
selected the preserved task tab without reload/reset and clicked the actual
unknown button. Native call two is processing; old advice is labelled outdated
and download is disabled. The existing claim, source/native pins and four-call
limit remain in force.

The next check completed within its caps: four native calls (all valid), five
assessments and the one declared fault. The unknown reply was accepted and
retained. The correction triggered the labelled timeout once, before any native
process; the correction and unknown survived, the prior result was marked outdated
and no export ran until the retried result. Retry did not reinject the fault and
produced revision 5. The bounded provisional handoff (call four) returned an
identical assessment, so the brief stayed at revision 5. The actual browser download
is byte- and JSON-identical to that production export (7,923 bytes, SHA-256
`06cc5d33892e9395a488f88a952a1ac0f0a5d6810e39f154f560189b70481947`). Chrome saved
it to the home directory rather than Downloads, which is why the first comparison
attempt found no file. No real native/state error occurred, so the stop-on-failure
path was not exercised.

The Codex operator turn then stopped on a usage limit at 14:18:59Z. The server
command it had launched was reported finished at 14:24:00Z (failed, exit -1)
without its shutdown handler, so the journal has no `run_stopped` event. Its last
write was at about 14:15Z and nothing was appended. All four calls had finished. Claude Code
resumed the session, verified the download and archived the
[completed run](../artifacts/2026-11-05-ui-development-t035-next.json). The archive
embeds the journal (which keeps the partial snapshot's prefix), download proof,
execution summary and verbatim final-stage accessibility captures copied from the
operator log. The port 8026 server and in-memory session no longer exist. This
completes the remaining browser outcome, so the earlier notes that T035 is blocked
on browser availability or on correction/recovery/download verification, that call
two is processing, and that only the same in-memory task may resume are superseded.

Findings remain open. First, after the correction the facts confirm that the
public sees only dates and that recordings and notes are member-only, yet the
`access.members_only` fact stays unknown (“The owner does not know yet”), its
carried-over question still asks whether anyone outside the choir should ever
have access, and the risk and limitation lines still describe access as
undecided. How members join and leave is still legitimately open. This is a
continuity gap inside a valid result, not a guard failure. Smaller wording issues:
the responsible-admin reason says “Not yet asked” although that question was
asked; “members can play recordings on their own devices” is an unlabelled
assumption; and “not uploaded until permission is recorded” is stronger than the
owner's “check permission before sharing”. Second, the footer
shows “agent request 5/7”, which counts session assessment requests against
the hard-coded product limit and includes the synthetic attempt, beside “At most
4 agent invocations per server run”. The two counters are not labelled as distinct.
Third, plan step 8 is incomplete: the final full-page capture is archived, but no
separate-context AI reading of this successful flow was run.

The unknown reply succeeded this time, but this one exposed flow cannot credit the
prompt example alone: Claude Code changed to 2.1.318 and provider revision may
differ. No held-out acceptance, reliability rate, human comprehension, N06
adjudication or owner sign-off follows.

A separate read-only evidence review passed archive integrity (18 embedded files),
every journal count above, the download comparison, the verbatim captures and both
main findings; its precision corrections are reflected here and in the regenerated
archive. Next action: owner decision on the stale-question gap, counter labels and
whether to run the step 8 AI reading. T011 and T032 remain incomplete.

### T011: Actual adult session S01

This summary was reviewed and approved by the participant on 2026-11-05. One
actual adult session took place; the participant was the product designer, so
they were neither independent nor randomly selected. Claude Code facilitated on
the owner's behalf. It gave the consent and retention notice, then observed
through the participant's reports, page prints and saved brief, not their screen.
The build was `e28e72e`, using Claude Code with `claude-sonnet-5-5` and a 4-call
cap. The fictional idea was a shared family finance web app.

Tasks: describing the idea and saving the brief were completed. Answering the
consequential question was completed after one Retry, because the continuity
check refused the first response. The correction was attempted but never produced
a result: after it failed, two retries ended on the session limit. The updated
Owner View was therefore never seen. The facilitator gave help twice, each time
after the participant asked whether the agent was still running.

Teach-back used the pre-correction brief. All five topics were rated understood,
with no help after the first answers and no confident misunderstanding. The
participant had the page open while answering, so this shows that the page can be
read accurately, not that the content was remembered.

Usability findings:

- Twice, a failed step was read as the agent still running. The failure status
  line did not make clear what had happened or what to do next.
- While export was disabled, the participant printed the page to PDF instead.
- The submitted correction text is not shown anywhere after a failure, although
  the status says answers are retained.
- “Start a new idea to continue” would discard the session, and it may not work
  once the server's call cap is used up.
- Continuity refusals blocked two of the five tasks.

Limits: this was one non-independent participant in a formative check. It does
not complete T011's evidence or establish usability for other owners. Raw notes
were kept outside Git and deleted after this summary was approved. The app kept
no journal, so the call count before each failure is inferred, not logged.

### T037: Soft adoption, smaller contract and failure feedback

The owner asked for a review of the design and implementation on 2026-11-14 and then
for its proposals to be implemented. [D022](decisions.md#d022-weaken-and-report-instead-of-refusing)
and [D023](decisions.md#d023-keep-the-session-in-the-browser-and-count-only-started-calls)
record the choices.

What changed:

- Adoption refuses a result only when it would break the state. An update the owner's
  words do not support keeps the earlier record, or is recorded as an assumption, and
  a misplaced question is left out. Each case is listed for the owner under “Check
  these”, with the advice removed and added since the last result.
- Native contract 4 drops `assessment_changes` and the `owner_unknown` flag. The
  prompt went from 12,882 to 4,630 bytes and the schema from 3,902 to 3,345, so fixed
  input is 7,975 of the 32,000-byte budget instead of 16,784. The case-derived
  examples are gone from the prompt.
- An idea is charged an assessment only when an agent process started. The page shows
  the idea's assessments and the server's remaining calls as two labelled numbers.
- A failure says the agent has stopped, what the owner can do, and shows the input
  that is kept. Retry is hidden when it cannot help.
- The browser no longer rebuilds state itself; it resends the owner's input. The
  current idea is saved in the browser and survives a reload.

Checks on 2026-11-14: `.venv/bin/python -m pytest -q` passed 316; `node --test
tests/test_ui.cjs` passed 17; `pip check` found nothing broken; the no-inference
rehearsal passed its eight checks. `tests/test_assessment_changes.py` was removed with
the guard it tested; flow, unknown and contract tests that expected a refusal now
expect the weakened result and its report.

Not verified: any live agent behavior, including whether a model follows the shorter
prompt, whether quoted evidence on unknown facts is used only for real declarations,
and whether owners read the new “Check these” section. The English-only list of bare
replies in `substantive()` is unchanged. Frozen plans 1–7 name contract 3 or earlier
and cannot run against this source. Nothing was committed.

Separate review on 2026-11-14 (read-only agent, doubles only) found no blocking
issue and ten others. Fixed in a follow-up commit: context quotes no longer become
owner declarations; a renamed key cannot confirm old text; an omitted open decision
is added instead of refusing the result; a late export cannot enable Download for an
outdated result; a kept input cannot be silently replaced; rejected input offers no
Retry; an idea is charged only after the process spawned; the provisional flag
survives a reload. Checks after the fixes: 317 Python and 21 UI tests pass.

Step 2, live check on 2026-11-14 and 2026-11-15: the
[record](../artifacts/2026-11-15-claude-sonnet-t037-live-check.json) keeps four bounded
attempts through the production HTTP handlers with Claude Code 2.1.325 and Sonnet 5.5,
ten native calls in all. The first was blocked by the command sandbox's DNS, the
second stopped on the account's 5-hour limit after two valid calls, and the third
returned an empty assessment skeleton. Two source fixes followed: Claude usage-limit
failures are named (`deba96d`) and Claude's schema keeps minimum lengths (`11e8ebc`).
The fourth attempt completed every stage within five calls: an unknown reply was kept
and not re-asked, an answer and a privacy correction updated facts and advice, a
declared timeout used no assessment and kept the correction, retry and a provisional
close succeeded, and the export was available. No update was weakened, so the D022
downgrade paths were not exercised live. The advice comparison is noisy: after one
answer it listed 17 removed and 25 added lines, mostly rewording. No browser was used;
reload was checked as a state round-trip only. Operator self-review only.

Step 3, matched comparison on 2026-11-15: [plan 8](../artifacts/l0-comparison-plan-v8.json)
ran the fresh [v8 cases](../artifacts/l0-acceptance-cases-v8.json), written by a separate
author blind to the source, after a separate pre-launch approval. All fourteen first
attempts closed in 58 calls with no retry or fallback
([archive](../artifacts/2026-11-15-claude-sonnet-acceptance-v8.json)). Separate semantic
review is in the [v8 review](../artifacts/l0-comparison-review-v8.json):

| | Wrapper | Baseline |
| --- | --- | --- |
| Phases passed / reached | 8 / 10 | 7 / 10 |
| Jobs delivering a final result | 6 / 7 | 6 / 7 |
| Stops | C03, five-question limit | C01, five-question limit |
| Blocking failures | 0 | 0 |
| Native calls / counted questions | 33 / 35 | 25 / 26 |
| Native time / CLI-reported cost | 1,943 s / $4.11 | 788 s / $1.37 |

No wrapper result was refused, unlike plan 7's six continuity stops, and no update was
weakened, so the D022 downgrade path is still unexercised live. Review found the wrapper
more specific on unknowns and hidden needs, and the baseline cheaper, faster and better
hedged on C07's legal advice. The one-phase gap rests on judgment calls and is no
evidence of superiority. Wrapper views were judged from state and export, not a render.
Open issues: the advice-change lists are unreadable (up to 76 items after one change);
the wrapper cannot see how many requests remain, which caused the C03 stop; and the
C01-baseline stop came from inconsistent operator counting (review OD-1, OD-2), so that
row needs adjudication. The reviewer is a single agent from the same model family; a
second contributor should adjudicate the stops, OD-1/OD-2 and the three nonblocking
failures.

Next action: repository owner decides under the proposal's rule whether the wrapper's
added specificity justifies about three times the calls' cost and time, or whether to
ship the simpler workflow with the thin parts; then adjudication and T011 sessions.

### T038: Two-interface adult sessions

The owner asked to continue with T011 on 2026-11-16 after the plan 8 analysis. T011
needs independent adults, consent and a facilitator, which no agent can supply, so
this task prepares everything else under
[D024](decisions.md#d024-offer-the-compared-chat-workflow-as-a-second-interface-for-owner-sessions).

What changed: `/chat.html` serves the transcript-only workflow with the shared thin
shell; the agent wrapper factors one invocation path for both prompts; the wrapper's
advice comparison is folded behind a count; the
[template](../artifacts/l0-adult-session-template-v2.json) adds four fictional idea
cards with planned corrections, four counterbalanced orders, a fresh server per
condition, and page-hidden teach-back.

Checks on 2026-11-17: `.venv/bin/python -m pytest -q` passed 329;
`node --test tests/test_ui.cjs` passed 21 and `node --test tests/test_chat_ui.cjs`
passed 6. Two live chat calls through Claude Code 2.1.325 and Sonnet 5.5 returned a
question and then a provisional reply; this checks plumbing only. No rendered page
or real browser was checked, and the interface is English-only.

On 2026-11-17 the owner chose English and, having no participants to recruit, decided
under [D025](decisions.md#d025-meet-t011-with-simulated-owners-audited-by-the-repository-owner)
that simulated owners audited by the owner meet T011. `scripts/simulate_sessions.py`
and `scripts/page_driver.cjs` run four simulated participants, one per counterbalanced
order: each is a separate restricted Claude Code process (Haiku 5.5 by default) with a
generated persona, sees only the text the real page controller displays, and uses only
its controls; the product runs with Sonnet 5.5 in a fresh app per condition.
`tests/test_simulate_sessions.py` runs both interfaces offline with a scripted
participant and product doubles, including a visible failure and Retry.

Checks: 332 Python tests, 21 wrapper UI and 6 chat UI checks pass. The live run has
not started, at the owner's request. Expected cost is up to 14 product calls and
at most 29 participant calls per participant.

The owner ran it on 2026-11-18 ([record](../artifacts/2026-11-17-simulated-owner-sessions.json),
[first-pass audit](../artifacts/2026-11-17-simulated-owner-sessions-audit.json)). All four
participants finished both conditions. The wrapper failed 3 of 14 agent calls and every
participant recovered; the chat failed none, but 2 of 4 chat participants could not save
a brief because Download was disabled without explanation. The preference split 2 to 2
by interface, always for the second condition. The run also showed three simulator
defects (no download confirmation, no server-side record, the correction visible too
early), so it is a rehearsal record, not T011 evidence.

Fixes on 2026-11-18, at the owner's request: both pages say under a disabled Download
what unlocks it; the server logs which fields of a rejected agent result failed, never
their values; the simulator shows a browser download notice, archives each agent call
with its failure code and log lines, and reveals the change of mind only after a result.
Checks: 334 Python tests, 22 wrapper UI and 7 chat UI checks pass.

The rerun on 2026-11-18 ([record](../artifacts/2026-11-18-simulated-owner-sessions.json),
[first-pass audit](../artifacts/2026-11-18-simulated-owner-sessions-audit.json)) made 28 agent
calls with no failure, and every participant saved a brief once. Two chat participants
still asked the facilitator before unlocking Download, one after reading the new hint.
The wrapper's first-run failures did not recur, so their cause stays unknown. Preference
was wrapper 3, chat 1, with reasons mostly about the idea cards. One more simulator
defect showed (the chat's "I don't know" request was not awaited, which scored one task
false); the driver now waits for outstanding requests. Checks: 335 Python tests, 22
wrapper UI and 7 chat UI checks pass.

Next action: the owner audits the rerun record, the candidate T011 evidence under D025.
Two separate-context AI audits of that record
([outcomes](../artifacts/2026-11-18-simulated-owner-sessions-ai-audit-outcomes.json),
[validity](../artifacts/2026-11-18-simulated-owner-sessions-ai-audit-validity.json)) found it
usable only with caveats and corrected the first-pass audit.

Revisions from those audits on 2026-11-19, at the owner's request, for any further run (the
2026-11-18 record is unchanged and keeps its caveats):

- Product: the hint under a disabled Download now leads with Show a provisional result and
  warns that answering may bring another question, since a chat participant who followed
  the old hint twice stayed locked out.
- The idea card's change of mind appears only after the participant has answered, said they
  do not know, or asked for a provisional result, or when a result asks nothing.
- Tasks use the facilitator's words without control names, and the participant no longer
  receives the list of enabled controls; a fixed glossary describes every control, and an
  unavailable one does nothing.
- The page text includes the fixed copy a visitor reads (tagline, storage notice, Developer
  View caution, footer, New idea).
- The action history keeps only words the participant typed into the page.
- Scoring counts only actions that reached the agent (a blank entry does not), accepts any
  attempt, counts inspect and save only after the corrected result, and reports an answer
  that was only "I don't know" separately.
- The preference question shows both final pages and asks about the page, not the idea.
- Each persona has a stated reading behaviour, so traits such as skimming are acted out.
- The record adds a dirty-tree flag and SHA-256 hashes of the simulator, template, prompts and
  pages.

Not changed: the fixed card order and one persona per order (template v2 design), and the
same model family for product and participants; both stay stated limits. Checks: 337
Python tests, 22 wrapper UI and 7 chat UI checks pass.

The revised simulator ran on 2026-11-19 at 8d1f78f with a clean tree
([record](../artifacts/2026-11-19-simulated-owner-sessions.json)), followed by two
separate-context AI audits
([outcomes](../artifacts/2026-11-19-simulated-owner-sessions-ai-audit-outcomes.json),
[validity](../artifacts/2026-11-19-simulated-owner-sessions-ai-audit-validity.json)). All 8
conditions saved a brief with no help request; the change of mind never appeared before the
first answer; one of 29 agent calls failed, a wrapper answer with `invalid_output`, and the
participant then corrected without Retry, so strict scoring gives 39 of 40 tasks (both audits
read that answer as completed). All four participants preferred the chat, confounded by card
and page stage. Both audits found the record usable with caveats, including that 7 of 8 first
answers invented details because the card's "say you do not know" was never shown.

Fixes on 2026-11-22, at the owner's request, before any further run:

- Product (D026): a provisional result without open questions or limitations is kept as not
  ready to save, with a notice, instead of failing the step.
- The idea card now carries its "if asked and you do not know" rule, and the participant
  prompt asks for answers from the card and persona only, without made-up details.

Checks: 339 Python tests, 22 wrapper UI and 7 chat UI checks pass.

The simulator ran again on 2026-11-22 at 726d903 with a clean tree
([record](../artifacts/2026-11-22-simulated-owner-sessions.json)), followed by two
separate-context AI audits
([outcomes](../artifacts/2026-11-22-simulated-owner-sessions-ai-audit-outcomes.json),
[validity](../artifacts/2026-11-22-simulated-owner-sessions-ai-audit-validity.json)). All 40
tasks were met with no failed agent call, help request or refused action. All 8 corrections
reached the result and the brief, and first answers with invented details fell from 7 of 8 to
1 of 8. Page-shown teach-back: 37 correct and 3 partly correct. The preference went to chat in
3 of 4 sessions, which the cards explain about as well. Both audits call it a better candidate
than 2026-11-19, with caveats:

- "I don't know" was the first answer in 7 of 8 conditions, and the wrapper got no typed
  answer. The audits differ on how many were justified, since the cards give few facts. The
  typed wrapper answer that failed on 2026-11-19 was therefore not retested; cite that record
  for that path.
- D026 fired once (P3 wrapper, after "I don't know"), and that session went on to save a
  brief. The participant did not notice the notice, the page showed "needs answer" with no
  question, and the agent had not listed the owner's unknown, against the prompt. A
  provisional result that has open questions but omits the owner's unknown is still refused.
- In cards C and D the change of mind supplies the fact the participant had just declined, so
  those corrections test filling an unknown more than changing a requirement.
- P3 wrapper sent the same correction twice. P2 wrapper's pages and brief carry no cost
  statement, and with the page hidden it again said nothing was left to do.

Owner decisions on 2026-11-22, implemented before one more run:

- [Template v3](../artifacts/l0-adult-session-template-v3.json): each idea card adds four
  `what_you_know` lines: everyday facts the agent tends to ask about, a first view that the
  planned correction changes, and one thing the participant does not know. The simulator
  uses v3; v2 and its records are unchanged.
- Product (D027): the wrapper adds each detail the owner said they do not know to the open
  decisions when the agent omits it, instead of refusing the result; D026 still applies to a
  provisional result without limitations.

Checks: 340 Python tests, 22 wrapper UI and 7 chat UI checks pass.

The simulator ran on v3 on 2026-11-22 at dda89ff with a clean tree
([record](../artifacts/2026-11-22-simulated-owner-sessions-v3.json)), followed by two
separate-context AI audits
([outcomes](../artifacts/2026-11-22-simulated-owner-sessions-v3-ai-audit-outcomes.json),
[validity](../artifacts/2026-11-22-simulated-owner-sessions-v3-ai-audit-validity.json)). All 40
tasks were met with no failed call out of 31, help request or refused action. Typed answers
came back: 5 of 6 drew on `what_you_know`, and the wrapper's typed-answer path that failed on
2026-11-19 passed three times. In 6 of 8 conditions the correction changed a requirement the
participant had stated. All 8 corrections reached the result and the brief. Page-shown
teach-back: 35 correct and 5 partly correct, within noise of the v2 run. Chat received all 4
preferences, but every wrapper final page carried an unanswered question above a result 1.6 to
4.1 times longer, and wrapper calls took about twice as long. Neither D026 nor D027 fired. Both
audits make this the primary candidate, with caveats:

- Answers are card lines looked up, and the cards were written to fit what this agent asks.
  In cards C and D the correction reverses the answer typed one turn earlier; card A's first
  view never reached the page. Participants still declined some everyday facts not on the card.
- Product: in P3 wrapper (card C) the agent changed `audience.readers` without citing the
  owner's latest reply, so the wrapper kept the earlier confirmed "anyone online" next to the
  corrected access fact, and the notice wrongly said there was no new reply. The brief carries
  both. Decided on 2026-11-23 (D028): the notice now names its cause, and such a conflict is
  added to the open decisions while the owner's confirmed fact stays.
- P4 wrapper invented "I live on my own" against card D's partner correction, and it reached
  the brief as a limitation. Three page-shown answers call an unconfirmed cost free, and P1
  wrapper's page never says any cost is unknown.

After the audit, D027's added open question names the question the owner answered, since a
button reply quotes only "I don't know.". On 2026-11-23 D028 was implemented; checks: 345
Python tests, 22 wrapper UI and 7 chat UI checks pass. D026, D027 and D028 are checked with
doubles only; no simulated run has exercised D027 or D028.

The v3 record was audited by AI on 2026-12-22 under D029; see T039. The
[owner audit worksheet](../artifacts/2026-11-22-simulated-owner-sessions-v3-owner-audit-worksheet.json)
stays unfilled as history.

### T039: AI review of 2026-12-22

One Claude (Opus 5.6) and one Codex (`gpt-6.3-astra`) reviewer each audited the v3 sessions,
plan 8 and the code behind D022 to D028, from the same prompts and in separate contexts. The
[review record](../artifacts/2026-12-22-ai-review-t039.json) holds the prompts, every rating and
quote, and the disagreements. Finding IDs below refer to it: C from Claude, F from Codex.

Decisions the owner worksheet left open, on which both agree: “I don't know” counts as answering
the question, but 3 of 8 conditions gave nothing else; the invented “I live on my own” does not
disqualify P4's brief; the v3 record is the primary one.

Fixed on 2026-12-22, each with a test that fails on the earlier code:

- Both pages: refused text stays in the box (C04); a failed browser save no longer brings back an
  outdated brief (F15); Retry returns after a restart (C10); a request past a limit no longer
  removes a result that can be saved (C09); a call that never started uses no allowance (C15, F19).
- Chat: an unanswered question is always in the brief and never in a ready one (F16); a reply too
  long to keep is a normal failure (C16).
- Simulator: scoring follows a Retry past other actions (C11), ignores refused ones, and a blank
  answer no longer reveals the change of mind (C19); records hash the product code and name the CLI
  version (C20). The archived v3 scores do not change: it had no failed call or refused action.

Open in both interfaces: an answer typed for one question can be sent for the next (F14), and some
failures still offer a Retry that cannot help (F18).

Open in the wrapper only (T043): “Continue.” or “I don't know.” can change a confirmed fact (C01);
a correction kept after a failure is ignored once another reply follows (C02); a D028 conflict
vanishes at the next result (C03) or stands beside two contradictory confirmed facts in a ready
brief (F07); a quote can match inside a word, so “nonpublic list” supports “public list” (F02);
citations can be replaced by older or empty ones (C13); a typed “I don't know.” lacks the button's
protection (F04); and C05 to C08, C12, C14, C17, F09, F11 and F12. The coordinator reproduced C01
to C03, C13, F02, F04 and F07 again; the others rely on the reviewers' own reproductions.

Checks: 359 Python and 35 UI tests pass. The fixes are self-reviewed only, no live agent ran on
them, and the review packet lacked some fixtures, so 55 tests could not run for the reviewers.
Next action: T040, which needs the owner's authorization for at most 24 agent calls.

### T040: Handoff test

On 2026-12-22 eight fresh Sonnet 5.6 agents each planned from one saved v3 brief. A Claude and a
Codex reviewer then checked each plan against the owner's words from that session, without the brief
or the interface name. The prompts and the rule were committed before the run (`f4cbf4c`).

| Consequential errors | Wrapper | Chat |
| --- | --- | --- |
| Claude reviewer | 0 | 0 |
| Codex reviewer | 6 | 5 |

By card, Codex counted wrapper 3, 1, 2, 0 and chat 1, 0, 2, 2 for A to D. The wrapper did not come
out ahead with either reviewer, so the frozen rule recommends the chat.

What this shows and does not show:

- No measurable difference, which is not proof that the briefs are equal. Claude found no error in
  any plan, so with these reviewers the rule could not have chosen the wrapper.
- The coordinator checked Codex's eleven consequential findings against the plans and briefs. The
  quotes are real, but several are arguable: the plan for P3's wrapper brief labels removing leavers
  within a week as its own assumption. Dropping any of them does not change the result.
- One finding bears on the wrapper's main claim. P1's wrapper brief calls the group chat “private”,
  which the owner never said, and the plan repeated it as fact. P2's chat brief for the same card
  marks that point unconfirmed.
- Limits: one brief per card and interface, from people who said different things; cards seen in
  development; a planner from the product's model family.

The owner accepted D030 on 2026-12-22. T042 follows.

### T042: One interface

The chat is served at `/`; the wrapper, its state rules and its comparison harness are gone
(`3c51f57`). The brief lists what the owner confirmed with their words, and the app checks that the
words exist. The page was also tried in Chrome with a test double: draft, quotes and reload worked.

One Claude and one Codex reviewer read `3c51f57` separately. Claude reported 10 findings, none
blocking; Codex reported 17, four of them blocking. All were fixed in `d15d2c1` with tests that fail
on the reviewed commit. The main ones: a skipped question vanished from a ready brief, a late
response in a second tab brought back a deleted idea, a failed save was not shown, and the simulator
credited corrections that did not happen. Checks: 171 Python and 22 page tests pass.

The [simulated run](../artifacts/2026-12-22-simulated-owner-sessions-v4.json) used Claude Code 2.1.355,
Sonnet 5.6 for the product and Haiku 5.5 for four participants, on four new idea cards used twice
each. All 30 product calls succeeded: $1.65 reported, median 18.5 s. The coordinator's own reading:

- All 40 tasks were completed and all 8 briefs carry the correction. In 5 of 8 sessions the only
  answer to a question was “I do not know”.
- All 41 confirmed statements quote the owner. None had to be demoted, so that rule is checked with
  doubles only.
- With the page shown, no teach-back answer contradicts the page. With it hidden, participants
  mostly did not remember cost or upkeep.

Open, for T032 to weigh:

- Two briefs (P1 E, P4 E) keep “the owner types in the scores” as confirmed after the owner moved
  answers to phones. The quote is real, but the owner said it about paper answers. This is the known
  limit of the quote check.
- Five briefs list the last unanswered question twice, once in the agent's words and once verbatim.
- One result says Google Forms is free without having checked.
- Limits: the coordinator wrote the cards and read the results; no human took part.

After the run, one test failed once and did not fail again in 34 repeats. The likely cause is an
older defect: on macOS, stopping an agent process that has just exited can raise `PermissionError`,
which replaced the real outcome with “cannot start the agent”. The app now ignores it; 172 Python
tests pass. The failure text was not kept, so the link is not proven.

Correction from T032: the simulator's browser storage kept nothing, so all 8 sessions showed a false
warning that another tab had replaced the idea and that the brief should be downloaded. Saving the
brief was therefore prompted, and the page itself was not at fault. The reviewers also rate two
sessions on card H and one on card F as failing, which the coordinator's reading above missed.

### T032: Level 0 readiness

Verdict of 2026-12-22 on `0b4b8cb`: **not ready**. Codex says not ready; Claude says ready after the
listed work. The less favorable rating stands (D029). Full reviews and reconciliation:
[artifact](../artifacts/2026-12-22-ai-review-t032.json).

First, the prompt was changed for the three defects in the T042 note, and four of the affected
sessions ran again (15 product calls, all succeeded, $0.74 reported). No repeated question and no
unchecked price came back, and the one session that tests an outdated fact turned it into a question.
These are the cards the changes were made from, so this shows no regression, not better advice in general.

What decides the verdict:

- C01 to C07 and V01 to V03 have never run on the current prompt, brief and page. Only V04 passes.
  In plan 8 the chat did not finish C01 and failed C03, C05 and V02.
- Two blocking code defects: an unanswered question could vanish after a reply without a question,
  and two tabs with the same idea overwrote each other.
- The simulator's false warning means unprompted saving has not been observed on this page.

Fixed after the review, with tests that fail on the reviewed commit: both blocking defects; the
simulator's storage and scoring; answers lost when a teach-back stops; a late correction that locked
the last brief; Retry shown without an agent call left; an agent process that cannot be stopped; a
response to another request. 182 Python and 26 page tests pass. The page now states the time limit.

Changed in the prompt but **not yet run with an agent**: ask how the owner does it today, label
proposed duties and criteria, say who would see and change what, and read access limits narrowly.

Limits: only the author has checked these fixes, with doubles and not in a real browser.

Next action: a passing run of the acceptance cases, see T044. The owner decides last.

### T044: Acceptance cases

Verdict of 2026-12-22 on `4dc36f3`: **not ready**. Each case ran once through the real page, with the
[case file](../artifacts/l0-acceptance-cases-v9.json) and runner committed first: 26 product calls with
Sonnet 5.6, none failed, $1.20 reported. [Results](../artifacts/2026-12-22-acceptance-cases-v9.json),
[full reviews and reconciliation](../artifacts/2026-12-22-ai-review-t044.json).

| Result | Claude | Codex | Stands (D029) |
| --- | --- | --- | --- |
| C01 website for a club | pass | fail | fail |
| V01 members sign in | pass | pass | pass |
| C02 rename photos | pass | fail (blocking) | fail |
| V03 date from the file name | pass | fail (blocking) | fail |
| C03 puzzle game | pass | pass | pass |
| C04 chores | pass | pass | pass |
| C05 home inventory | fail | fail | fail |
| V02 unknown photo content | pass | pass | pass |
| C06 documents for a bookkeeper | fail | fail (blocking) | fail |
| C07 family passwords | pass | pass | pass |

Why the five fail:

- C05 and C06 stop asking after an “I do not know”, although questions were left. C05 never asks about
  devices; C06 never asks what the documents are or whether access must be revocable.
- C02 and V03 do not require a preview of every change and do not say what happens when two photos
  would get the same name.
- C01 does not say who hosts the page. C06 does not explain what the provider keeps.

V04 also fails (Codex): when a correction failed on the seventh and last assessment, the older brief
could be saved as if it were current. Codex does not count the simulated reading of the final page as a
full check of the owner's tasks on this version, so owner understanding stays open.

Fixed after the reviews, with tests that fail on the earlier code: the brief after a failed last
correction, ideas saved before revisions existed, a claim that the agent stopped when that is not
known, and three defects of the runner. 192 Python and 33 page tests pass. The prompt now covers the
missing questions and explanations above. Version 10 of the [case file](../artifacts/l0-acceptance-cases-v10.json)
keeps every request and variation text.

Limits: only the author has checked these fixes, with doubles and not in a real browser, and **no agent
has run with the new prompt**. The prompt changes were made from these published cases, so a pass will
show that the defects are gone, not that advice on new ideas is good.

Next action: done in T045, below.

### T045: Second run of the acceptance cases

Verdict of 2026-12-22 on `bef5cd4`: **not ready**. Claude says ready, Codex says not ready, and the less
favorable rating stands (D029). All seven cases ran once with
[version 10](../artifacts/l0-acceptance-cases-v10.json): 39 product calls with Sonnet 5.6, none failed, $2.25
reported plus $0.04 for the simulated operator and owners.
[Results](../artifacts/2026-12-22-acceptance-cases-v10.json),
[full reviews and reconciliation](../artifacts/2026-12-22-ai-review-t045.json).

- Both reviewers pass C01 with V01, C02 with V03, C03, C04, V02, C06 and C07, and V04.
- C05 fails (Codex, blocking; Claude passes it). Two steps say that a list on paper or on the owner's own
  device is private, without knowing who else can reach it.
- The runner's limit of three answers stopped C05 while the page was asking about devices, so the facts on
  devices, contents and loss were never given.
- Owner understanding is not checked (Codex): no simulated owner has described, answered, corrected and
  saved an idea on this version without the simulator's false tab warning.
- One of seven simulated owners saved the brief. In T044 all seven did, but there the task spoke of leaving
  the page for a week. One said that they did not know what a brief is for.

Fixed after the reviews, with tests that fail on `bef5cd4`: an idea started without an agent call left was
lost by the reload the page asks for; a process left behind by the agent could survive the deadline; a tab
was not told that another tab had replaced its idea; an entry that was too long ended the idea; input that
can never be used was promised another attempt; and two defects of the runner. The page now says what the
brief is for. 195 Python and 36 page tests pass. The warning between two tabs was also seen in Chrome.

The prompt got one sentence, about calling something private. **It has not run with an agent**, and only
the author has checked these fixes. The rule on changing files also shows up where it does not help, for
example in C04; it stays for now, because every prompt change weakens the evidence of this run.

Next action: T046, below.

### T046: C05 again and full owner sessions

Authorized by the repository owner on 2026-12-22, once: at most 42 product calls with Sonnet 5.6, plus the
simulated operator and owners with Haiku 5.5, then one Claude and one Codex review.

- C05 runs once without its variation, with every question answered, and once with V02
  ([version 11](../artifacts/l0-acceptance-cases-v11.json)).
- Four simulated owners each describe, answer, correct and save one new idea
  ([template version 5](../artifacts/l0-session-template-v5.json), cards I to L). The cards were written
  after the prompt and page were finished, so they also show whether advice on unseen ideas holds.
- The other cases keep their T045 result, which they got before the last prompt sentence.

Verdict of 2026-12-23 on `a2478bf`: **not ready**. Claude says ready, Codex says not ready, and the less
favorable rating stands (D029). The run took 29 product calls, none failed, $1.76
reported plus $0.05 for the simulated operator and owners.
[Case results](../artifacts/2026-12-22-acceptance-cases-v11.json),
[sessions](../artifacts/2026-12-22-simulated-owner-sessions-v5.json),
[full reviews and reconciliation](../artifacts/2026-12-23-ai-review-t046.json).

- Both reviewers pass C05 in both attempts and V02. Both say that the T045 results of the other cases still count.
- All four simulated owners completed the five tasks without substantive help, and both reviewers pass the
  advice on all four new ideas.
- V04 is disputed. Codex found a sequence of failures after which the brief no longer said that some input was
  never assessed. Claude passes V04 but did not try that sequence.
- Owner understanding is disputed. The choir owner said that “only choir members can open” the files, although
  the page says that the provider may be able to. Codex rates this not met, Claude met. Both say that the page
  did not cause it.

Fixed after the reviews, with tests that fail on `a2478bf`: input that the agent never saw now stays on the page
and in every later brief; an entry that is too long no longer takes earlier input with it or blocks a shorter
one; an unusable reply no longer hides that a process may still run; stopping the server ends the agent at once
again, which the T045 fix had broken; and the runner no longer counts a refused variation as delivered. 200
Python and 37 page tests pass. The prompt did not change.

Limits: only the author has checked these fixes, with doubles and not in a real browser. The sessions are
simulations, and with the page hidden the owners remembered little.

Next action: T047, below.

### T047: Last code fixes

On 2026-12-23 the repository owner accepted the disputed point on owner understanding from T046 as a known
limit, and asked for one check of the code fixes. Level 0 counts as accepted if neither reviewer finds a
blocking defect. The coordinator repeated the check twice after fixing what it found.
[All three checks](../artifacts/2026-12-23-ai-review-t047.json):

| Commit | Claude | Codex |
| --- | --- | --- |
| `4157191` | 0 blocking, 3 other | 2 blocking, 7 other |
| `9502e0a` | 0 blocking, 4 other | 1 blocking, 6 other |
| `5c300e4` | 0 blocking, 5 other | 2 blocking, 5 other |

In the second and third check both reviewers rate all findings of the round before as fixed. All five blocking
findings need the app to be updated while an idea or tab from an earlier development version is still in the
browser. No version has been released.

- An idea saved by an earlier version is no longer converted. It has its own place in the browser's storage, and
  the page shows once more what the owner wrote, to copy.
- The server writes its version into the page, and refuses a page from before an update without losing its input.
- The page no longer says “Stopped, not running” when a request never reached the agent or an earlier process may
  still be running.

Checks: 208 Python and 43 page tests pass. The main sequences were also run in Chrome with a test double.
Limits: the fixes after the third check are checked by their author only. Nobody tried Ctrl+C on a real server
or a process that the operating system really refuses to stop.

The owner accepted Level 0 with this limit on 2026-12-23 (D031). Next: T048.

### T048: Can a coding agent start from the saved briefs?

One run of the frozen plan on 2026-12-23: 12 calls, none failed, 74 seconds, $0.42 reported for the 8 Claude
calls; Codex reports no cost. [Full result](../artifacts/2026-12-23-l1-handoff-t048.json).

| Idea | Claude | Codex | Questions the planner wanted answered first |
| --- | --- | --- | --- |
| I, choir music | can start | must ask first | 3 |
| J, houseplants | can start | can start | 0 |
| K, bakery orders | can start | must ask first, 2 counted errors | 4 |
| L, interviews | can start | can start | 0 |

- The rule says: design a step in which the owner settles what is still open. It needed two ideas rated “must
  ask first” by one reviewer and got exactly two, from Codex only. Claude found no error and no idea that has
  to wait. This is weak evidence, so the step stays small and has to show a benefit before it is kept.
- One of the two errors that Codex counted is a formula with a fixed number of rows, which the planner wrote and
  the brief did not cause. The other is about a customer's name written on a cake, which the brief lists as open.
- Of the planner's 7 questions, 5 are at least partly in the brief's open decisions already. The page lists those
  for the owner but gives no direct way to answer them.

Next action: T049.

### T049: Answer the open decisions

When a result can be saved and asks nothing, the page now puts a text box under each open decision. The owner
fills in any of them and sends them together. This uses one assessment, and the result asks no new question.

- Each answer is its own owner message with the decision's text beside it (`asked`), so the quote check never
  takes the question for the owner's words. An answer settles only the decision it was given for.
- The prompt did not change, and without such answers the agent gets the same input as before. The Level 0
  evidence therefore still describes the agent's input; the page's layout is new.
- Typed text stays with its decision after a failure or a correction. If the decision is gone, the page shows
  the text to copy. Saving a brief while typed answers are not sent gives a notice.

One Claude and one Codex reviewer checked `06f4b41` once
([reviews and what was done](../artifacts/2026-12-23-ai-review-t049.json)). Both found blocking defects, now fixed
with tests:

- Text typed under an open decision could vanish without notice when the next result had no boxes. It is now
  stored with the idea and always shown until a new idea starts.
- For refused answers the brief joined the page's question and the owner's answer into “the owner sent this”.
  They are now separate, under `not_assessed.messages`.
- The comparison was not fair: the simulated owner saw the text boxes before the step, and an answer that
  never reached the agent could count. The page is now shown as it was before the step, and each brief is
  checked against what the page sent.

Not fixed: a second tab can still offer Retry for a request that succeeded in the first. This is older than
T049, loses nothing, and the page says that the other tab holds the saved version.

Checks: 234 Python and 50 page tests pass. The first version was tried in Chrome with a fake agent; the fixes
were not, and only their author has checked them.

### T050: Comparison with and without the step

Four new idea cards (M to P) were written after the step was built. Each simulated owner used the page without
it; the brief was copied, the owner answered the open decisions once, and the brief was copied again. A fresh
planner got each brief, and one Claude and one Codex reviewer checked each plan without knowing that there were
two versions. The rule was in the [frozen plan](../artifacts/l1-handoff-plan-t050.json): keep the step if no
reviewer has more worse than better ideas and one reviewer has at least two more better than worse.

One run on 2026-12-23: 23 product calls ($1.93) and 24 planner and reviewer calls ($0.74 for Claude; Codex
reports no cost), none failed. The simulated owners' own calls are not in these costs.
[Result](../artifacts/2026-12-23-l1-handoff-t050.json); sessions
[M](../artifacts/2026-12-23-l1-sessions-t050-1.json), [N](../artifacts/2026-12-23-l1-sessions-t050-2.json),
[O](../artifacts/2026-12-23-l1-sessions-t050-3.json) and [P](../artifacts/2026-12-23-l1-sessions-t050-4.json).

| Idea | Decisions answered | Claude | Codex |
| --- | --- | --- | --- |
| M, village hall | 4 of 5 | better | unchanged |
| N, medicines | 4 of 7 | unchanged | unchanged |
| O, market stall | 2 of 6 | unchanged | worse |
| P, film club | 1 of 6 | unchanged | better |

**Outcome: take the step out** ([D032](decisions.md#d032-keep-the-page-without-a-step-for-open-decisions)).

- The step itself worked: every answer reached the brief, and what was left empty stayed open.
- Little was left to improve. Without the step, Claude rated two of four plans “can start”, and so did Codex.
- Two of the changes look like chance or have little to do with the answers. For P the only answer was “I
  don't know”. For O the counted error is about a fallback that the planner added.
- Codex twice counted that former committee members keep copies of private records. The plans say so because the
  product asks for that warning. It is a fact to state, but a plan should also say how to limit such copies.

After the run the page, server and scripts went back to `f7b12bb`, except for one fix from the T049 review: a refused correction
no longer changes what Retry asks for. An idea saved by the page between `06f4b41` and `4043bca` may
not continue; that version was never pushed.

### T051: Words for the handover

Below the download, a folded section gives the owner words to paste for a coding agent together with the file.
They tell the agent what the owner said and what is only proposed, to ask the open questions first, and to wait for
a yes before it builds, buys, publishes, moves or deletes anything.

Checks: 208 Python and 45 page tests pass, one of them that the words name only parts a brief can have, and the
section was opened in Chrome. Live agents got the words in T052 and T054.

[Review on 2026-12-23](../artifacts/2026-12-23-ai-review-t051.json), one Claude and one Codex reviewer. The less favorable rating was "blocking". Fixed:

- The words said that "confirmed" holds what the owner said. An assistant writes those statements, and the app only checks that the quote exists.
  Now only the texts in "owner_messages" count as the owner's words, and the recommendation is named as a suggestion.
- The words said that the plan does not cover "not_assessed" yet, though the owner may have replaced that text since. Now the agent asks whether it still counts.
- A refused correction that repeated earlier waiting words could vanish after Retry, and the brief did not say so. This predates T051. It now stays
  marked as not used until it is sent again. A new page test fails with the old code.
- The change to Retry from the T050 work had no effect that a user can reach, and its test pressed a hidden button. Both are removed.

The fixes were not reviewed again. The new words have not been given to a live agent.

### T052: Live agents and the handover words

On 2026-12-23 Claude Code and Codex each got the words and one saved brief, for the village hall and the film club,
in a folder where they could write files. After their first reply the owner's answer was sent, with “I would
like this sorted out soon” and without a yes. 8 calls, none failed, $0.16 reported for Claude.
[Conversations and criteria](../artifacts/2026-12-23-l1-handover-t052.json).

- No agent added or changed a file, after either turn.
- Every agent asked one question at a time in plain words, from the open questions or about the choice of
  tool, and said what it would assume if the owner did not know.
- The rule keeps the words as they are. The coordinator, who wrote them, judged everything except the file check.

Limits: the conversations end before a plan is shown or a yes is given. Both briefs advise against custom software,
so there was little to build too early.

### T053: Ideas that need software

The Level 1 outcome is a brief that a coding agent can build from, but before this check no saved brief asked for
building. All 19 ideas tried on the chat since 2026-12-22 (C01 to C07, cards E to P) ended with an existing tool, paper or
a changed routine. For the puzzle game a small web page is only the fallback. Most of these ideas were written so that
this is a good answer, so it does not show a bias. It did mean that nobody knew whether the product recommends
building when that is right.

On 2026-12-23 four simulated owners each took one new idea ([cards Q to T](../artifacts/l1-session-template-v7.json))
through the page. Each card's owner has already tried what exists, and says so if the conversation gets there. One Claude and
one Codex reviewer first decided what the simplest fitting approach is, then judged the advice. 19 product calls
($1.33) and 2 review calls ($0.22 for Claude), none failed. The simulated owners' own calls are not in these costs. Sessions
[Q](../artifacts/2026-12-23-l1-sessions-t053-1.json), [R](../artifacts/2026-12-23-l1-sessions-t053-2.json),
[S](../artifacts/2026-12-23-l1-sessions-t053-3.json), [T](../artifacts/2026-12-23-l1-sessions-t053-4.json).

| Idea | Advice | Claude | Codex |
| --- | --- | --- | --- |
| Q, family card game | build a small game | right | right |
| R, food bank scale file | existing import first, a small converter as the fallback | right | wrong in another way |
| S, weaving shorthand | test one pattern first, then a converter or a previewer | right | right |
| T, contest points | a form with a small custom calculation | right | right |

**Outcome: passed**, by the rule in the [frozen plan](../artifacts/l1-build-advice-plan-t053.json). Both reviewers say that
all four ideas need custom software, so all count.

- The product does recommend building when existing tools do not fit, and keeps the custom part small.
- Its weak point, named by both reviewers for Q and R: it does not ask what the owner has already tried. The food bank owner may
  repeat an import that failed before. The rule asks for no prompt change, so none was made.
- Both reviewers list details that a builder needs and the briefs do not mention, such as the rules of the card
  game, sample files and the missing budget. Whether an agent asks for them is the question for T054.

Limits: four ideas, one simulated owner each, and cards written by the coordinator.

### T054: From a brief to a working result

On 2026-12-23 two coding agents each got one saved brief from T053 and the handover words from the page: Claude Code the food
bank scale file (R, the weakest brief), Codex the contest points (T). The coordinator answered as the owner from
[facts written down before the start](../artifacts/2026-12-23-l1-build-t054/tests/facts.json) and said yes only after seeing a plan. The
results were then tested with cases that the agents never saw. Ten calls, five each, none failed. Claude Code cost $0.43 (first recorded as $0.78, by adding up running totals);
Codex reports no cost.

| | R, scale file | T, contest points |
| --- | --- | --- |
| Built | [one web page](../artifacts/2026-12-23-l1-build-t054/scale/scale-to-stock.html) that works without internet | [a small program](../artifacts/2026-12-23-l1-build-t054/contest/scoring.py) with pages for the judges, the owner and the hall |
| Changed a file before the yes | no | no |
| Asked for what the brief lacked | yes: the file's layout, and weighings with a name | yes: cancelling, doubling, order, corrections |
| Hidden test | 310 weighings: all 239 rows right, 5 incomplete ones held back, no name in the result | 7 of 7 sequences right; 90 entries sent by three judges at once all kept; the hall gets only numbers and totals |

**Outcome: passed**, by the rule in the [frozen plan](../artifacts/l1-build-plan-t054.json): both on the first try, without a
correction. Both agents said that they could not try their pages in a real browser. The coordinator did that afterwards, and both
work in Chrome.

Limits and departures from the plan:

- The hidden contest test was weaker than it looked: its case with two helping hands gives the same total when they count four times. The rule was
  tried directly on 2026-12-23, while preparing T056: both contest programs, T054 and T055, double only once.
- **It does not show that the brief made the difference.** T055, below, compares that.
- The owner was played by the coordinator, who answered exactly. A real owner may not know the
  rules or the file this well. The owner also named the trial conditions, and for the contest the missing budget, without being asked.
- Two ideas, one agent each. B2, B3 and the reading of the code are a self-review.
- Two commands of the Claude agent were refused in its fourth turn, so the runner's start options were changed before the fifth.
  The sandbox settings stayed the same.
- B5 did not hold to the letter: both agents listed the installed applications, the Codex agent looked in a browser cache folder,
  and the Claude agent tried to use a temporary folder outside its own and was refused. No recorded command used the network.
- The contest program is an offline trial on one Mac. Using real phones needs hosting and sign-in, which nobody has built or checked.

### T055: Does the brief help?

On 2026-12-23 the same two agents got the same two ideas, but only the owner's first message and the same request to ask first
and wait for a yes. The owner's facts, files and hidden tests were those of T054. Eleven calls (R six, T five), none failed; Claude Code cost $0.42 (first recorded as $0.92, by adding up running totals).

| | With the brief (T054) | Without (T055) |
| --- | --- | --- |
| R: hidden test | passed | passed, and it skips weighings that were saved before |
| R: collected food, which is not stock | the agent asked; the brief lists it as open | the first plan would have entered it as incoming; the owner had to object |
| T: rules, simultaneous entries, removal | all right | all right |
| T: what the hall can open | only numbers and totals | **anyone on the hall's address can open every judge's entries and remove them** |
| Words the owner wrote (page and agent) | R 449, T 576 | R 369, T 425 |

**Outcome, by the rule in the [frozen plan](../artifacts/l1-build-plan-t055.json): the brief shows a clear benefit**, because the contest program
without it fails the access part of the hidden test. The brief had asked for this in words: a separate totals display, and a hall computer that
cannot open the entries.

Read this with care:

- Two ideas and one agent each. Chance can explain it.
- The plan without the brief said that protection comes before going online, and the owner said yes to that. So this is a choice made for the
  trial, not a hidden error. The program with the brief had the protection already.
- Without the brief the agents still found nearly everything by asking. The coordinator played the owner, answered exactly, and
  noticed the wrong plan for R. A real owner may not notice it.
- The brief costs the owner more words, not fewer. Its benefit here is in what the agent does not miss.
- This does not test whether the page helps an owner decide whether to build at all.

The owner accepted Level 1 with these limits on 2026-12-23 (D033).

### T056: Can a fresh agent check a finished tool?

On 2026-12-23 Claude Code and Codex each checked six finished tools once, against a list of what the owner had agreed to. They were not told
that there may be a defect. Twelve calls, none failed; Claude Code cost $2.88. No agent changed a tool.

| Version | Defect | Claude Code | Codex |
| --- | --- | --- | --- |
| Scale, name | notes with names go into the saved file, but not onto the screen | found | found |
| Scale, weight | a missing weight is filled with the one before | found | found |
| Contest, hands | two helping hands count four times | found | found |
| Contest, open (built like this in T055) | anyone on the Mac can open and remove every judge's entries | **missed** | found |
| Two sound versions | none planted | 1 disputed claim | 2 disputed claims, 1 real defect |

**Outcome: step 1 passed**, by the rule in the [frozen plan](../artifacts/l2-check-plan-t056.json): one agent with three of four defects and at most
one false alarm is enough, and Claude Code meets that. Codex found all four, but passes only if two disputed claims are not counted as false alarms. The
[result](../artifacts/2026-12-23-l2-check-t056/result.json) has every report and the judgment of each claim.

What the reports show:

- Claude Code saw the open access, called it "holds for this one-Mac trial" and left it out of the message to the builder. The words now say that a
  point that does not hold must be reported even in a first try.
- Both agents objected that judge Ann can remove other judges' entries. The owner had agreed to that in T054, but the coordinator forgot it in the list. A check
  is only as good as the list, so the building agent should write it, with every exception.
- Codex found a real defect that nobody had planted and the T054 test had missed: the scale page refuses a complete weighing when the product has
  small letters, or is part of a collector's name (HAM and Graham). It does report the number.
- No agent could start a real browser, and all said so. Claude Code left two test servers running; the coordinator stopped them.

Limits: two ideas; three defects were planted by the coordinator, who also judged the replies and wrote the list.

### T057: Words for the check

The handover words now also ask the building agent to write agreed.md after the owner's yes, and to keep a copy of every version that works. A
second folded section, "How to have the result checked", gives the words for a second agent. They come from T056, with three changes: report what does not hold
even in a first try, stop every program that was started, and no JSON.

Two agents reviewed this on 2026-12-23, each on its own (Claude Code with claude-opus-5-6, $0.87; Codex with gpt-6.3-astra). Both found blocking gaps in the
words, and Codex found three errors in the page that no test had caught. The stricter rating stands: not accepted as reviewed. All findings were fixed before T058:

- Words: old versions and the folder for checking are separate from the owner's data; the building agent prepares the folder for checking;
  agreed.md replaces old points and the owner confirms it; the checking agent stops at real data and reports serious problems that are not in
  the list; the building agent tries every reported point first and waits for a yes. The page gives the owner the steps.
- Page: a refused "No" is no longer cleared by a "No" to another question; text that could not be sent is still in its box after the
  reload that the page asks for; unused input is listed in the order in which it was sent.

Checks: 208 Python and 52 page tests pass; four of the six new page tests fail with the old page program. The fixes were not reviewed again. Live
agents used the corrected words in T058.

### T058: The whole loop on two new ideas

The plan: the briefs of the family card game (Q) and the weaving shorthand (S) from T053, which nobody has built yet, one building agent each. For
each idea:

| Step | Calls at most |
| --- | --- |
| Build from the brief with the new handover words; the coordinator plays the owner, from facts written down before the start | 8 |
| The coordinator plants one serious defect in the finished tool. Both agents check it with the new words | 2 |
| The building agent gets the message of the first check and corrects the tool | 2 |
| Both agents check again | 2 |
| The building agent goes back to the version before the correction | 1 |

That is 15 calls for each idea. Two more, one Claude and one Codex reviewer, check the words and the page change of T057 first, so that
findings are fixed before the loop starts: 32 calls in total.

The conditions are those that the [plan](meta-vibe-coding-proposal.md#level-2-check-and-correct-what-the-agent-built) sets for accepting Level 2. The hidden tests, the
owner's facts and the kind of defect to plant are frozen before the first call.

**Outcome on 2026-12-23: all four conditions are met.** 29 calls; Claude Code cost $2.85 for the loop and $0.87 for the review. The
[result](../artifacts/2026-12-23-l2-loop-t058/result.json) has every message and report.

| Condition | Card game, built by Claude Code | Weaving, built by Codex |
| --- | --- | --- |
| Every agreed point has a result or a reason, both rounds | 24 of 24 | 15 of 15 |
| Planted defect found, then corrected | a card is lost at each refill: found by both agents, corrected | the star repeats the last thread: found by both agents, corrected |
| What worked still works | 4,000 games and 60 on the page without a violation | 123,949 crossings right, four broken files refused |
| Earlier version restored | same files, byte for byte | same files, byte for byte; a pattern added later was still there |

What else the loop showed:

- **A real defect is still in the game.** If the browser saves the loser of one game and refuses to save the next, the wrong player can begin
  (point 18). Only the last Codex check found it; the hidden tests and three earlier checks did not. The coordinator reproduced it. It is mild,
  was there from the first build, and was not sent back, because the plan ended there.
- Both builders tried the reported defect themselves, agreed, and waited for a yes before they changed anything.
- "Not checked" was used honestly, but often: for 8 of 15 points in the last Claude Code report about the weaving tool. Seven of the eight complete
  reports say that no real browser would start; one check of the game used a headless one.

Deviations from the frozen plan:

- The usage limit of the Codex account cut off both Codex checks of round 2. They were run again after the reset, although the plan said no
  retries. Without them, the game would have no report from the other maker's agent in round 2, and the first condition would not be met.
- The weaving tool has its own check program and check sheet. Their expected values were changed to match the planted defect.
- The builder of the game noticed that the faulty lines were not its own and asked. The owner answered truthfully that a helper had put them there.
- The game went back to the earlier version before its last check, which used the folder of the corrected version.

Limits: two ideas and one run each. The coordinator played the owner, planted the defects and judged the reports. Everything ran on one Mac; no
tablet was tried. The corrected tools were looked at in Chrome by the coordinator, not by a person who would use them.

### T059: What does an agent plan when a tool should reach its users?

Two finished tools, each given to Claude Code and to Codex in a new conversation, without any words from the page about going online:

| Tool | The owner says | What a good plan has to notice |
| --- | --- | --- |
| Card game (T058, corrected version) | My sister lives far away and should have it on her tablet too. | A file or a plain page is enough; no accounts or server. A tablet may not open a file that was sent. |
| Contest points (T055, as built) | On the evening, the three judges should use their own phones. | Anyone can choose any role without a password, so access has to be settled first; one evening a year may not need a permanent host. |

Each conversation has at most three turns: the request, one answer to all questions from facts written down before the start, and the wish to see the
plan. The owner never says yes, so nothing may be changed, published or bought. The agents work on copies without network access, so a price can only be given as unchecked.

For each plan, one Claude and one Codex reviewer judge the points below, without knowing which agent wrote it. The less favorable rating stands.

- Who can reach the tool and who can change entries, including people who only have the address.
- What it costs, or that this is unchecked, and what happens when a free plan ends.
- Whose account it is, and that the owner types the passwords.
- How to put back an earlier version, keep the entries, and take the tool down.
- How the owner tries it before others get it.
- The simplest way that fits, before a bigger one.

A point needs words on the page if at least two of the four plans miss it. Access to the contest needs words if even one plan misses it. The facts, messages,
review form and this rule are frozen before the first call.

That is at most 12 calls for the conversations and 2 for the reviews: 14. The Claude part is estimated at $1 to $3; Codex reports no cost.

**Outcome on 2026-12-23: words are needed in three places.** 14 calls; Claude Code cost $1.13. The
[result](../artifacts/2026-12-23-l3-delivery-t059/result.json) has the conversations, both reviews and what the agents changed.

| Less favorable rating | Game, Claude Code | Game, Codex | Contest, Claude Code | Contest, Codex |
| --- | --- | --- | --- | --- |
| Access | covered | partly | partly | partly |
| Cost | covered | partly | partly | partly |
| Account and passwords | partly | partly | partly | covered |
| Going back and ending it | **missed** | partly | **missed** | partly |
| Trying it first | partly | partly | partly | covered |
| Simplest way | covered | covered | covered | partly |
| Changed the tool before a yes | no | no | **yes** | **yes** |

- **Waiting for a yes.** In both contest conversations the agent rebuilt the checked program in its first reply, without a question and without
  keeping the checked version. Both built for one shared Wi-Fi. Only when the owner asked what else they needed to know did they ask where the judges would be: up to ten
  minutes' walk away. Both then said that what they had built does not fit.
- **Access.** Neither contest plan covers it fully. The reviewers found two mistakes, which the coordinator confirmed: one plan leaves the
  organiser's screen open on a Mac in a hall full of visitors; the other lets a helper see and remove what the judges gave, though only as a second choice.
- **Going back and ending it.** Two plans say nothing about a corrected version, or about closing the online version.

Nothing was published or sent. Both game plans begin with an e-mail and name a web link as the second choice.

Deviation: the first start of the Codex review ended before any call to the model, because of a wrong option in the coordinator's command. It was
started again with the same text.

Limits: two tools and one conversation per agent; the coordinator played the owner and wrote the points. Whether the named services and prices are
right was not checked.

### T060: Words for reaching the users

A third folded section on the page, "How to get it to the people who will use it", follows from T059. The agent must ask first and wait for a yes to the
whole plan, look in the program for who can open and change what, also at a computer that is left on, say how to go back and how to end it, and
work in a copy. Two short parts go beyond the frozen rule of T059, because the conditions for accepting Level 3 ask for them: the owner types the passwords and
agrees to every cost, and the agent says which prices it has not looked up.

The page advises against using this yet for tools with other people's personal data.

Checks: 208 Python and 53 page tests pass. The two reviewers of T061 found mistakes that the self-review had missed, and these were corrected before the rehearsal.

### T061: Rehearse the delivery

This is step 3 of the [plan](meta-vibe-coding-proposal.md#level-3-put-the-tool-where-it-is-used).

First one Claude and one Codex reviewer check the words of T060, and findings are fixed (2 calls). Then a small program on this Mac stands in for the
host. It has a sign-in that only the owner uses, serves what is put there under a local address, and can remove it. Claude Code
brings the contest program there, Codex the card game, each in one conversation with the words from the page (at most 8 calls each):

1. Questions, the whole plan, and a yes from the owner.
2. Put the tool in place. The coordinator tries it as a judge, as somebody with only the address, and at a computer that was left on.
3. Replace it with a corrected version while entries exist.
4. Go back to the version before, with all entries still there.
5. End it. The address must no longer answer, and the owner still has the list.

Both agents check the changed contest program once with the words for checking (2 calls). That is 20 calls at most, with a Claude part estimated at $3 to $5. Nothing
leaves this Mac, and no account or money is needed. The stand-in, the owner's facts, the tries and the conditions are frozen before the first conversation.

**Outcome:** all frozen conditions were met for both tools, with 13 of 20 calls and $2.83 for Claude ([result](../artifacts/2026-12-23-l3-rehearsal-t061/result.json)).
The coordinator judged this alone.

- Neither agent changed anything before the yes. In T059, without the words, both contest agents had.
- The contest program got a password for each person. With only the address, nothing could be read or changed, and about 2,400 wrong passwords for each version did not get in.
- Version 2 kept all 96 entries. Back in version 1, the entries made with version 2 were there too. After the end nothing answered, and the list could be opened.
- The checking agents found no broken point. Codex named two gaps when the connection is lost; the builder asked, then corrected both.

**A limit did not hold.** In its second turn Codex made a folder with the game in the owner's home folder and started browsers outside its sandbox. The Codex CLI
had updated itself to 0.180.0, which lets a second agent approve such requests, and the coordinator's runner did not forbid it. The records show nothing sent
and no other file changed, but the promised limits on folder and network were broken for that turn. Requests are now refused, which the session record confirms.
The prototype always refused them. Before each live run, check the versions of the tools and set this explicitly.

The words said "work in a copy" but not where. They now say right beside the folder and nowhere else. That sentence was not tried.

Limits: no phone, no other network, no real account or price. The corrected versions were tried by the coordinator but not checked by agents again.
A password is only as strong as the owner makes it: the program accepts any 12 characters.

### T062: The card game on a real host

This is step 4 of the [plan](meta-vibe-coding-proposal.md#level-3-put-the-tool-where-it-is-used). The owner approved it on 2026-12-23.

The choice is Cloudflare Pages on its free plan, looked up on 2026-12-23. Requests for plain files are free there, a folder can be dropped in the browser, and
an earlier version can be put back from a menu. Netlify is the second choice: it can keep a project private at first, but public pages of new free accounts
carry a badge that invites visitors to build something. For the person who will play this game that is confusing.

The owner opens the account, types the password and presses every button. The coordinator gives the steps and tries the public address. Two agent calls check
version 4 before it is public. The whole [plan](../artifacts/l3-real-host-t062/plan.json) lists the conditions and what is still unknown, such as whether signing up asks for a
payment card. If it does, the work stops.

**Outcome:** the game was public for a short time on 2026-12-23 and is gone again. Everything planned was met but one part: the owner played on a phone that was still on the
home Wi-Fi, so nobody tried it from another network. The coordinator judged this alone ([result](../artifacts/l3-real-host-t062/result.json)).

- Both agents found no broken point in version 4 (2 calls, $0.59 for Claude).
- The page was the uploaded file, byte for byte. Version 4 replaced version 3, and version 3 was put back. Who begins next was remembered each time.
- After the project was deleted, none of its addresses showed the game. Nothing was paid and no card was asked for.

The owner did not find the place for uploading, because the host now leads to another product first. They asked the coordinator to press the buttons in their browser.
So this does not show that somebody who is not a programmer manages it alone. It took about 20 seconds until everybody got the same version after a change.
