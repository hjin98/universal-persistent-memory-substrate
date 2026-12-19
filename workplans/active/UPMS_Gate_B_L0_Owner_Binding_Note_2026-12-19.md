# UPMS Gate B: owner binding note for L0

**Date** 19 December 2026 · **Protocol** SSDP 7.2.1 · **Written by** Claude (Anthropic, Opus 5.5, the integrating session) · **For** the product owner

Use this note with the [L0 run sheet r2](UPMS_Gate_B_L0_Owner_Run_Sheet_r2_2026-12-19.md). It supplies the two inputs the run sheet asks for: the exact commit and the expected hash manifest. It also adds the guidance from the [delta check](UPMS_Gate_B_L0_Kit_R2_Claude_Delta_Check_2026-12-19.md), N1 and N2.

## The commit

`L0_COMMIT` is `5a8bccb8965aab4142ad8d8495f445e69ec48d44`.

Use the full ID. A short ID fails without a message.

## The expected manifest

The SHA-256 of each file at that commit:

```text
61b89c3dc649a60d62832463f2975185ad888607ec8b8d41608e46f4d0dada0b  ops-draft/upms-l0-qualify.py
da536d4847ebd4e2113edc15067e0d3a5de107c60fda1f140d8fefa045b1f0b5  tests/test_gateb_l0_kit.py
b1f87d5328fe289f9fe7d1af1972c36685ab477118074c2f091685d1cfecdbfe  workplans/active/UPMS_Gate_B_L0_Owner_Run_Sheet_r2_2026-12-19.md
9da023917a0c6ff3238d9e01a1eab1323ede2c6fec404532587beb256f32c357  workplans/active/UPMS_Gate_B_L0_Policy_Qualification_Record_Template_r2_2026-12-19.md
13891a3eba47a681c5b0dec5a8978e1f160a86d64142b78029e3ffb63361a071  workplans/active/UPMS_Gate_B_W25_Continuity_Log_Template_2026-12-19.md
d16b221c3873f06f579f9f32cee4f90eae3b906d933dd9af60b11929d64c015f  src/upms/gateb_host.py
f49ebcd58172f3e7f2ee8ecf084251228cdcd6ae3c50659f8d541b836df38515  src/upms/gateb_entry.py
6b5ae2464ed1efe44fd1b66172495f0a7010bf6c914e89035a42e23a705a4c1b  workplans/active/UPMS_Owner_Decision_Gate_B_L0_SC1_Live_Refusals_2026-12-19.md
6e6a8d260061dde50eef3c5e119a5302de5fccd29f818353c63f37105e72744a  ops-draft/upms-luks.sh
```

The run sheet's manifest check must print `OK` for every line. If any line fails, stop before sampling.

## Guidance for the run (N2)

- **Run the blocks in a subshell or a script, not pasted into your login shell.** The blocks use `set -e`, which closes a login shell on the first failure.
- **The shell variables are lost when you reboot.** After the reboot, set `L0_COMMIT` and the other variables again. Then re-run the export and manifest check before you sample.
- **The optional sample before the reboot is expected to fail.** It should exit 1 with HOLD, and only hibernation should show VIOLATION. That reading is the real-world example of a failed check. Keep it as evidence; it is not the qualifying sample.
- **After the reboot, record `/proc/cmdline`** in the L0 record. It should contain `nohibernate`. `/sys/power/state` should no longer list `disk`.
- **The qualifying sample is the one taken after the reboot.** It should exit 0 with every item OK. Under the owner's SC-1 decision, that sample, your qualification record and the start of the W25 log close L0. The refusal checks earn credit from the test setups.

## Before the sample: the boot option

These are the owner's own steps. Agents do not run them.

```bash
echo 'GRUB_CMDLINE_LINUX_DEFAULT="$GRUB_CMDLINE_LINUX_DEFAULT nohibernate"' | sudo tee /etc/default/grub.d/60-upms-gate-b.cfg
sudo update-grub
```

Then reboot when the integrator says no agent run is in progress. The standing OD-2 policy period starts after that reboot.
