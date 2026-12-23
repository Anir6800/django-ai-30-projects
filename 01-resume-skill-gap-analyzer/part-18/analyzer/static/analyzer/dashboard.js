const BRAND = "#0f766e";

function readData(id) {
  const element = document.getElementById(id);
  return element ? JSON.parse(element.textContent) : null;
}

function drawChart(canvasId, dataId, type, options) {
  const data = readData(dataId);
  if (!data) return;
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
  scales: { y: { min: 0, max: 100, title: { display: true, text: "Score %" } }, x: { ticks: { display: false } } },
});
drawChart("skill-chart", "skill-data", "bar", {
  indexAxis: "y",
  scales: { x: { ticks: { precision: 0 }, title: { display: true, text: "Times missing" } } },
});
