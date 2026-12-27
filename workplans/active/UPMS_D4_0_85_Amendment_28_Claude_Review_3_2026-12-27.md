# Amendment 28, draft 3 · Claude review 3

27 December 2026 · Claude (AI, Opus 5.6). Input SHA-256 `4e7023a086c642b510086c150969b0f0d4039d7cf07b85b4d3daa95a454ba336`. Code: the merged `boost/M`. Reading only.

**Points 1, 2, 4 to 9: PASS. Point 3: NO-PASS,** four short word changes.

F-RA28-01 to -08 are settled. The departures in the change map are right, except the statement on the gate in -05 (F-RA28-11). The two restore replies behind the gate match the code. The encoding-file rule, core §4.3 and W-67 contradict nothing in force.

**F-RA28-11 · must · §18.** “No ordinary reply entry can commit while the gate is closed” is false. With the standby and keys ready and only the log copy missing, agents and captured turns get their reason with an entry (`daemon.py:1541–1554`; `test_restore_assembly.py`, `test_W39_the_agent_and_the_capture_adapter_…`). Replace with: “While the gate is closed, a reply entry can commit only if the standby and the keys are ready.” In **Code**, delete “and enforce the accounting gate even when the standby and keys look ready”.

**F-RA28-12 · must · §13.1.** “After authentication and applicable authorization” leaves a refusal for missing authorization without its exemption. Replace the line with: “These replies need no entry. Each gives only what its caller may know; a refusal for missing authorization names nothing else:”

**F-RA28-13 · must · §13.1.** The rule asks for an entry on every captured-turn refusal; the code list only on “attributable” ones. Replace “refusals before an agent session exists” with: “refusals before an agent session exists or before a captured turn is tied to a session of its owner”.

**F-RA28-14 · must · W-68.** No agent can open a session while the restore is closed, so its path cannot be tested (`daemon.py:839–854`). Replace “and use agent and captured-turn paths to check required accounting” with: “and use a captured turn to check required accounting. Require an agent's `session_open` to give `restore_incomplete` without an entry”.

**F-RA28-15 · limit · code list.** Two gaps. Without the encoding file, `set_session_grant`, `set_permissions`, `set_scope_config` and `add_restriction_tag` still write before they fail (1425–1445). `restore_review` and `backup_config_set` account for every refusal, also those now exempt (710–716). The bypass that the draft wants limited is already limited in M.

**For the owner.** The ten sentences are true and clear enough for a vote. Sentence 9 should add: “A yes also changes the architecture text.”

**Limits.** No tests or measurements. Nested `status` fields and repeats under point 9 are not examined.
