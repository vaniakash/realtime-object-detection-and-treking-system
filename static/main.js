// Elements
const fpsEl = document.getElementById('fps-val');
const trackCountEl = document.getElementById('track-count-val');
const entriesEl = document.getElementById('entries-val');
const exitsEl = document.getElementById('exits-val');
const skipValEl = document.getElementById('skip-val');
const confDisplay = document.getElementById('conf-display');

// Inputs
const confSlider = document.getElementById('confidence');
const skipSelect = document.getElementById('skip-frames');
const imgszSelect = document.getElementById('imgsz');
const sourceInput = document.getElementById('video-source');
const filterInput = document.getElementById('class-filters');
const btnSource = document.getElementById('btn-update-source');
const btnFilter = document.getElementById('btn-update-filter');

// Modal elements
const modal = document.getElementById('name-modal');
const modalTrackId = document.getElementById('modal-track-id');
const modalInput = document.getElementById('modal-name-input');
const modalConfirm = document.getElementById('modal-confirm');
const modalCancel = document.getElementById('modal-cancel');

let initialLoadDone = false;
let pendingTrackId = null;

// ─── Stats Polling ──────────────────────────────────────────────────────────
setInterval(fetchStats, 500);

async function fetchStats() {
    try {
        const res = await fetch('/api/stats');
        const data = await res.json();

        fpsEl.innerText = data.fps.toFixed(1);
        trackCountEl.innerText = data.track_count;
        entriesEl.innerText = data.entries;
        exitsEl.innerText = data.exits;
        skipValEl.innerText = data.skip_frames;

        if (!initialLoadDone) {
            sourceInput.value = data.source;
            filterInput.value = data.target_classes.join(", ");
            initialLoadDone = true;
        }

        renderActiveTracks(data.active_tracks || []);
    } catch (e) {
        console.error("Failed to fetch stats", e);
    }
}

// ─── Active Tracks Panel ────────────────────────────────────────────────────
function renderActiveTracks(tracks) {
    const el = document.getElementById('active-tracks-list');
    if (!tracks.length) {
        el.innerHTML = '<p class="text-gray-500 text-xs">No active tracks...</p>';
        return;
    }
    el.innerHTML = tracks.map(t => {
        const nameTag = t.person_name
            ? `<span class="text-emerald-400 font-semibold">${t.person_name}</span>`
            : `<span class="text-gray-500 italic text-xs">unnamed</span>`;
        return `
        <div class="flex items-center justify-between bg-gray-800 rounded px-3 py-2 cursor-pointer hover:bg-gray-700 transition-colors"
             onclick="openNameModal(${t.track_id}, '${t.person_name}')">
            <div class="flex items-center space-x-2">
                <span class="font-mono text-indigo-400 text-xs">#${t.track_id}</span>
                <span class="text-gray-300">${t.class_name}</span>
                ${nameTag}
            </div>
            <span class="text-xs text-gray-600 hover:text-gray-400">✏️</span>
        </div>`;
    }).join('');
}

// ─── Name Modal Logic ───────────────────────────────────────────────────────
function openNameModal(trackId, existingName) {
    pendingTrackId = trackId;
    modalTrackId.innerText = trackId;
    modalInput.value = existingName || '';
    modal.classList.remove('hidden');
    modalInput.focus();
}

modalCancel.addEventListener('click', () => {
    modal.classList.add('hidden');
    pendingTrackId = null;
});

modal.addEventListener('click', (e) => {
    if (e.target === modal) {
        modal.classList.add('hidden');
        pendingTrackId = null;
    }
});

modalInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') modalConfirm.click();
    if (e.key === 'Escape') modalCancel.click();
});

modalConfirm.addEventListener('click', async () => {
    const name = modalInput.value.trim();
    if (!name || pendingTrackId === null) return;

    try {
        const res = await fetch('/api/name_person', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ track_id: pendingTrackId, name })
        });
        const data = await res.json();
        console.log(`Named Track #${data.track_id} as "${data.name}" (visit #${data.visit_count})`);
        modal.classList.add('hidden');
        pendingTrackId = null;
        fetchPersons(); // refresh registry
    } catch (e) {
        console.error("Failed to assign name", e);
    }
});

// ─── Person Registry Panel ──────────────────────────────────────────────────
async function fetchPersons() {
    try {
        const res = await fetch('/api/persons');
        const persons = await res.json();
        const el = document.getElementById('persons-list');

        if (!persons.length) {
            el.innerHTML = '<p class="text-gray-500 text-xs">No named persons yet...</p>';
            return;
        }

        el.innerHTML = persons.map(p => {
            const visits = p.visit_count;
            const badge = visits >= 3
                ? `<span class="bg-rose-600 text-white text-xs px-2 py-0.5 rounded-full">⚠️ ${visits} visits</span>`
                : `<span class="bg-gray-700 text-gray-300 text-xs px-2 py-0.5 rounded-full">${visits} visit${visits > 1 ? 's' : ''}</span>`;
            const lastSeen = p.last_seen ? p.last_seen.substring(0, 16).replace('T', ' ') : '—';
            return `
            <div class="bg-gray-800 rounded px-3 py-2">
                <div class="flex items-center justify-between">
                    <span class="text-white font-semibold">${p.name}</span>
                    ${badge}
                </div>
                <div class="text-gray-500 text-xs mt-1">
                    Track #${p.track_id} · Last seen: ${lastSeen}
                </div>
            </div>`;
        }).join('');
    } catch (e) {
        console.error("Failed to fetch persons", e);
    }
}

// Refresh persons every 5 seconds
setInterval(fetchPersons, 5000);
fetchPersons();
fetchStats();

// ─── Settings ───────────────────────────────────────────────────────────────
async function updateSettings() {
    let classesRaw = filterInput.value.split(',').map(s => s.trim()).filter(s => s !== "");
    const payload = {
        confidence: parseFloat(confSlider.value),
        skip_frames: parseInt(skipSelect.value),
        imgsz: parseInt(imgszSelect.value),
        source: sourceInput.value,
        target_classes: classesRaw
    };
    try {
        await fetch('/api/settings', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
    } catch (e) {
        console.error("Failed to post settings update", e);
    }
}

confSlider.addEventListener('input', (e) => {
    confDisplay.innerText = parseFloat(e.target.value).toFixed(2);
});
confSlider.addEventListener('change', updateSettings);
skipSelect.addEventListener('change', updateSettings);
imgszSelect.addEventListener('change', updateSettings);
btnSource.addEventListener('click', updateSettings);
btnFilter.addEventListener('click', updateSettings);

// ─── Analytics Chart ─────────────────────────────────────────────────────────
const ctx = document.getElementById('analyticsChart').getContext('2d');
const chart = new Chart(ctx, {
    type: 'line',
    data: {
        labels: [],
        datasets: [
            { label: 'Entries', data: [], borderColor: '#10b981', backgroundColor: 'rgba(16,185,129,0.1)', fill: true, tension: 0.3 },
            { label: 'Exits',   data: [], borderColor: '#f43f5e', backgroundColor: 'rgba(244,63,94,0.1)',  fill: true, tension: 0.3 }
        ]
    },
    options: {
        responsive: true, maintainAspectRatio: false,
        plugins: { legend: { labels: { color: '#c9d1d9' } } },
        scales: {
            x: { ticks: { color: '#8b949e' }, grid: { color: '#30363d' } },
            y: { ticks: { color: '#8b949e', stepSize: 1 }, grid: { color: '#30363d' } }
        }
    }
});

async function refreshChart() {
    try {
        const res = await fetch('/api/history?minutes=60');
        const data = await res.json();
        chart.data.labels = data.labels;
        chart.data.datasets[0].data = data.entries;
        chart.data.datasets[1].data = data.exits;
        chart.update();
    } catch (e) { console.error("Failed to fetch history", e); }
}

setInterval(refreshChart, 10000);
setTimeout(refreshChart, 500);

// ─── Face Registry ───────────────────────────────────────────────────────────
async function fetchFaceRegistry() {
    try {
        const res = await fetch('/api/face_registry');
        const data = await res.json();
        const el = document.getElementById('face-registry-list');

        if (!data.length) {
            el.innerHTML = '<p class="text-gray-500 text-xs">No faces registered yet.</p>';
            return;
        }

        el.innerHTML = data.map(p => `
            <div class="flex items-center justify-between bg-gray-800 rounded px-3 py-1.5">
                <div class="flex items-center gap-2">
                    <span class="text-emerald-400">✅</span>
                    <span class="text-white text-sm font-semibold">${p.name}</span>
                    <span class="text-gray-500 text-xs">${p.photos} photo${p.photos > 1 ? 's' : ''}</span>
                </div>
                <button onclick="deleteFace('${p.name}')"
                    class="text-rose-500 hover:text-rose-400 text-xs px-2 py-0.5 rounded hover:bg-gray-700 transition-colors">
                    Remove
                </button>
            </div>
        `).join('');
    } catch (e) {
        console.error("Failed to fetch face registry", e);
    }
}

async function deleteFace(name) {
    if (!confirm(`Remove "${name}" from face registry?`)) return;
    await fetch('/api/delete_face', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name })
    });
    fetchFaceRegistry();
}

// Capture snapshot via server endpoint (avoids browser canvas-taint on MJPEG)
document.getElementById('btn-register-face').addEventListener('click', async () => {
    const nameInput = document.getElementById('face-name-input');
    const statusEl  = document.getElementById('face-reg-status');
    const name = nameInput.value.trim();

    if (!name) {
        statusEl.textContent = '⚠️ Please enter a name first.';
        statusEl.className = 'text-xs text-amber-400 text-center';
        return;
    }

    statusEl.textContent = '📸 Capturing snapshot from camera...';
    statusEl.className = 'text-xs text-indigo-400 text-center';

    try {
        // Step 1: Fetch live frame from server as JPEG blob
        const snapRes = await fetch('/api/snapshot');
        if (!snapRes.ok) {
            statusEl.textContent = '❌ Camera not ready. Start the video feed first.';
            statusEl.className = 'text-xs text-rose-400 text-center';
            return;
        }

        // Step 2: Convert blob to base64
        const blob      = await snapRes.blob();
        const b64       = await new Promise((resolve) => {
            const reader = new FileReader();
            reader.onloadend = () => resolve(reader.result.split(',')[1]);
            reader.readAsDataURL(blob);
        });

        statusEl.textContent = '🔄 Processing face...';

        // Step 3: Send to registration endpoint
        const regRes  = await fetch('/api/register_face', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, image_b64: b64 })
        });
        const data = await regRes.json();

        if (data.status === 'ok') {
            statusEl.textContent = `✅ ${data.message}`;
            statusEl.className = 'text-xs text-emerald-400 text-center';
            nameInput.value = '';
            fetchFaceRegistry();
        } else {
            statusEl.textContent = `❌ ${data.message || data.error}`;
            statusEl.className = 'text-xs text-rose-400 text-center';
        }
    } catch (e) {
        statusEl.textContent = '❌ Network error — is the server running?';
        statusEl.className = 'text-xs text-rose-400 text-center';
        console.error(e);
    }
});

// Load face registry on startup and refresh every 10 seconds
fetchFaceRegistry();
setInterval(fetchFaceRegistry, 10000);


