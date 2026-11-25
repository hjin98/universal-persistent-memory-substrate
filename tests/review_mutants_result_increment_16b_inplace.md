# Mutant run: increment 16b's in-place mutants on tools/egress/guard.c, Unix host

- Runner: `.dev/wip/c16b/inplace.py`, applying each mutant to the repository's `tools/egress/guard.c` (its test compiles that file), running its intended test, then restoring the file

| Mutant | Finding | File | Tests run | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- |
| `c16b_egress_native_does_not_fail_case` | Profile §3.1: denied descendant attempt fails | `../tools/egress/guard.c` | `tests.test_increment16b` | test_profile_egress_kernel_notifier_catches_descendant_and_inherits_telemetry | **killed** |
| `c16b_egress_child_telemetry_enabled` | Profile §3.1: child starts with telemetry disabled | `../tools/egress/guard.c` | `tests.test_increment16b` | test_profile_egress_kernel_notifier_catches_descendant_and_inherits_telemetry | **killed** |
