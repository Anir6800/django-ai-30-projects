const BRAND = "#c2410c";

function drawChart(canvasId, dataId, type, options) {
  const element = document.getElementById(dataId);
  if (!element) return;
  const data = JSON.parse(element.textContent);
  new Chart(document.getElementById(canvasId), {
    type: type,
    data: {
      labels: data.labels,
      datasets: [{ data: data.values, borderColor: BRAND, backgroundColor: BRAND }],
    },
    options: {
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      ...options,
    },
  });
}

drawChart("score-chart", "score-data", "line", {
  scales: { y: { min: 0, max: 100, title: { display: true, text: "Match %" } }, x: { ticks: { display: false } } },
});
drawChart("missing-chart", "missing-data", "bar", {
  indexAxis: "y",
  scales: { x: { ticks: { precision: 0 }, title: { display: true, text: "Times missing" } } },
});
