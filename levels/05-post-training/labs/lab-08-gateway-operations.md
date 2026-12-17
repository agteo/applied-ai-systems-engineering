# Lab 8: Operate the expense gateway

## Objective

Decide when to pause a rollout, when to restore a worker and when to roll
back an apparently healthy release. Allow 90 minutes. Use synthetic tasks
and Python 3.10 or later on a machine that permits loopback connections.

## Build

Begin with your [failover plan](lab-05-gateway-failover-drill.md).
Write down a fallback limit, a latency limit and one quality regression
that would stop your rollout. Explain how you will handle a worker failure
after a tool has run.

1. Start the service with `python3 -m model_improvement.gateway --serve 8790`.
   From a second terminal run
   `python3 -m model_improvement.gateway --benchmark 8790`.
   Record the pass count and the number of model turns. Explain the difference.
2. Stop the server with Ctrl+C. Run the isolated drill below. Open the JSON
   and compare the first task under normal and interrupted service. Identify
   the turn on which the route changed. Locate a denied rollout despite
   unchanged task quality.
3. Compare the blackout and canary. Identify a signal that detects each one
   and a signal that misses it. Inspect the canary's failed checks against
   the same ten baseline tasks. Explain why comparing a ten-task score with
   the full benchmark could mislead you.
4. Verify recovery across all 100 tasks. Write an incident note with impact,
   first anomalous event, mitigation, recovery evidence and remaining risks.

```bash
python3 -m model_improvement.gateway --check --out /tmp/expense-lab-01.json
python3 -m studio
```

Use a new filename for a repeat run. Level 5 in the studio shows the
recorded scenarios. Compare its p95 values with your own measurements.

## Checks

A reviewer should be able to reproduce the routing change, distinguish
a failed primary attempt from an unserved turn and identify a grade
regression when both health probes are green. Include one example where
replaying the entire task could repeat a side effect. State whether the
measurements support a hosted fallback decision and what evidence is missing.

## Reference Artifact

Use the [operator runbook](../../../model_improvement/gateway/README.md)
and [recorded evidence](../../../model_improvement/gateway/reference.json)
to check your recommendation. The [drill runner](../../../model_improvement/gateway/__main__.py)
contains the paired release checks.
