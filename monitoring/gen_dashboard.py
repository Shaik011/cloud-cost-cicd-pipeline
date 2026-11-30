import json


def panel(pid, kind, title, x, y, w, h, targets, unit=None, extra=None, thresholds=None):
    p = {"id": pid, "type": kind, "title": title, "gridPos": {"x": x, "y": y, "w": w, "h": h},
         "targets": [dict(t, refId=chr(65 + i)) for i, t in enumerate(targets)],
         "fieldConfig": {"defaults": {}, "overrides": []},
         "options": {"reduceOptions": {"calcs": ["lastNotNull"], "fields": "", "values": False}}}
    if unit:
        p["fieldConfig"]["defaults"]["unit"] = unit
    if thresholds:
        p["fieldConfig"]["defaults"]["thresholds"] = {"mode": "absolute", "steps": thresholds}
    if extra:
        p["options"].update(extra)
    return p


green_red = [{"color": "green", "value": None}, {"color": "orange", "value": 0.8}, {"color": "red", "value": 1}]
panels = [
    panel(1, "stat", "Estimated monthly total", 0, 0, 6, 5, [{"expr": "cloud_cost_monthly_total_usd"}], "currencyUSD"),
    panel(2, "stat", "Budget", 6, 0, 6, 5, [{"expr": "cloud_cost_budget_usd"}], "currencyUSD"),
    panel(3, "stat", "Estimated spend so far", 12, 0, 6, 5, [{"expr": "cloud_cost_accrued_usd"}], "currencyUSD"),
    panel(4, "gauge", "Budget used (alerts at 80% and 100%)", 18, 0, 6, 5,
          [{"expr": "cloud_cost_budget_used_ratio"}], "percentunit",
          {"showThresholdMarkers": True}, green_red),
    panel(5, "bargauge", "Monthly cost per resource", 0, 5, 12, 8,
          [{"expr": "cloud_cost_monthly_estimate_usd", "legendFormat": "{{resource}}"}], "currencyUSD",
          {"orientation": "horizontal", "displayMode": "gradient"}),
    panel(6, "timeseries", "Spend so far vs budget", 12, 5, 12, 8,
          [{"expr": "cloud_cost_accrued_usd", "legendFormat": "spend so far"},
           {"expr": "cloud_cost_budget_usd", "legendFormat": "budget"}], "currencyUSD"),
    panel(7, "timeseries", "Node CPU usage %", 0, 13, 12, 8,
          [{"expr": "100 - (avg by (instance) (rate(node_cpu_seconds_total{mode=\"idle\"}[5m])) * 100)",
            "legendFormat": "{{instance}}"}], "percent"),
    panel(8, "timeseries", "Node memory usage %", 12, 13, 12, 8,
          [{"expr": "(1 - node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes) * 100",
            "legendFormat": "{{instance}}"}], "percent"),
    panel(9, "table", "Alerts currently firing", 0, 21, 24, 7,
          [{"expr": "ALERTS{alertstate=\"firing\"}", "instant": True, "format": "table"}]),
]
dash = {"title": "Cloud Cost and Cluster Overview", "uid": "cloud-cost", "schemaVersion": 39, "version": 1,
        "refresh": "30s", "time": {"from": "now-1h", "to": "now"}, "panels": panels}

print("apiVersion: v1")
print("kind: ConfigMap")
print("metadata:")
print("  name: cost-dashboard")
print("  namespace: monitoring")
print("  labels:")
print("    grafana_dashboard: \"1\"")
print("data:")
print("  cost-dashboard.json: " + json.dumps(json.dumps(dash)))