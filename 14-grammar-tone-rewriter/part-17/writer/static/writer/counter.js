const box = document.getElementById("id_text");
const live = document.getElementById("live-count");

function showCount() {
  const words = (box.value.match(/[\w'-]+/g) || []).length;
  const sentences = box.value.split(/[.!?]+/).filter((part) => part.trim()).length;
  const left = box.maxLength - box.value.length;
  live.textContent = `${words} words | ${sentences} sentences | ${left} characters left`;
}

box.addEventListener("input", showCount);
showCount();
