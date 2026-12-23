const BRAND = "#7e22ce";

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

drawChart("change-chart", "change-data", "line", {
  scales: { y: { min: 0, ticks: { precision: 0 }, title: { display: true, text: "Changes" } }, x: { ticks: { display: false } } },
});
drawChart("rule-chart", "rule-data", "bar", {
  indexAxis: "y",
  scales: { x: { ticks: { precision: 0 }, title: { display: true, text: "Times used" } } },
});
