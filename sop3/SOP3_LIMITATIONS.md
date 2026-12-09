# SOP-3 limitations

- **The fix is human-designed.** SOP-2 failed under drift; I (the experimenter) diagnosed why and wrote the long-run evidence memory rule tested here. The system did not find this fix. SOP-4 tests whether the system can rewrite the rule itself.
- **H11 is a thin pass.** The new memory beat the SOP-2 learner under drift by +0.052 against a 0.05 bar; the 95% CI lower bound (0.048) is below the bar. The preregistered rule (mean >= SESOI, Holm p < 0.05) is met, but the margin is small.
- **Constructed domain.** Deceptive two-bit trap blocks with a hidden pairing; the shared structure is built in, and the NULL family shows no gain without it. Close to known linkage-learning methods in evolutionary computation.
- **Drift improvement is modest.** Under 25% drift the learner reaches 0.84 vs 0.76 for the best fixed improver; it does not approach the 1.0 it reaches with fixed structure.
- One host, two committed salts, 0 model calls, $0. No external reviewer. Not sealed or published.

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
