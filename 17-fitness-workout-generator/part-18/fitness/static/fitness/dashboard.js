const BRAND = "#c2410c";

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
      datasets: { bar: { maxBarThickness: 42 } },
      plugins: { legend: { display: false } },
      ...options,
    },
  });
}

const scale = { beginAtZero: true, ticks: { precision: 0 }, title: { display: true, text: "Minutes" } };
drawChart("week-chart", "week-data", "bar", { scales: { y: scale } });
drawChart("area-chart", "area-data", "bar", { indexAxis: "y", scales: { x: scale } });
