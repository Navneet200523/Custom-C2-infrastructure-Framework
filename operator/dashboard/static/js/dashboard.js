// ── Agents ────────────────────────────────────────────────────────────────────
async function loadAgents() {
    const data  = await fetch("/agents").then(r => r.json());
    const tbody = document.getElementById("agents-body");
    const active = data.filter(a => a.status === "active").length;
    const dead   = data.filter(a => a.status === "dead").length;
    document.getElementById("agent-count").textContent =
        `${active} active / ${dead} dead`;

    if (!data.length) {
        tbody.innerHTML = `<tr><td colspan="8" class="empty">Waiting for beacons...</td></tr>`;
        return;
    }
    tbody.innerHTML = data.map(a => {
        const alive = a.status === "active";
        return `<tr class="${alive ? "" : "row-dead"}">
          <td title="${a.id}">${a.id.slice(0,8)}…</td>
          <td>${a.hostname}</td>
          <td>${a.ip}</td>
          <td>${a.os}</td>
          <td>${a.user}</td>
          <td class="status-${a.status}">${alive ? "●" : "○"} ${a.status.toUpperCase()}</td>
          <td>${formatLastSeen(a.last_seen)}</td>
          <td>${alive
            ? `<button class="btn-sm" onclick="selectAgent('${a.id}')">SELECT</button>`
            : `<span class="dead-label">OFFLINE</span>`}
          </td></tr>`;
    }).join("");
    loadMitre();
    drawNetworkMap(data);
}

function selectAgent(id) {
    document.getElementById("task-agent-id").value  = id;
    document.getElementById("file-agent-id").value  = id;
    document.getElementById("filter-agent").value   = id;
    loadResults(id);
    loadFileList(id);
}

function formatLastSeen(str) {
    const diff = Math.floor((Date.now() - new Date(str + " UTC")) / 1000);
    if (diff < 60)   return `${diff}s ago`;
    if (diff < 3600) return `${Math.floor(diff/60)}m ago`;
    return `${Math.floor(diff/3600)}h ago`;
}

// ── Tasks ─────────────────────────────────────────────────────────────────────
async function queueTask() {
    const agent_id = document.getElementById("task-agent-id").value.trim();
    const command  = document.getElementById("task-command").value.trim();
    const feedback = document.getElementById("task-feedback");
    if (!agent_id || !command) {
        feedback.style.color = "#e03030";
        feedback.textContent = "[!] Agent ID and command required";
        return;
    }
    const st = await fetch(`/status/${agent_id}`).then(r => r.json());
    if (st.status === "dead") {
        feedback.style.color = "#e03030";
        feedback.textContent = "[!] Agent is DEAD — cannot queue task";
        return;
    }
    const data = await fetch("/task", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({agent_id, command})
    }).then(r => r.json());
    feedback.style.color = "#00e676";
    feedback.textContent = `[+] Task #${data.task_id} queued`;
    document.getElementById("task-command").value = "";
}

async function loadResults(agent_id) {
    if (!agent_id) return;
    const tasks = await fetch(`/tasks/${agent_id}`).then(r => r.json());
    const el    = document.getElementById("results-body");
    if (!tasks.length) {
        el.innerHTML = `<p class="empty">No tasks yet</p>`; return;
    }
    el.innerHTML = tasks.reverse().map(t => `
        <div class="result-card">
          <div class="result-header">
            <span>Task #${t.id} — ${t.command}</span>
            <span>${t.mitre || "—"} | ${t.status.toUpperCase()}</span>
          </div>
          ${t.result ? `<pre class="result-output">${t.result}</pre>` : ""}
        </div>`).join("");
}

// ── File Browser ──────────────────────────────────────────────────────────────
async function requestFile() {
    const agent_id = document.getElementById("file-agent-id").value.trim();
    const path     = document.getElementById("file-path").value.trim();
    const feedback = document.getElementById("file-feedback");
    if (!agent_id || !path) {
        feedback.style.color = "#e03030";
        feedback.textContent = "[!] Agent ID and path required";
        return;
    }
    const st = await fetch(`/status/${agent_id}`).then(r => r.json());
    if (st.status === "dead") {
        feedback.style.color = "#e03030";
        feedback.textContent = "[!] Agent is DEAD";
        return;
    }
    const data = await fetch("/file/request", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({agent_id, path})
    }).then(r => r.json());
    feedback.style.color = "#ffd740";
    feedback.textContent = `[~] File requested — waiting for next beacon`;
    document.getElementById("file-path").value = "";
    setTimeout(() => loadFileList(agent_id), 2000);
}

async function loadFileList(agent_id) {
    if (!agent_id) return;
    const files = await fetch(`/file/list/${agent_id}`).then(r => r.json());
    const el    = document.getElementById("file-list");
    if (!files.length) {
        el.innerHTML = `<p class="empty">No files requested yet</p>`; return;
    }
    el.innerHTML = files.reverse().map(f => {
        const size = f.size_bytes ? `${(f.size_bytes/1024).toFixed(1)} KB` : "";
        const dl   = f.status === "done"
            ? `<a class="btn-dl" href="/file/download/${f.id}" download>DOWNLOAD</a>`
            : `<span class="file-status-pending">PENDING</span>`;
        return `<div class="file-item">
          <div>
            <span class="file-name">${f.path}</span>
            <span class="file-size">${size}</span>
          </div>
          ${dl}
        </div>`;
    }).join("");
}

// ── Network Map (D3.js) ───────────────────────────────────────────────────────
function drawNetworkMap(agents) {
    const svg    = document.getElementById("network-svg");
    const W      = svg.clientWidth  || 600;
    const H      = svg.clientHeight || 340;
    svg.innerHTML = "";

    const ns = "http://www.w3.org/2000/svg";

    // Define arrow marker
    const defs   = document.createElementNS(ns, "defs");
    const marker = document.createElementNS(ns, "marker");
    marker.setAttribute("id",          "arrow");
    marker.setAttribute("viewBox",     "0 0 10 10");
    marker.setAttribute("refX",        "9");
    marker.setAttribute("refY",        "5");
    marker.setAttribute("markerWidth", "6");
    marker.setAttribute("markerHeight","6");
    marker.setAttribute("orient",      "auto");
    const path = document.createElementNS(ns, "path");
    path.setAttribute("d",    "M0,0 L10,5 L0,10 z");
    path.setAttribute("fill", "#555e6b");
    marker.appendChild(path);
    defs.appendChild(marker);
    svg.appendChild(defs);

    // C2 server node at center
    const cx = W / 2;
    const cy = H / 2;

    // Draw agent nodes in a circle around C2
    const radius = Math.min(W, H) * 0.35;
    agents.forEach((agent, i) => {
        const angle = (2 * Math.PI * i) / Math.max(agents.length, 1);
        const ax    = cx + radius * Math.cos(angle);
        const ay    = cy + radius * Math.sin(angle);
        const alive = agent.status === "active";

        // Link line
        const line = document.createElementNS(ns, "line");
        line.setAttribute("x1", cx); line.setAttribute("y1", cy);
        line.setAttribute("x2", ax); line.setAttribute("y2", ay);
        line.setAttribute("class", alive ? "link-active" : "link-dead");
        line.setAttribute("marker-end", "url(#arrow)");
        svg.appendChild(line);

        // Agent circle
        const circle = document.createElementNS(ns, "circle");
        circle.setAttribute("cx", ax);
        circle.setAttribute("cy", ay);
        circle.setAttribute("r",  10);
        circle.setAttribute("class", alive ? "node-agent-active" : "node-agent-dead");
        circle.setAttribute("title", agent.hostname);
        svg.appendChild(circle);

        // Agent label
        const label = document.createElementNS(ns, "text");
        label.setAttribute("x",           ax);
        label.setAttribute("y",           ay + 22);
        label.setAttribute("text-anchor", "middle");
        label.setAttribute("class",       "node-label");
        label.textContent = agent.hostname.slice(0, 10);
        svg.appendChild(label);

        // IP label
        const ip = document.createElementNS(ns, "text");
        ip.setAttribute("x",           ax);
        ip.setAttribute("y",           ay + 34);
        ip.setAttribute("text-anchor", "middle");
        ip.setAttribute("class",       "node-label");
        ip.style.fontSize = "9px";
        ip.style.fill     = "#555e6b";
        ip.textContent    = agent.ip;
        svg.appendChild(ip);
    });

    // C2 server node on top
    const c2circle = document.createElementNS(ns, "circle");
    c2circle.setAttribute("cx",    cx);
    c2circle.setAttribute("cy",    cy);
    c2circle.setAttribute("r",     16);
    c2circle.setAttribute("class", "node-c2");
    svg.appendChild(c2circle);

    const c2label = document.createElementNS(ns, "text");
    c2label.setAttribute("x",           cx);
    c2label.setAttribute("y",           cy + 30);
    c2label.setAttribute("text-anchor", "middle");
    c2label.setAttribute("class",       "node-label");
    c2label.textContent = "C2";
    svg.appendChild(c2label);
}

// ── Notifications ─────────────────────────────────────────────────────────────
let lastNotifCount = 0;

async function checkNotifications() {
    const data  = await fetch("/notifications/unseen_count").then(r => r.json());
    const badge = document.getElementById("notif-badge");
    badge.textContent = data.count;
    badge.style.display = data.count > 0 ? "inline" : "none";

    // Show toast for new notifications
    if (data.count > lastNotifCount) {
        const notifs = await fetch("/notifications").then(r => r.json());
        const newest = notifs.filter(n => !n.seen)[0];
        if (newest) showToast(newest);
    }
    lastNotifCount = data.count;
}

async function loadNotifPanel() {
    const notifs = await fetch("/notifications").then(r => r.json());
    const el     = document.getElementById("notif-list");
    if (!notifs.length) {
        el.innerHTML = `<p class="empty">No alerts yet</p>`; return;
    }
    el.innerHTML = notifs.map(n => `
        <div class="notif-item ${n.seen ? "" : "unseen"}">
          <div class="notif-dot dot-${n.type}"></div>
          <span class="notif-msg">${n.message}</span>
          <span class="notif-time">${formatLastSeen(n.created_at)}</span>
        </div>`).join("");
}

function toggleNotifPanel() {
    const panel = document.getElementById("notif-panel");
    const open  = panel.style.display === "none";
    panel.style.display = open ? "block" : "none";
    if (open) { loadNotifPanel(); markAllSeen(); }
}

async function markAllSeen() {
    await fetch("/notifications/mark_seen", {method: "POST"});
    document.getElementById("notif-badge").textContent = "0";
    document.getElementById("notif-badge").style.display = "none";
    lastNotifCount = 0;
}

function showToast(notif) {
    const colors = {
        agent_dead: "#e03030",
        agent_new:  "#00e676",
        task_done:  "#40c4ff",
        file_done:  "#ffd740"
    };
    const toast = document.createElement("div");
    toast.style.cssText = `
        position:fixed; bottom:24px; right:24px; z-index:9999;
        background:#0f1318; border:1px solid ${colors[notif.type] || "#555"};
        border-left:4px solid ${colors[notif.type] || "#555"};
        padding:12px 18px; border-radius:4px;
        font-family:'Share Tech Mono',monospace; font-size:12px;
        color:#c8ccd4; max-width:340px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.5);
        animation: slideIn 0.3s ease;
    `;
    toast.textContent = notif.message;
    document.body.appendChild(toast);
    setTimeout(() => toast.remove(), 4000);
}

// ── MITRE Heatmap ─────────────────────────────────────────────────────────────
async function loadMitre() {
    const agents = await fetch("/agents").then(r => r.json());
    const hitSet = new Set();
    for (const a of agents) {
        const tasks = await fetch(`/tasks/${a.id}`).then(r => r.json());
        tasks.forEach(t => {
            if (t.mitre) hitSet.add(t.mitre.split("-")[0].trim());
        });
    }
    const techniques = [
        "T1033","T1016","T1049","T1057","T1083","T1003",
        "T1053","T1105","T1222","T1021","T1041","T1059",
        "T1078","T1110","T1134","T1548","T1055","T1027"
    ];
    document.getElementById("mitre-heatmap").innerHTML = techniques.map(t =>
        `<div class="mitre-cell ${hitSet.has(t) ? "hit" : ""}">${t}</div>`
    ).join("");
}

// ── Init ──────────────────────────────────────────────────────────────────────
loadAgents();
checkNotifications();
setInterval(loadAgents,         3000);
setInterval(checkNotifications, 3000);
setInterval(() => {
    const id = document.getElementById("task-agent-id").value.trim();
    if (id) { loadResults(id); loadFileList(id); }
}, 3000);
