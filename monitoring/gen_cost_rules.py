import json
import sys

cost_file, budget, speedup, cloud = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
with open(cost_file) as f:
    data = json.load(f)

rows = [r for r in data["resources"] if float(r.get("monthly_cost", 0)) > 0]
total = float(data["summary"]["total_monthly_cost"])

q = json.dumps
out = []
out.append("apiVersion: monitoring.coreos.com/v1")
out.append("kind: PrometheusRule")
out.append("metadata:")
out.append("  name: cost-rules")
out.append("  namespace: monitoring")
out.append("  labels:")
out.append("    release: monitoring")
out.append("spec:")
out.append("  groups:")
out.append("  - name: cost.rules")
out.append("    rules:")
for r in rows:
    out.append("    - record: cloud_cost_monthly_estimate_usd")
    out.append("      expr: vector(%s)" % r["monthly_cost"])
    out.append("      labels:")
    out.append("        cloud: %s" % q(cloud))
    out.append("        resource: %s" % q(r["name"]))
out += [
    "    - record: cloud_cost_monthly_total_usd",
    "      expr: vector(%s)" % total,
    "    - record: cloud_cost_budget_usd",
    "      expr: vector(%s)" % budget,
    "    - record: cloud_cost_hours_running",
    "      expr: (time() - sum(kube_namespace_created{namespace=\"monitoring\"})) / 3600 * %s" % speedup,
    "    - record: cloud_cost_accrued_usd",
    "      expr: cloud_cost_monthly_total_usd / 730 * cloud_cost_hours_running",
    "    - record: cloud_cost_budget_used_ratio",
    "      expr: cloud_cost_accrued_usd / cloud_cost_budget_usd",
    "  - name: cost.alerts",
    "    rules:",
    "    - alert: BudgetAt80Percent",
    "      expr: cloud_cost_budget_used_ratio >= 0.8",
    "      for: 1m",
    "      labels:",
    "        severity: warning",
    "      annotations:",
    "        summary: \"Estimated spend has reached 80% of the budget\"",
    "    - alert: BudgetAt100Percent",
    "      expr: cloud_cost_budget_used_ratio >= 1",
    "      for: 1m",
    "      labels:",
    "        severity: critical",
    "      annotations:",
    "        summary: \"Estimated spend has reached 100% of the budget\"",
    "    - alert: PodRestartingOften",
    "      expr: increase(kube_pod_container_status_restarts_total[15m]) > 3",
    "      labels:",
    "        severity: warning",
    "      annotations:",
    "        summary: \"A pod restarted more than 3 times in 15 minutes\"",
    "    - alert: NodeHighCPU",
    "      expr: 100 - (avg by (instance) (rate(node_cpu_seconds_total{mode=\"idle\"}[5m])) * 100) > 85",
    "      for: 5m",
    "      labels:",
    "        severity: warning",
    "      annotations:",
    "        summary: \"Node CPU above 85% for 5 minutes\"",
    "    - alert: NodeHighMemory",
    "      expr: (1 - node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes) * 100 > 85",
    "      for: 5m",
    "      labels:",
    "        severity: warning",
    "      annotations:",
    "        summary: \"Node memory above 85% for 5 minutes\"",
]
print("\n".join(out))