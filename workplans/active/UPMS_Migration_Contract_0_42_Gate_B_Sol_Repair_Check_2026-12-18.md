## Verdict

**PASS for proposal 0.42 as the D4 amendment for owner ratification under OD-8 and SSDP 7.2.1.** All five repairs close their findings. The complete 0.41 → 0.42 diff contains the requested repairs and editorial updates to version labels and supersession references. The round 11i binding is unchanged. B-0d remains open.

Reviewed commit `4cd5cbe50e4e1b38ed5fa14aa201056921b9392d`. The [0.42 candidate](workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md) has SHA-256 `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86`.

| Repair | Disposition |
|---|---|
| §B4.4, `restart` | **Closed.** It accounts for an earlier-boot generation or reservation only after a real reboot and verified mapper absence. This agrees with §B4.7 and §B7.4. Presence or ambiguity holds, and explicit copy and key disposition is still required. |
| §B4.7, revision 7 boot close | **Closed.** The text names the revision 7 boot-close path and `test_boot_kill_and_resume_at_every_checkpoint` as legacy and excludes both from revision 8. The source and test confirm the surviving-mapping case being retired. |
| §B3.2 requirement 4, nonce publication | **Closed.** The exception covers the exact `rename_nonce` operation, publishing the synchronized temporary into an absent final name under the current pinned intent. Partial-temporary unlink remains protected and subject to B-0d. The model source has distinct publication and cleanup paths. |
| §B3.2, B-0d entry points | **Closed.** The refusal applies before the first effect of a covered transaction at every enrolled entry point, explicitly including the installed boot entry. |
| Change map and bindings | **Closed.** The map adds the 0.41 review and updates the 0.40 SC-1 row to cite §B4.4. Both new SHA-256 bindings match the checkout: 0.41 `26d2ee8dfce17a7a3ecce23fbe4f3d63904dc157d0882da1586c7c2d46e7f0cc` and its review `6d69bcf98d83bec8be756dceed8368c5c374883e2fca171458ba846d6bc16c52`. |

## Scope and disclosures

- **Material findings.** The repair dispositions above include all material tool findings. No new finding. I examined the two contract texts, the 0.41 review, the relevant revision 7 source and host test, the round 11i nonce branch, and the cited bindings. No agents ran and no files changed.
- **Realized results and gate evidence.** None produced, run, or reviewed. No gate evidence was prepared. The check did not revisit published model results, deployed behavior, host qualification, or the broader contract.
- **Variants.** Two D4 contract text variants, 0.41 and 0.42. Zero model variants evaluated.
- **Accepted D1/D2 tensions.** No judgment relied on accepted D1 formulation or D2 retrieval authority, so I did not search for recorded tensions in either.