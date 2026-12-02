# Acceptance criteria

Shared with the stage 1 repo. Copied here because the numbers are what this repo has to hit.

- 10 kS/s aggregate, 6-byte frames, 8N1 => 600 kbit/s, 65.1% of 921600 baud.
- Channel ID travels in bits 13-12 of the measurement field; flags in 15-14; sample in 11-0.
- Resource numbers reported from the Quartus fit report, not targeted.
- Timing must close at 100 MHz with positive slack, or the target clock is lowered and the real figure reported.
