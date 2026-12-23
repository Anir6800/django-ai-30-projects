const BRAND = "#9d174d";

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

drawChart("line-chart", "line-data", "line", {
  scales: { y: { min: 0, max: 100, title: { display: true, text: "Score %" } }, x: { ticks: { display: false } } },
});
drawChart("bar-chart", "bar-data", "bar", {
  indexAxis: "y",
  scales: { x: { beginAtZero: true, ticks: { precision: 0 }, title: { display: true, text: "Times missed or close" } } },
});
