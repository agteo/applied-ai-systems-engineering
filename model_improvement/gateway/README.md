# Expense gateway runbook

Use the [operations lab](../../levels/05-post-training/labs/lab-08-gateway-operations.md)
to decide whether to continue a rollout. This local exercise serves two
copies of the scripted expense planner through a loopback HTTP gateway.
Both workers run in the same Python process. They share no conversation
state. The agent retains the message history and executes tools locally.

## Start and verify

From the repository root with Python 3.10 or later, start the service.

```bash
python3 -m model_improvement.gateway --serve 8790
```

In another terminal, run the synthetic benchmark and inspect the counters.

```bash
curl -fsS http://127.0.0.1:8790/health
curl -fsS http://127.0.0.1:8790/ready
python3 -m model_improvement.gateway --benchmark 8790
curl -fsS http://127.0.0.1:8790/metrics
```

Use the same free port for both commands. Stop the foreground server with
Ctrl+C. Restarting clears counters and the rolling latency window. The
gateway accepts the agent alias in the [gateway plan](../strongbench/gateway-plan.json)
at `POST /agent`. The [client](__init__.py) sends the employee ID and
conversation each turn. The primary and fallback roles use ephemeral
local ports. The hosted alias in the plan is simulated locally.

## Rehearse an incident

Run the following independently of the foreground service. The drill starts
its own temporary servers and uses an exclusive output file. Choose a fresh
path for each run.

```bash
python3 -m model_improvement.gateway --check --out /tmp/expense-drill-01.json
```

The [reference](reference.json) records the first trace per scenario,
aggregate metrics and a digest over all ordered task IDs, checks and routing
events. Replay compares those results while allowing timing to vary.
The full local export contains one record per task. It omits prompts,
employee IDs, tool arguments and model answers.

| Incident | Passed | Fallback turns | Unserved turns | Response |
| --- | ---: | ---: | ---: | --- |
| Normal | 89/100 | 0/310 | 0 | Keep as baseline |
| Primary unavailable | 89/100 | 310/310 | 0 | Hold rollout and restore primary |
| Primary interrupted | 89/100 | 309/310 | 0 | Inspect the first task's second turn |
| Both offline | 0/100 | 0/100 | 100 | Stop new traffic and recover a worker |
| Faulty canary | 0/10 | 0/20 | 0 | Restore the previous planner |
| After rollback | 89/100 | 0/310 | 0 | Review remaining baseline failures |

1. **Check availability.** Liveness reports that the gateway responds.
   Readiness checks both workers and returns HTTP 503 if neither responds.
   A single ready worker can serve traffic. If both fail, the agent stops
   on a model error. Check the last tool event before resuming a real task.
2. **Check routing.** One failed primary request sends that turn to fallback
   and bypasses primary for the next four turns. The next turn probes
   primary through normal traffic. A failed fallback clears the bypass.
   The gateway retries only inference. In the interrupted scenario the
   first policy lookup stays in message history when the worker changes.
3. **Check quality.** The canary deliberately corrupts reimbursement totals
   on the first ten benchmark tasks. Both workers report ready and all
   turns return successfully. Compare each graded check with the same
   task on the baseline. A newly failed check blocks release even if a
   different task improves.
4. **Restore and verify.** A hold during the isolated canary switches the
   primary back to its stable configuration. The drill reruns all 100
   tasks. Confirm no new failures, normal routing and healthy latency.
   Review is a human decision point. The exercise grants no deployment
   approval.

## Interpret the measurements

The exercise holds a trial for any unserved turn, any new failed check,
fallback over 10% or gateway p95 above 250 ms. These illustrative thresholds
apply to each scenario separately. Metrics use model turns as the rate
denominator. P95 covers worker routing time inside the gateway, including
fallback, over up to 10,000 recent turns. Counters cover service lifetime.
Throughput includes serial agent execution, tools and grading.

The same deterministic planner in both roles explains the zero quality
difference during failover. The 11 baseline failures remain. Before using
a hosted fallback, repeat on approved data and measure model differences,
provider cost and capacity under concurrent load. This single-client
loopback exercise uses no paid services and supplies no public ingress,
authentication or independent process isolation.
