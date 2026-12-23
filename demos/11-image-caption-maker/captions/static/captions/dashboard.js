const BRAND = "#a21caf";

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

const posts = { ticks: { precision: 0 }, title: { display: true, text: "Posts" } };
drawChart("tag-chart", "tag-data", "bar", { indexAxis: "y", scales: { x: posts } });
drawChart("mood-chart", "mood-data", "bar", { scales: { y: posts } });
