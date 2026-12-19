import json
from pathlib import Path

import pandas as pd

from data_validation import ROOT


REPORTS = ROOT / "reports"


def read_csv(name: str) -> pd.DataFrame:
    return pd.read_csv(REPORTS / name)


def build_dashboard_data() -> dict:
    channels = read_csv("channel_summary.csv")
    churn = read_csv("customer_channel_summary.csv")
    cohorts = read_csv("cohort_retention_analysis.csv")
    bootstrap = read_csv("campaign_bootstrap.csv")

    return {
        "channel_summary": channels.to_dict(orient="records"),
        "customer_channels": churn.to_dict(orient="records"),
        "cohorts": cohorts.to_dict(orient="records"),
        "bootstrap": bootstrap.to_dict(orient="records"),
    }


def build_html(data: dict) -> str:
    embedded = json.dumps(data, ensure_ascii=True).replace("</", "<\\/")

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Marketing ROI & Retention Dashboard</title>
  <style>
    :root {{
      --navy:#12233f; --blue:#3b82f6; --green:#16a34a; --red:#dc2626;
      --amber:#d97706; --paper:#f5f7fb; --card:#ffffff; --muted:#64748b;
    }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; font-family:Segoe UI,Arial,sans-serif; background:var(--paper); color:var(--navy); }}
    header {{ background:var(--navy); color:white; padding:24px 32px; }}
    header h1 {{ margin:0; font-size:24px; }}
    header p {{ margin:6px 0 0; color:#cbd5e1; }}
    main {{ max-width:1440px; margin:auto; padding:24px 32px 40px; }}
    .kpis {{ display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:16px; margin-bottom:16px; }}
    .card {{ background:var(--card); border-radius:10px; padding:18px; box-shadow:0 2px 10px rgba(15,23,42,.07); }}
    .kpi label {{ display:block; color:var(--muted); font-size:13px; }}
    .kpi strong {{ display:block; margin-top:8px; font-size:26px; }}
    .grid {{ display:grid; grid-template-columns:1fr 1fr; gap:16px; }}
    .wide {{ grid-column:1/-1; }}
    h2 {{ margin:0 0 14px; font-size:16px; }}
    .chart {{ min-height:300px; }}
    .bar-row {{ display:grid; grid-template-columns:90px 1fr 70px; align-items:center; gap:10px; margin:12px 0; }}
    .track {{ height:22px; background:#e8edf5; border-radius:5px; overflow:hidden; }}
    .bar {{ height:100%; border-radius:5px; }}
    .value {{ text-align:right; font-weight:700; font-size:13px; }}
    .legend {{ display:flex; gap:18px; margin-bottom:8px; color:var(--muted); font-size:12px; }}
    .legend i {{ display:inline-block; width:10px; height:10px; margin-right:5px; border-radius:2px; }}
    table {{ width:100%; border-collapse:collapse; font-size:13px; }}
    th,td {{ padding:8px; border-bottom:1px solid #e2e8f0; text-align:left; }}
    th {{ color:var(--muted); }}
    .heatmap {{ overflow:auto; }}
    .heatmap table {{ min-width:850px; }}
    .heat {{ text-align:center; font-weight:700; color:#fff; }}
    @media (max-width:900px) {{
      .kpis {{ grid-template-columns:1fr 1fr; }}
      .grid {{ grid-template-columns:1fr; }}
      .wide {{ grid-column:auto; }}
    }}
  </style>
</head>
<body>
  <header>
    <h1>Marketing ROI &amp; Customer Retention</h1>
    <p>Campaign effectiveness, channel churn, and cohort retention</p>
  </header>
  <main>
    <section class="kpis">
      <article class="card kpi"><label>Total spend</label><strong id="totalSpend"></strong></article>
      <article class="card kpi"><label>Attributed revenue</label><strong id="totalRevenue"></strong></article>
      <article class="card kpi"><label>Net profit</label><strong id="totalProfit"></strong></article>
      <article class="card kpi"><label>Aggregate ROI</label><strong id="aggregateRoi"></strong></article>
    </section>
    <section class="grid">
      <article class="card">
        <h2>Campaign channel ROI</h2>
        <div id="roiChart" class="chart"></div>
      </article>
      <article class="card">
        <h2>Spend vs revenue by channel</h2>
        <div class="legend">
          <span><i style="background:#3b82f6"></i>Spend</span>
          <span><i style="background:#16a34a"></i>Revenue</span>
        </div>
        <div id="spendRevenueChart" class="chart"></div>
      </article>
      <article class="card">
        <h2>Churn by acquisition channel</h2>
        <div id="churnChart" class="chart"></div>
      </article>
      <article class="card">
        <h2>Category confidence intervals</h2>
        <table>
          <thead><tr><th>Category</th><th>ROI</th><th>5th pct</th><th>95th pct</th></tr></thead>
          <tbody id="confidenceRows"></tbody>
        </table>
      </article>
      <article class="card wide">
        <h2>Monthly cohort retention</h2>
        <div id="cohortHeatmap" class="heatmap"></div>
      </article>
    </section>
  </main>
  <script>
    const data = {embedded};
    const currency = value => new Intl.NumberFormat("en-IN", {{
      style:"currency", currency:"INR", notation:"compact", maximumFractionDigits:1
    }}).format(value);
    const pct = value => `${{(value * 100).toFixed(1)}}%`;

    const spend = data.channel_summary.reduce((sum,row) => sum + Number(row.spend_inr), 0);
    const revenue = data.channel_summary.reduce((sum,row) => sum + Number(row.revenue_inr), 0);
    document.getElementById("totalSpend").textContent = currency(spend);
    document.getElementById("totalRevenue").textContent = currency(revenue);
    document.getElementById("totalProfit").textContent = currency(revenue - spend);
    document.getElementById("aggregateRoi").textContent = pct((revenue - spend) / spend);

    function horizontalBars(containerId, rows, valueKey, maxValue, positiveColor) {{
      const container = document.getElementById(containerId);
      container.innerHTML = "";
      rows.forEach(row => {{
        const value = Number(row[valueKey]);
        const width = Math.abs(value) / maxValue * 100;
        const el = document.createElement("div");
        el.className = "bar-row";
        el.innerHTML = `<span>${{row.category || row.acquisition_channel}}</span>
          <div class="track"><div class="bar" style="width:${{width}}%;background:${{value >= 0 ? positiveColor : "#dc2626"}}"></div></div>
          <span class="value">${{valueKey.includes("roi") ? pct(value) : pct(value)}}</span>`;
        container.appendChild(el);
      }});
    }}

    const roiRows = [...data.channel_summary].sort((a,b) => b.roi-a.roi);
    horizontalBars("roiChart", roiRows, "roi", Math.max(...roiRows.map(r => Math.abs(r.roi))), "#16a34a");

    const spendContainer = document.getElementById("spendRevenueChart");
    spendContainer.innerHTML = "";
    data.channel_summary.forEach(row => {{
      const max = Math.max(...data.channel_summary.flatMap(r => [r.spend_inr,r.revenue_inr]));
      const el = document.createElement("div");
      el.style.margin = "10px 0";
      el.innerHTML = `<strong>${{row.category}}</strong>
        <div class="track" style="margin:5px 0"><div class="bar" style="width:${{row.spend_inr/max*100}}%;background:#3b82f6"></div></div>
        <div class="track"><div class="bar" style="width:${{row.revenue_inr/max*100}}%;background:#16a34a"></div></div>`;
      spendContainer.appendChild(el);
    }});

    const churnRows = [...data.customer_channels].sort((a,b) => b.churn_rate-a.churn_rate);
    horizontalBars("churnChart", churnRows, "churn_rate", Math.max(...churnRows.map(r => r.churn_rate)), "#d97706");

    const confidenceBody = document.getElementById("confidenceRows");
    [...data.bootstrap].sort((a,b) => b.observed_roi-a.observed_roi).forEach(row => {{
      const tr = document.createElement("tr");
      tr.innerHTML = `<td>${{row.category}}</td><td>${{pct(row.observed_roi)}}</td>
        <td>${{pct(row.roi_p05)}}</td><td>${{pct(row.roi_p95)}}</td>`;
      confidenceBody.appendChild(tr);
    }});

    const cohorts = data.cohorts;
    const cohortMonths = [...new Set(cohorts.map(r => r.cohort_month))].sort();
    const indices = [...new Set(cohorts.map(r => r.cohort_index))].sort((a,b) => a-b).slice(0,13);

    const heatStops = [
      [0, [248,250,252]],
      [0.02, [219,234,254]],
      [0.05, [147,197,253]],
      [0.10, [96,165,250]],
      [0.25, [59,130,246]],
      [0.50, [37,99,235]],
      [1, [30,58,138]]
    ];
    function heatColor(rate) {{
      if (!Number.isFinite(rate) || rate <= 0) {{
        return "rgb(248,250,252)";
      }}
      for (let i = 1; i < heatStops.length; i++) {{
        const [previousRate, previousRgb] = heatStops[i - 1];
        const [nextRate, nextRgb] = heatStops[i];
        if (rate <= nextRate) {{
          const position = (rate - previousRate) / (nextRate - previousRate);
          const rgb = previousRgb.map((channel, index) =>
            Math.round(channel + (nextRgb[index] - channel) * position)
          );
          return `rgb(${{rgb[0]}},${{rgb[1]}},${{rgb[2]}})`;
        }}
      }}
      return "rgb(30,58,138)";
    }}

    let html = "<table><thead><tr><th>Cohort</th>";
    indices.forEach(i => html += `<th>M${{i}}</th>`);
    html += "</tr></thead><tbody>";
    cohortMonths.forEach(month => {{
      html += `<tr><td>${{month.substring(0,7)}}</td>`;
      indices.forEach(index => {{
        const row = cohorts.find(r => r.cohort_month === month && r.cohort_index === index);
        if (!row) {{
          html += "<td></td>";
        }} else {{
          const retention = Number(row.retention_rate);
          const textColor = retention >= 0.25 ? "#ffffff" : "#1e293b";
          html += `<td class="heat" style="background:${{heatColor(retention)}};color:${{textColor}}">${{pct(retention)}}</td>`;
        }}
      }});
      html += "</tr>";
    }});
    html += "</tbody></table>";
    document.getElementById("cohortHeatmap").innerHTML = html;
  </script>
</body>
</html>
"""


def run() -> dict:
    data = build_dashboard_data()
    REPORTS.mkdir(parents=True, exist_ok=True)
    (REPORTS / "dashboard_data.json").write_text(
        json.dumps(data, indent=2),
        encoding="utf-8",
    )
    (REPORTS / "dashboard.html").write_text(
        build_html(data),
        encoding="utf-8",
    )
    return {
        "dashboard": str(REPORTS / "dashboard.html"),
        "data": str(REPORTS / "dashboard_data.json"),
        "channels": len(data["channel_summary"]),
        "cohorts": len(data["cohorts"]),
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
