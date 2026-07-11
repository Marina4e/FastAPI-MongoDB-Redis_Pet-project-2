const jsonHeaders = { "Content-Type": "application/json" };
let galleryImages = [];
let todoSearchTimeout = null;

function showJson(elementId, value) {
  document.getElementById(elementId).textContent = JSON.stringify(value, null, 2);
}

function showToast(message, tone = "success") {
  const stack = document.getElementById("toastStack");
  const toast = document.createElement("div");
  toast.className = `toast toast-${tone}`;
  toast.textContent = message;
  stack.appendChild(toast);

  window.setTimeout(() => {
    toast.classList.add("toast-hide");
    window.setTimeout(() => toast.remove(), 240);
  }, 2800);
}

async function requestJson(url, options = {}) {
  const response = await fetch(url, options);
  let data;

  try {
    data = await response.json();
  } catch {
    data = { detail: "Не вдалося прочитати відповідь сервера." };
  }

  if (!response.ok) {
    throw data;
  }

  return data;
}

function setImagePreview(imageId, url, cacheBust = true) {
  const image = document.getElementById(imageId);
  if (!url) {
    image.removeAttribute("src");
    return;
  }

  const isBlobUrl = url.startsWith("blob:") || url.startsWith("data:");
  image.src = cacheBust && !isBlobUrl ? `${url}?t=${Date.now()}` : url;
}

function currentTodoFilters() {
  const params = new URLSearchParams();
  const search = document.getElementById("todoSearch").value.trim();
  const status = document.getElementById("todoStatusFilter").value;

  if (search) {
    params.set("search", search);
  }
  if (status && status !== "all") {
    params.set("status", status);
  }
  params.set("limit", "100");
  return params;
}

function setTodoFormMode({ mode, todo = null }) {
  const state = document.getElementById("todoFormState");
  const submitButton = document.getElementById("todoSubmitButton");
  const cancelButton = document.getElementById("cancelTodoEdit");

  if (mode === "edit" && todo) {
    document.getElementById("todoEditingId").value = todo.id;
    document.getElementById("todoTitle").value = todo.title;
    document.getElementById("todoDescription").value = todo.description || "";
    document.getElementById("todoCompleted").checked = Boolean(todo.is_completed);
    state.textContent = `Редагування задачі: ${todo.title}`;
    submitButton.textContent = "Оновити завдання";
    cancelButton.classList.remove("hidden");
    document.getElementById("todoTitle").focus();
    document.getElementById("todoForm").scrollIntoView({ behavior: "smooth", block: "start" });
    return;
  }

  document.getElementById("todoEditingId").value = "";
  document.getElementById("todoForm").reset();
  state.textContent = "Створення нового завдання.";
  submitButton.textContent = "Створити завдання";
  cancelButton.classList.add("hidden");
}

function prepareTodoForReturn(todo) {
  setTodoFormMode({
    mode: "edit",
    todo: {
      ...todo,
      is_completed: false,
    },
  });
  showToast("Завдання повернуто у форму для редагування.");
}

function renderTodoItem(todo) {
  const item = document.createElement("div");
  item.className = "todo";

  const title = document.createElement("strong");
  title.textContent = todo.title;

  const description = document.createElement("span");
  description.className = "todo-meta";
  description.textContent = todo.description || "Опис відсутній";

  const status = document.createElement("span");
  status.className = "todo-meta";
  status.textContent = `${todo.is_completed ? "Виконано" : "В роботі"} | ${todo.id}`;

  const dates = document.createElement("span");
  dates.className = "todo-meta";
  dates.textContent = `Оновлено: ${todo.updated_at ? new Date(todo.updated_at).toLocaleString("uk-UA") : "невідомо"}`;

  const actions = document.createElement("div");
  actions.className = "todo-actions";

  if (todo.is_completed) {
    const returnButton = document.createElement("button");
    returnButton.type = "button";
    returnButton.className = "secondary";
    returnButton.textContent = "Повернути в роботу";
    returnButton.addEventListener("click", () => prepareTodoForReturn(todo));
    actions.appendChild(returnButton);
  } else {
    const completeButton = document.createElement("button");
    completeButton.type = "button";
    completeButton.className = "secondary";
    completeButton.textContent = "Позначити виконаним";
    completeButton.addEventListener("click", async () => {
      try {
        await requestJson(`/todos/${todo.id}`, {
          method: "PUT",
          headers: jsonHeaders,
          body: JSON.stringify({
            title: todo.title,
            description: todo.description,
            is_completed: true,
          }),
        });
        showToast("Завдання позначено виконаним.");
        await loadTodos();
      } catch (error) {
        showToast(error.detail || "Не вдалося оновити завдання.", "error");
      }
    });

    const editButton = document.createElement("button");
    editButton.type = "button";
    editButton.className = "secondary";
    editButton.textContent = "Редагувати";
    editButton.addEventListener("click", () => {
      setTodoFormMode({ mode: "edit", todo });
      showToast("Завдання підставлено у форму.");
    });

    actions.appendChild(completeButton);
    actions.appendChild(editButton);
  }

  const deleteButton = document.createElement("button");
  deleteButton.type = "button";
  deleteButton.className = "danger";
  deleteButton.textContent = "Видалити";
  deleteButton.addEventListener("click", async () => {
    if (!window.confirm(`Видалити завдання "${todo.title}"?`)) {
      return;
    }

    try {
      await requestJson(`/todos/${todo.id}`, { method: "DELETE" });
      showToast("Завдання видалено.");
      await loadTodos();
    } catch (error) {
      showToast(error.detail || "Не вдалося видалити завдання.", "error");
    }
  });

  actions.appendChild(deleteButton);
  item.appendChild(title);
  item.appendChild(description);
  item.appendChild(status);
  item.appendChild(dates);
  item.appendChild(actions);

  return item;
}

async function loadTodos() {
  const list = document.getElementById("todoList");
  list.textContent = "Завантаження...";

  try {
    const todos = await requestJson(`/todos/?${currentTodoFilters().toString()}`);
    list.innerHTML = "";

    if (todos.length === 0) {
      list.textContent = "За вибраним фільтром задач не знайдено.";
      return;
    }

    for (const todo of todos) {
      list.appendChild(renderTodoItem(todo));
    }
  } catch (error) {
    list.textContent = JSON.stringify(error, null, 2);
  }
}

function selectedImage() {
  const select = document.getElementById("sampleImageSelect");
  return galleryImages.find((image) => image.image_path === select.value);
}

function useGalleryImage(pathId) {
  const image = selectedImage();
  if (!image) {
    return;
  }

  document.getElementById(pathId).value = image.image_path;
  setImagePreview("selectedImagePreview", image.preview_url);
}

async function loadGalleryImages(selectedPath = "") {
  const select = document.getElementById("sampleImageSelect");
  select.textContent = "";

  try {
    galleryImages = await requestJson("/images/library/");

    for (const image of galleryImages) {
      const option = document.createElement("option");
      option.value = image.image_path;
      option.textContent = `[${image.origin}] ${image.name} (${image.size_kb} KB)`;
      select.appendChild(option);
    }

    if (galleryImages.length === 0) {
      showJson("imageResult", {
        detail: "У media/samples або media/uploads немає зображень.",
      });
      return;
    }

    const defaultSmall =
      galleryImages.find((image) => image.image_path.includes("small")) || galleryImages[0];
    const defaultLarge =
      galleryImages.find((image) => image.image_path.includes("large")) || galleryImages[0];

    document.getElementById("smallImagePath").value = defaultSmall.image_path;
    document.getElementById("largeImagePath").value = selectedPath || defaultLarge.image_path;
    select.value = selectedPath || defaultLarge.image_path;
    setImagePreview("selectedImagePreview", selectedImage()?.preview_url);
  } catch (error) {
    showJson("imageResult", error);
  }
}

function renderHistoryEntry(entry) {
  const item = document.createElement("article");
  item.className = "history-item";

  const top = document.createElement("div");
  top.className = "history-top";

  const title = document.createElement("strong");
  title.textContent = `${entry.image_type === "large" ? "Large" : "Small"} image | ${entry.state}`;

  const queue = document.createElement("span");
  queue.className = "history-pill";
  queue.textContent = entry.queue;

  top.appendChild(title);
  top.appendChild(queue);

  const body = document.createElement("div");
  body.className = "history-body";
  [
    ["Джерело", entry.source_path],
    ["Task ID", entry.task_id],
    ["Сховище", entry.storage_provider],
    ["Повідомлення", entry.status_message || "—"],
  ].forEach(([label, value]) => {
    const row = document.createElement("span");
    const strong = document.createElement("strong");
    strong.textContent = `${label}: `;
    row.appendChild(strong);
    row.appendChild(document.createTextNode(value));
    body.appendChild(row);
  });

  const footer = document.createElement("div");
  footer.className = "history-footer";

  if (entry.storage_url) {
    const storageLink = document.createElement("a");
    storageLink.href = entry.storage_url;
    storageLink.target = "_blank";
    storageLink.rel = "noreferrer";
    storageLink.textContent = "Відкрити копію в сховищі";
    footer.appendChild(storageLink);
  }

  if (entry.result?.output_url) {
    const outputLink = document.createElement("a");
    outputLink.href = entry.result.output_url;
    outputLink.target = "_blank";
    outputLink.rel = "noreferrer";
    outputLink.textContent = "Відкрити результат";
    footer.appendChild(outputLink);
  }

  const date = document.createElement("span");
  date.className = "history-date";
  date.textContent = entry.created_at
    ? new Date(entry.created_at).toLocaleString("uk-UA")
    : "Час невідомий";
  footer.appendChild(date);

  item.appendChild(top);
  item.appendChild(body);
  item.appendChild(footer);
  return item;
}

async function loadImageHistory() {
  const container = document.getElementById("imageHistoryList");
  container.textContent = "Завантаження історії...";

  try {
    const history = await requestJson("/images/history/?limit=10");
    container.innerHTML = "";

    if (history.length === 0) {
      container.textContent = "Історія обробки поки порожня.";
      return;
    }

    for (const entry of history) {
      container.appendChild(renderHistoryEntry(entry));
    }
  } catch (error) {
    container.textContent = JSON.stringify(error, null, 2);
  }
}

async function uploadImage() {
  const input = document.getElementById("uploadImageInput");
  const file = input.files?.[0];

  if (!file) {
    showJson("uploadResult", { detail: "Оберіть файл перед завантаженням." });
    return;
  }

  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch("/images/upload/", {
    method: "POST",
    body: formData,
  });

  const data = await response.json();
  if (!response.ok) {
    throw data;
  }

  showJson("uploadResult", data);
  await loadGalleryImages(data.image_path);
  setImagePreview("selectedImagePreview", data.preview_url);
  showToast("Фото завантажено та збережено.");
}

async function sendImageTask(pathId, processingMode) {
  const payload = {
    image_path: document.getElementById(pathId).value.trim(),
    processing_mode: processingMode,
  };

  if (processingMode === "large") {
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
  showToast(data.status_message || "Завдання поставлено в чергу Celery.");
  await loadImageHistory();
}

document.getElementById("todoForm").addEventListener("submit", async (event) => {
  event.preventDefault();

  const editingId = document.getElementById("todoEditingId").value.trim();
  const payload = {
    title: document.getElementById("todoTitle").value.trim(),
    description: document.getElementById("todoDescription").value.trim() || null,
    is_completed: document.getElementById("todoCompleted").checked,
  };

  try {
    if (editingId) {
      await requestJson(`/todos/${editingId}`, {
        method: "PUT",
        headers: jsonHeaders,
        body: JSON.stringify(payload),
      });
      showToast("Завдання оновлено та збережено в MongoDB.");
    } else {
      await requestJson("/todos/", {
        method: "POST",
        headers: jsonHeaders,
        body: JSON.stringify(payload),
      });
      showToast("Завдання створено та збережено в MongoDB.");
    }

    setTodoFormMode({ mode: "create" });
    await loadTodos();
  } catch (error) {
    showToast(error.detail || "Не вдалося зберегти завдання.", "error");
  }
});

document.getElementById("cancelTodoEdit").addEventListener("click", () => {
  setTodoFormMode({ mode: "create" });
  showToast("Редагування скасовано.");
});

document.getElementById("refreshTodos").addEventListener("click", loadTodos);
document.getElementById("clearTodoFilters").addEventListener("click", async () => {
  document.getElementById("todoSearch").value = "";
  document.getElementById("todoStatusFilter").value = "all";
  await loadTodos();
});

document.getElementById("todoSearch").addEventListener("input", () => {
  window.clearTimeout(todoSearchTimeout);
  todoSearchTimeout = window.setTimeout(loadTodos, 250);
});

document.getElementById("todoStatusFilter").addEventListener("change", loadTodos);

document.getElementById("rabbitForm").addEventListener("submit", async (event) => {
  event.preventDefault();

  try {
    const data = await requestJson("/rabbitmq/send-task/", {
      method: "POST",
      headers: jsonHeaders,
      body: JSON.stringify({ task: document.getElementById("rabbitTask").value }),
    });
    showJson("rabbitResult", data);
    showToast("Завдання відправлено в RabbitMQ.");
  } catch (error) {
    showJson("rabbitResult", error);
    showToast(error.detail || "RabbitMQ недоступний.", "error");
  }
});

document.getElementById("sampleImageSelect").addEventListener("change", () => {
  const image = selectedImage();
  setImagePreview("selectedImagePreview", image?.preview_url);
});

document.getElementById("useSampleForSmall").addEventListener("click", () => {
  useGalleryImage("smallImagePath");
});

document.getElementById("useSampleForLarge").addEventListener("click", () => {
  useGalleryImage("largeImagePath");
});

document.getElementById("uploadImageInput").addEventListener("change", (event) => {
  const file = event.target.files?.[0];
  if (file) {
    setImagePreview("selectedImagePreview", URL.createObjectURL(file), false);
  }
});

document.getElementById("uploadImageButton").addEventListener("click", async () => {
  try {
    await uploadImage();
  } catch (error) {
    showJson("uploadResult", error);
    showToast(error.detail || "Не вдалося завантажити фото.", "error");
  }
});

document.getElementById("smallImageForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  try {
    await sendImageTask("smallImagePath", "small");
  } catch (error) {
    showJson("imageResult", error);
    showToast(error.detail || "Не вдалося відправити small image task.", "error");
  }
});

document.getElementById("largeImageForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  try {
    await sendImageTask("largeImagePath", "large");
  } catch (error) {
    showJson("imageResult", error);
    showToast(error.detail || "Не вдалося відправити large image task.", "error");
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
    await loadImageHistory();
    showToast(`Статус задачі: ${data.state}`);
  } catch (error) {
    showJson("imageResult", error);
    showToast(error.detail || "Не вдалося отримати статус задачі.", "error");
  }
});

document.getElementById("refreshImageHistory").addEventListener("click", loadImageHistory);

setTodoFormMode({ mode: "create" });
loadTodos();
loadGalleryImages();
loadImageHistory();
