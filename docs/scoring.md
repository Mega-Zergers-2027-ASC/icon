# ASC26 ICON marking scheme

**The group competition is worth 8 points.** The [ASC26 Final Competition Notification, evaluation table on page 8](https://www.asc-events.net/StudentChallenge/ASC26/static/ASC26FinalCompetitionNotification.pdf#page=8) defines the scoring formula. The organizers’ original notification URL returned 404 during setup. The formula below comes from the indexed copy. The [finals page](https://www.asc-events.net/StudentChallenge/ASC26/final-competition.php) and [ICON task description, sections 6–8](https://www.asc-events.net/StudentChallenge/ASC26/static/Task_Description_of_Group_Competition.pdf) cover the platform and task rules.

## Calculating the mark

For each valid result, multiply the workload's points by the ratio of the fastest participating time to the team's time. Sum over workloads for each team, then average the totals across the group.

$$
P_{se}=\frac{1}{M}\sum_{i=1}^{M}\sum_{j=1}^{N}
\begin{cases}
S_j\,T_{j,\min}/T_{ij} & \text{if correct} \\
0 & \text{if incorrect}
\end{cases}
$$

| Symbol | Meaning |
| --- | --- |
| M | Number of competing teams in the group, normally five. Each team can have several contributors. |
| N | Number of competition workloads |
| Sⱼ | Maximum points for workload j, with 8 points in total |
| Tᵢⱼ | Team i's runtime on workload j |
| Tⱼ,min | Minimum runtime on workload j across all participating teams, including other groups |

## Worked example

Suppose a workload is worth 2 points and the fastest time across the competition is 100 seconds.

| Team | Time in seconds | Correct | Points |
| --- | ---: | --- | ---: |
| A | 100 | Yes | 2.0 |
| B | 125 | Yes | 1.6 |
| C | 200 | Yes | 1.0 |
| D | 250 | Yes | 0.8 |
| E | 150 | No | 0.0 |

The workload contributes **(2 + 1.6 + 1 + 0.8 + 0) / 5 = 1.08 points** to the group. Repeat for the other workloads and add their contributions.

These are illustrative weights and times. A local speedup alone cannot establish the official score. The task brief does not supply the final workload weights or a numerical acceptance tolerance.

## Conditions for credit

- Run on CPUs only. GPU use yields zero.
- Stay within the finals power limits of 5 kW for the platform and 2 kW per node, with at least three compute nodes. A power violation can invalidate the task.
- Preserve mathematical equivalence and the scientific parameters. Optimizations must generalize across workloads.
- Validate every workload. For the supplied restart case, simulate at least two months. Preserve the input directory layout.
- Record per-workload timings and validation evidence using the [benchmark template](../benchmarks/README.md).
