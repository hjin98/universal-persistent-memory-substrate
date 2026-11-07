# UPMS Owner Decision D-145: Host-Check Warnings for Crash Dumps and Hibernation, 6 November 2026

6 November 2026 · decided by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · owner decision record

**This is the product owner's decision.** After the fresh review of the ratified host check by Gemini 3.8 Flash (`UPMS_Host_Check_Fresh_Review_Gemini_3_8_Flash.md`, `41fea05543e140d010d09acffaafe41c78c8cf65ee0edd11c3ba6a7a8ca54682`), the author asked "Warn on stored user crash dumps and on hibernation with unencrypted swap, then repair?" and recommended warning in both cases, following D-144's words. The owner answered **"Yes, warn and repair"** (6 November 2026).

| ID | Decision |
| --- | --- |
| **D-145** | **Warnings for crash dumps and hibernation.** The host check reports a **warning**, not information, (a) when the crash dumps of user processes are stored (a dump handler or a core-file pattern that keeps them), since other processes, the agent runtime among them, hold memory UPMS released; and (b) when the kernel offers hibernation with no destination of its own and an unencrypted swap area is active, since user-space tools such as systemd can write the whole of memory to it. A handler or tool configured not to keep dumps is reported as information. The author repairs the other findings of that review (F-01 to F-05) in the same revision, for independent review. |

**What this does not decide.** SC-01 of that review (whether Appendix B's `covered` asserts execution) is not decided here; the author reads `covered` as a test-design classification whose cases run at Gate 1a-core (evidence §7) and clarifies that in the revision for review. D4 0.22 and evidence 1.24 stay accepted until a successor is ratified. Owner decisions D-1 to D-144 stand.
