// Обращаемся по относительному пути. Nginx проксирует /api/* на backend,
// поэтому фронт вообще не знает, что backend — это отдельный контейнер/сервис.
async function loadUsers() {
    const statusEl = document.getElementById("status");
    const listEl = document.getElementById("users");
    try {
        const res = await fetch("/api/users");
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const users = await res.json();
        listEl.innerHTML = users
            .map((u) => `<li>${u.name} — ${u.email}</li>`)
            .join("");
        statusEl.textContent = "";
    } catch (err) {
        statusEl.textContent = `Ошибка загрузки: ${err.message}`;
    }
}

loadUsers();
