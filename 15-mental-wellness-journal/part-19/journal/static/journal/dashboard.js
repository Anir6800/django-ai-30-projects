const BRAND = "#1d6f8a";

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

const mood = { y: { min: 0, max: 5, ticks: { stepSize: 1 }, title: { display: true, text: "Mood" } } };
drawChart("day-chart", "day-data", "line", { scales: mood });
drawChart("weekday-chart", "weekday-data", "bar", { scales: mood });
