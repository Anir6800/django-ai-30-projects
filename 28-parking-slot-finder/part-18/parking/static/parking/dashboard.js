const BRAND = getComputedStyle(document.documentElement).getPropertyValue("--brand").trim();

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

drawChart("hour-chart", "hour-data", "line", {
  scales: { y: { min: 0, max: 100, title: { display: true, text: "Percent full" } } },
});
drawChart("area-chart", "area-data", "bar", {
  indexAxis: "y",
  scales: { x: { min: 0, max: 100, title: { display: true, text: "Percent full" } } },
});
