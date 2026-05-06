const jsonHeaders = { "Content-Type": "application/json" };
let sampleImages = [];

function showJson(elementId, value) {
  document.getElementById(elementId).textContent = JSON.stringify(value, null, 2);
}

async function requestJson(url, options = {}) {
  const response = await fetch(url, options);
  const data = await response.json();

  if (!response.ok) {
    throw data;
  }

  return data;
}

async function loadTodos() {
  const list = document.getElementById("todoList");
  list.textContent = "Завантаження...";

  try {
    const todos = await requestJson("/todos/");
    list.innerHTML = "";

    if (todos.length === 0) {
      list.textContent = "Список завдань поки порожній.";
      return;
    }

    for (const todo of todos) {
      const item = document.createElement("div");
      item.className = "todo";
      item.innerHTML = `
        <strong>${todo.title}</strong>
        <span>${todo.description || "Опис відсутній"}</span>
        <span>${todo.is_completed ? "Виконано" : "Відкрите"} | ${todo.id}</span>
      `;
      list.appendChild(item);
    }
  } catch (error) {
    list.textContent = JSON.stringify(error, null, 2);
  }
}

function selectedSample() {
  const select = document.getElementById("sampleImageSelect");
  return sampleImages.find((sample) => sample.image_path === select.value);
}

function setImagePreview(imageId, url) {
  const image = document.getElementById(imageId);
  if (!url) {
    image.removeAttribute("src");
    return;
  }

  image.src = `${url}?t=${Date.now()}`;
}

function useSample(pathId, sizeId, forceLarge = false) {
  const sample = selectedSample();
  if (!sample) {
    return;
  }

  document.getElementById(pathId).value = sample.image_path;
  document.getElementById(sizeId).value = forceLarge ? Math.max(sample.size_kb, 2048) : sample.size_kb;
  setImagePreview("selectedImagePreview", sample.preview_url);
}

async function loadSampleImages() {
  const select = document.getElementById("sampleImageSelect");
  select.textContent = "";

  try {
    sampleImages = await requestJson("/images/samples/");

    for (const sample of sampleImages) {
      const option = document.createElement("option");
      option.value = sample.image_path;
      option.textContent = `${sample.name} (${sample.size_kb} KB)`;
      select.appendChild(option);
    }

    if (sampleImages.length > 0) {
      const largeSample = sampleImages.find((sample) => sample.name.includes("large"));
      select.value = largeSample ? largeSample.image_path : sampleImages[0].image_path;
      useSample("largeImagePath", "largeImageSize", true);
    }
  } catch (error) {
    showJson("imageResult", error);
  }
}

document.getElementById("todoForm").addEventListener("submit", async (event) => {
  event.preventDefault();

  const payload = {
    title: document.getElementById("todoTitle").value,
    description: document.getElementById("todoDescription").value || null,
    is_completed: document.getElementById("todoCompleted").checked,
  };

  try {
    await requestJson("/todos/", {
      method: "POST",
      headers: jsonHeaders,
      body: JSON.stringify(payload),
    });
    event.target.reset();
    await loadTodos();
  } catch (error) {
    alert(JSON.stringify(error, null, 2));
  }
});

document.getElementById("refreshTodos").addEventListener("click", loadTodos);

document.getElementById("rabbitForm").addEventListener("submit", async (event) => {
  event.preventDefault();

  try {
    const data = await requestJson("/rabbitmq/send-task/", {
      method: "POST",
      headers: jsonHeaders,
      body: JSON.stringify({ task: document.getElementById("rabbitTask").value }),
    });
    showJson("rabbitResult", data);
  } catch (error) {
    showJson("rabbitResult", error);
  }
});

async function sendImageTask(pathId, sizeId) {
  const payload = {
    image_path: document.getElementById(pathId).value,
    image_size_kb: Number(document.getElementById(sizeId).value),
  };

  if (pathId === "largeImagePath") {
    payload.watermark_text = document.getElementById("largeWatermarkText").value || null;
  }

  const data = await requestJson("/images/process/", {
    method: "POST",
    headers: jsonHeaders,
    body: JSON.stringify(payload),
  });

  document.getElementById("imageTaskId").value = data.task_id;
  setImagePreview("processedImagePreview", null);
  showJson("imageResult", data);
}

document.getElementById("sampleImageSelect").addEventListener("change", () => {
  const sample = selectedSample();
  setImagePreview("selectedImagePreview", sample?.preview_url);
});

document.getElementById("useSampleForSmall").addEventListener("click", () => {
  useSample("smallImagePath", "smallImageSize");
});

document.getElementById("useSampleForLarge").addEventListener("click", () => {
  useSample("largeImagePath", "largeImageSize", true);
});

document.getElementById("smallImageForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  try {
    await sendImageTask("smallImagePath", "smallImageSize");
  } catch (error) {
    showJson("imageResult", error);
  }
});

document.getElementById("largeImageForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  try {
    await sendImageTask("largeImagePath", "largeImageSize");
  } catch (error) {
    showJson("imageResult", error);
  }
});

document.getElementById("checkImageTask").addEventListener("click", async () => {
  const taskId = document.getElementById("imageTaskId").value.trim();

  if (!taskId) {
    showJson("imageResult", { detail: "Поле ID завдання порожнє." });
    return;
  }

  try {
    const data = await requestJson(`/images/tasks/${taskId}`);
    setImagePreview("processedImagePreview", data.result?.output_url);
    showJson("imageResult", data);
  } catch (error) {
    showJson("imageResult", error);
  }
});

loadTodos();
loadSampleImages();
