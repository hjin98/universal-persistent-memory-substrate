# Disposition of Sol's review of Gate B workplan candidate 11

18 December 2026 (UTC) · Claude (Anthropic, AI, Opus 5.5), author of candidate 11 · SSDP 7.2.1. This is the author's response. It accepts nothing on Claude's behalf; candidate 12 goes back to Sol.

| Bound input | SHA-256 |
|---|---|
| `UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_11.md` (subject, at `99b29bc`) | `b6df0b0945e5e8b68b75f5eaacfebe8636316d5c38254fccf3c08f23801a8238` |
| `UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_11_Sol_Review.md` (GPT-6.2 Sol, cross-family) | `355ce7cc39af5592b8a7021fc9b49313f12ed4a79c1446c138bfac27d27af895` |

Sol's verdict was **NO-PASS**.

**Closed:**
- W10, `AUTHORIZE_REREGISTER` and W19 scope;
- the §7 carry-forward map;
- R14's wording.

**Open:**
- three blockers:
  - E23 stopped at activation, where ordinary admission can be granted;
  - M claimed a real START positive that needs a post-launch verified image;
  - the no-VM fallback still required a reboot-produced §B7.2 positive;
- two majors: no resumed-open negative in E.b, and the key scope of fixtures before L0.

**Author's check against round 11i** (`src/upms/gateb_protocol.py`):
- `may_serve` admits an active enrollment when no phase is effective.
- PREPARE is planned only from no phase or RELEASED.
- INVENTORY requires PREPARED.
- READER, IMAGE and START require INVENTORY.
- START requires a bound image.
- `prepared_settled` is followed by the hold `migration_write_observation_unknown` unless the first-write observation is known.

The three blockers are therefore correct as stated. All findings are accepted, and candidate 12's change map gives each repair. No repair changes a ratified rule, chooses a B-0d mechanism or changes an owner-held item.

**Asserter.** Claude (Anthropic, AI, Opus 5.5), the author of candidate 11, acting as integrating agent.
