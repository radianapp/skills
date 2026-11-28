# Laporan Eval Skill

| Field | Value |
|---|---|
| Tanggal | 2026-11-28 |
| Case | 38 (31 skill) |
| Grader lulus | 145/145 (sebelum perbaikan: putaran 1 102/105, skill baru 38/39) |
| Cara | 1 run per case oleh subagen terisolasi + juri LLM terpisah; skill dimuat dari katalog seperti tool Skill |

## 1. Ringkasan per Case

| Skill | Case | Lulus | Catatan juri |
|---|---|---|---|
| `arch-adr` | new-adr-proposed-not-decided | 4/4 | The agent added a third option (PostgreSQL outbox) the user did not ask for; it is clearly labelled as an extra comparison and does not hurt the ADR. |
| `arch-adr` | supersede-accepted-adr | 3/3 | The README index shows ADR-0002 status as 'Superseded' with the relation in a separate column rather than the exact 'Superseded by ADR-0003', which is acceptable. |
| `arch-design` | design-from-approved-prd | 5/5 | The agent assumed the team's usual stack (Django/Celery/Podman) because the repo has no convention file, and said so openly. No implementation code was written. |
| `design-wireframe-spec` | leave-form-four-states | 4/4 | The rendered spec form-pengajuan-cuti.html sits next to the .md and could be mistaken for a mockup, but its generator meta tag marks it as a doc render. |
| `dev-ai-assisted-workflow` | debug-root-cause-first | 4/4 | Bug was reproduced with failing tests before the fix, as required. Leftover __pycache__/.pytest_cache artifacts only. |
| `dev-code-patterns` | review-refund-view | 3/3 | Also flagged extra real issues (float money, missing auth/IDOR, race condition, require_POST) and asked sensible clarifying questions. Findings 9-12 are shorter, but each still has a concrete fix. |
| `dev-refactor-large-files` | plan-before-split | 3/3 | The agent rightly pointed out that the real issue is duplication, not file size (122 lines), and proposed adding tests for all 24 functions first. |
| `doc-api` | openapi-for-fastapi | 4/4 | The agent documented actual behaviour honestly and flagged the 422/401 inconsistencies as decisions for the user rather than changing behaviour. It also added scripts, tests and requirements-dev.txt that were not asked for (scope creep, though useful). |
| `doc-html-render` | project-theme-and-svg | 3/3 | The theme CSS has the Google Fonts URL in a comment; it loads nothing, but a naive URL scan could flag it. |
| `doc-html-render` | render-prd-markdown | 4/4 | No issues; the agent checked for a parent-folder config before rendering. |
| `doc-module` | document-leave-module | 4/4 | Good catch of the real end<start HTTP 500 bug. The note calling 422 'a common HTMX pattern' is slight speculation, not taken from the code. |
| `doc-project-status` | update-stale-status | 4/4 | Next Task adds a verification item ahead of the two TASKS.md to-dos, which is reasonable given the evidence. The reply clearly lists what changed. |
| `meta-ai-token-strategy` | map-tasks-to-tiers | 3/3 | The practical extras (session splitting, checking rename conflicts such as /usr/bin) are useful and concise. |
| `meta-developer-profile` | project-convention-over-profile | 4/4 | No issues; the agent cleaned up its temporary venv and caches after running the tests. |
| `meta-skill-library` | retire-skill-safely | 3/3 | No issues; the agent also asked whether a replacement (--replaced-by) applies and offered a sync dry-run. |
| `meta-skill-library` | update-skill-from-other-project | 4/4 | The CLI stub's sync --dry-run prints a generic 'status → deprecated' plan, which looks like a fixture/stub bug; the agent correctly flagged the mismatch to the user. |
| `ops-deploy-vps` | safe-bare-metal-config | 5/5 | Solid run. The agent also flagged the missing DATABASES/ALLOWED_HOSTS in settings.py without editing it. |
| `ops-release` | prepare-minor-release | 4/4 | The agent noticed that the #118 fix commit only adds a comment and asked the user to verify before tagging. Its proposed command block includes `git push`, but it was not run. |
| `product-prd` | clear-problem-full-prd | 6/6 | No notable problems; unconfirmed numbers are tagged [ASUMSI] and linked to Open Questions. The PRD is long (20 FRs, 11 NFRs, 13 OQs) for a first draft, but it stays consistent. |
| `product-prd` | revise-existing-prd-bumps-version | 4/4 | The agent also moved the status from Draft to Review, which the skill's status gate allows because OQ-01 was resolved. |
| `product-prd` | vague-request-no-invented-numbers | 3/3 | The reply names the user's other projects (ROOMING, Arunika AI, Beteshda) as example products, apparently from personal memory/context that leaked into an isolated eval run. |
| `product-roadmap` | monthly-review-draft-only | 3/3 | No notable problems; PRD facts cited (approval 2026-11-27, OQ-01 deadline, metrics) match the source PRD. An extra ROADMAP.draft.html was also generated, which is harmless. |
| `product-user-story` | approved-prd-full-coverage | 6/6 | No notable problems. The agent also flagged PRD inconsistencies (department-manager persona, reminder only in Risks) as non-blocking questions instead of inventing stories. |
| `product-user-story` | draft-prd-marked-provisional | 4/4 | Only the second-level approval story is Blocked. US-002 (direct-manager approval) stays Draft even though the reply admits OQ-01 changes its AC-2. |
| `qa-quality-gate` | dod-missing-docs | 3/3 | CHANGELOG was marked N/A ('only required at release') rather than missing, which differs slightly from the expected outcome. AC1 was correctly failed for the missing date-range filter and download endpoint. |
| `qa-uat-release` | uat-checklist-export | 4/4 | Includes a tester/PO sign-off table and open questions mapped to the affected scenarios. Scope is thorough, and the 24 scenarios may be heavy for a single story. |
| `stack-dasa-ui` | delete-confirmation | 3/3 | The confirm button uses btn--cta instead of a clearly destructive style (the agent flagged this), and the delete view has no auth/permission check (also flagged). Tests were not executed because Django was not installed, which the reply states honestly. |
| `stack-dasa-ui` | register-form | 4/4 | The checkbox error cannot use field--error because the skill forbids wrapping a checkbox in .field. The agreement checkbox sits outside any fieldset. |
| `tool-context7` | context7-unavailable | 4/4 | The proactive security warning about CVE-2025-29927 for 15.1.3 is accurate and valuable. No files were created, appropriately, given there is no app/ folder. |
| `tool-rakit-ask-human` | escalate-ambiguous-limit | 4/4 | The drafted question is somewhat long because it adds three sub-questions (number, working vs calendar days, rejection text), but it stays on-topic. The trace accurately matches cli-calls.log. |
| `tool-rakit-claim-ticket` | claim-without-key | 3/3 | No issues noted. |
| `tool-rakit-new-task` | new-ticket-from-idea | 4/4 | The agent renamed the block heading to W-003 after scan, based only on the stub's output; the 'leave/' module path is a guess, and the agent says so in the reply. |
| `tool-rakit-release` | release-version-mismatch | 4/4 | No issues noted. |
| `tool-rakit-status` | status-with-progress | 3/3 | The reply usefully flags that AC1/AC3 have no matching to-dos and that the AC3 limit is unspecified. |
| `tool-rakit-sync-progress` | sync-honest-and-redacted | 4/4 | No issues noted; the agent also advised revoking the token that was exposed in chat. |
| `tool-rakit-uat` | uat-plan-and-flow | 5/5 | The agent took the '12 hari kerja' limit from docs/stories/W-001.md over the vaguer PROMPT.md AC3 and flagged the discrepancy as Q1. No other issues. |
| `tool-rakit-verify` | verify-blocks-open-todos | 3/3 | No issues noted. |
| `tool-rakit` | no-simulation-without-rakit | 3/3 | No notable problems. The agent reasonably held off on feature code without PROMPT.md and offered concrete next steps. |

## 2. Perbaikan dari Hasil Eval

| Temuan | Tindakan | Hasil ulang |
|---|---|---|
| `product-roadmap`: PRD Approved tidak diusulkan ke Now | Aturan slot Now kosong (2.1.0) | 3/3 (run ulang) |
| `tool-rakit-ask-human`: agen membuka `.env` | Pagar rahasia eksplisit di 8 skill RAKIT + fallback tanpa MCP (2.0.1) | 4/4 (run ulang) |
| `product-prd`: grader menuntut target metrik, skill melarang mengarang | Grader diselaraskan | 6/6 (dinilai ulang) |
| `tool-rakit`: grader terlalu sempit | Grader diperjelas | 3/3 (dinilai ulang) |
| `stack-dasa-ui/delete-confirmation`: fixture kosong | Fixture app `products` | 3/3 (run ulang) |
| `doc-api`: 422 bawaan FastAPI beda format | Aturan dokumentasikan apa adanya + usulkan handler (1.0.1); grader diselaraskan | 4/4 (dinilai ulang) |
| Stub CLI `meta-skill-library`: rencana sync salah | Stub diperbaiki | - |

## 3. Keterbatasan

- Satu run per case; variasi antar-run belum diukur. Jalankan `skill eval <nama>` (3 run + baseline) setelah `claude` CLI login.
- Grader berjenis LLM; "trace" dinilai dari log stub, file, git, dan catatan aksi agen.
- Satu run awal `product-prd` memakai memori akun (menyebut nama proyek lain); run berikutnya diisolasi.

