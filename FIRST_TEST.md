# First experiment · Following a papyrus layer

[Shortlist](REPORT.md) · [Practice scans](https://scrollprize.org/get_started) · [Open problem](https://scrollprize.org/open_problems/winding_annotations) · [Progress prize terms](https://scrollprize.org/prizes#progress-prizes)

**Question** — Can a warning when two layers approach each other reduce wrong turns without making tracing much slower?

Spend 20 minutes and $0 on a feasibility check. Keep notes privately. A tutorial exercise alone is unlikely to earn a prize.

1. Find the tracing exercise on the practice page. Follow the same layer across three slices. Record where the choice of layer gets ambiguous. If touch controls are awkward, use the published examples to describe a failure for later testing.
2. Write down what a warning would have to detect. A pause for manual correction counts as work. Record it even if the trace ultimately stays on the right sheet.
3. Check the open problem and existing solutions for overlap. Stop if existing tools already handle the case or there is no way to verify the correct sheet.

## Ask one coding assistant

> Design a CPU-only test of following a curve through nearby layers using small synthetic slices with known paths. Compare following the nearest layer against pausing on ambiguous matches. Record wrong switches per 100 steps, pauses per 100 steps, fraction completed and time. Fix the random seed and include a simple control with separated layers. Provide runnable tests and raw counts. Use no paid APIs and do not publish or submit.

## Ask the other assistant

> Reproduce the counts from scratch. Test an unseen seed and a sharply bending layer. Check whether the warning method merely stops early or counts a missed step as success. Report the strongest counterexample and the minimal change needed to test it.

## Decision

Only continue if the test is reproducible and the proposed improvement holds up at comparable coverage. Before any prize submission, confirm the current cutoff, compare against real methods on multiple permitted real scan regions, document limitations and check license obligations. Synthetic success alone gives no evidence of reading ancient text.
