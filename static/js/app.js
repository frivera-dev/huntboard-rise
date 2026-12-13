const MAX_HUNT = 4;
const HUNT_KEY = "hb-hunt-ids";
const CHECK_KEY = "hb-check";

/** Base path for GitHub Pages project sites and local/Rust root. */
const BASE = (() => {
  const scripts = [...document.querySelectorAll("script[src]")];
  const s = scripts.find((x) => /app\.js(?:\?|$)/.test(x.src));
  if (!s) return "";
  try {
    const path = new URL(s.src, location.href).pathname;
    return path.replace(/\/js\/app\.js$/i, "").replace(/\/$/, "");
  } catch {
    return "";
  }
})();

function res(path) {
  const p = path.startsWith("/") ? path : `/${path}`;
  return `${BASE}${p}` || p;
}

function media(src) {
  if (!src) return "";
  if (/^https?:\/\//i.test(src)) return src;
  return res(src.startsWith("/") ? src : `/${src}`);
}

async function loadJson(name) {
  const tries = [res(`/api/${name}`), res(`/data/${name}.json`)];
  for (const url of tries) {
    try {
      const r = await fetch(url);
      if (r.ok) return r.json();
    } catch {
      /* try next */
    }
  }
  throw new Error(`No se pudo cargar ${name}`);
}

const state = {
  monsters: [],
  locales: [],
  builds: null,
  progression: null,
  items: null,
  dangos: null,
  loadouts: null,
  meta: null,
  huntIds: loadHuntIds(),
  focusId: null,
  activeLoadoutId: null,
  atlasElement: "all",
  atlasThreat: "all",
  priorityFilter: "focus",
};

const PRIORITY_LABELS = {
  focus: "Para ahora",
  "urgent-next": "Urgente",
  a4: "Anomalía A4",
  farm: "Farm útil",
  all: "Todos",
};

const FOCUS_PRIORITIES = new Set([
  "urgent-next",
  "a4",
  "farm",
  "anomaly-farm",
  "recent",
  "goal-mr100",
  "active",
]);

function loadHuntIds() {
  try {
    const raw = JSON.parse(localStorage.getItem(HUNT_KEY) || "[]");
    return Array.isArray(raw) ? raw.slice(0, MAX_HUNT) : [];
  } catch {
    return [];
  }
}

function saveHuntIds() {
  localStorage.setItem(HUNT_KEY, JSON.stringify(state.huntIds));
}

function monsterName(m) {
  return m.name_es && m.name_es !== m.name ? `${m.name_es}` : m.name;
}

function monsterSub(m) {
  return m.name_es && m.name_es !== m.name ? m.name : m.species;
}

async function boot() {
  const [meta, monsters, locales, builds, progression, items, dangos, loadouts] = await Promise.all([
    loadJson("meta"),
    loadJson("monsters"),
    loadJson("locales"),
    loadJson("builds"),
    loadJson("progression"),
    loadJson("items"),
    loadJson("dangos").catch(() => null),
    loadJson("loadouts").catch(() => null),
  ]);
  state.meta = meta;
  state.monsters = monsters;
  state.locales = locales;
  state.builds = builds;
  state.progression = progression;
  state.items = items;
  state.dangos = dangos || items.dangos || { catalog: [], presets: [], slots: 3 };
  state.loadouts = loadouts || { loadouts: [], map_image: "/img/loadout-map-center.jpg", mr: 70 };
  if (state.loadouts.map_image) state.loadouts.map_image = media(state.loadouts.map_image);
  for (const m of state.monsters) {
    if (m.icon) m.icon = media(m.icon);
  }
  for (const d of state.dangos.catalog || []) {
    if (d.icon) d.icon = media(d.icon);
  }
  state.activeLoadoutId = state.loadouts.active_id || state.loadouts.loadouts?.[0]?.id;

  state.huntIds = state.huntIds.filter((id) => state.monsters.some((m) => m.id === id));
  if (!state.focusId && state.huntIds[0]) state.focusId = state.huntIds[0];

  renderDuoPills();
  renderPriorityChips();
  renderMonsterRail();
  renderHuntSession();
  renderSetView();
  renderDangosView();
  renderElementFilters();
  renderAtlas();
  renderBuilds();
  renderZones();
  renderRuta();
  wireNav();
  wireSearch();
  wireDrawer();

  if (!state.huntIds.length) {
    const urgent = state.monsters.find((m) => m.priority === "urgent-next");
    if (urgent) addToHunt(urgent.id);
  }
}

function activeLoadout() {
  return (state.loadouts.loadouts || []).find((l) => l.id === state.activeLoadoutId) || state.loadouts.loadouts?.[0];
}

function recommendBuildsForHunt(monsters, agg) {
  const list = state.loadouts.loadouts || [];
  const sns = list.find((l) => l.weapon_type === "sns");
  const db = list.find((l) => l.weapon_type === "db");
  const topElems = (agg.bestShared || []).map((w) => w.element);
  const primary = topElems[0] || "raw";

  const dbWeapon =
    db?.weapons_by_element?.find((w) => w.element === primary) ||
    db?.weapons_by_element?.find((w) => topElems.includes(w.element));

  const snsSwap = sns?.swap_by_element?.[primary];
  const dbSwap = db?.swap_by_element?.[primary];

  const perMonster = monsters.map((m) => {
    const best = m.best_element || "raw";
    const weapon = db?.weapons_by_element?.find((w) => w.element === best);
    return {
      monster: m,
      element: best,
      element_label: m.best_element_label || best,
      db_weapon: weapon?.name || "Raw / mejor matchup",
    };
  });

  return { sns, db, primary, dbWeapon, snsSwap, dbSwap, perMonster, topElems };
}

function huntMonsters() {
  return state.huntIds.map((id) => state.monsters.find((m) => m.id === id)).filter(Boolean);
}

function renderDuoPills() {
  const el = document.getElementById("duo-pills");
  el.innerHTML = state.builds.players
    .map(
      (p) => `
      <div class="pill">
        <span class="dot" style="background:${p.color}"></span>
        <span>${p.name} · ${p.weapon_label} <small>MR ${p.mr}</small></span>
      </div>`
    )
    .join("");
}

function renderPriorityChips() {
  const el = document.getElementById("priority-chips");
  el.innerHTML = Object.entries(PRIORITY_LABELS)
    .map(
      ([id, label]) =>
        `<button class="chip ${state.priorityFilter === id ? "active" : ""}" data-priority="${id}">${label}</button>`
    )
    .join("");
  el.querySelectorAll(".chip").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.priorityFilter = btn.dataset.priority;
      renderPriorityChips();
      renderMonsterRail();
    });
  });
}

function filteredMonsters() {
  let list = [...state.monsters];
  const f = state.priorityFilter;
  if (f === "focus") {
    list = list.filter((m) => FOCUS_PRIORITIES.has(m.priority) || m.threat >= 7);
    list.sort((a, b) => {
      const rank = (m) =>
        m.priority === "urgent-next" ? 0 :
        m.priority === "a4" ? 1 :
        m.priority === "farm" || m.priority === "anomaly-farm" ? 2 :
        m.priority === "goal-mr100" ? 3 : 4;
      return rank(a) - rank(b) || b.threat - a.threat;
    });
  } else if (f === "all") {
    list.sort((a, b) => monsterName(a).localeCompare(monsterName(b), "es"));
  } else {
    list = list.filter((m) => m.priority === f);
    list.sort((a, b) => b.threat - a.threat);
  }
  return list;
}

function renderMonsterRail() {
  const el = document.getElementById("monster-rail");
  const list = filteredMonsters();
  el.innerHTML = list
    .map((m) => {
      const inHunt = state.huntIds.includes(m.id);
      return `
      <article class="monster-card ${inHunt ? "active" : ""}" data-id="${m.id}">
        <img src="${m.icon}" alt="${monsterName(m)}" loading="lazy" width="64" height="64" />
        <div class="monster-card-info">
          <strong>${monsterName(m)}</strong>
          <span>${monsterSub(m)} · ★${m.threat} · ${m.best_element_label || "Raw"}</span>
        </div>
        ${
          inHunt
            ? `<button type="button" class="add-btn in" data-focus="${m.id}" title="Ya está en la misión">En misión</button>`
            : `<button type="button" class="add-btn" data-add="${m.id}">+ Agregar</button>`
        }
      </article>`;
    })
    .join("");
  el.querySelectorAll("[data-add]").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.preventDefault();
      e.stopPropagation();
      addToHunt(btn.dataset.add, true);
    });
  });
  el.querySelectorAll("[data-focus]").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.preventDefault();
      e.stopPropagation();
      state.focusId = btn.dataset.focus;
      renderHuntSession();
      flashToast("Ya estaba en la misión — mirá el briefing al centro");
    });
  });
}

function bestStars(m) {
  const w = (m.weaknesses || []).find((x) => x.element === m.best_element);
  return w ? w.stars : 0;
}

function stars(n) {
  return "★".repeat(Math.max(0, Number(n) || 0)) || "–";
}

function flashToast(msg) {
  let toast = document.getElementById("hunt-toast");
  if (!toast) {
    toast = document.createElement("div");
    toast.id = "hunt-toast";
    toast.className = "hunt-toast";
    document.body.appendChild(toast);
  }
  toast.textContent = msg;
  toast.classList.add("show");
  clearTimeout(flashToast._t);
  flashToast._t = setTimeout(() => toast.classList.remove("show"), 2200);
}

function addToHunt(id, announce = false) {
  const m = state.monsters.find((x) => x.id === id);
  if (!m) return;

  if (state.huntIds.includes(id)) {
    state.focusId = id;
    renderHuntSession();
    if (announce) flashToast(`${monsterName(m)} ya está en la misión`);
    return;
  }
  if (state.huntIds.length >= MAX_HUNT) {
    const dropped = state.monsters.find((x) => x.id === state.huntIds[0]);
    state.huntIds = [...state.huntIds.slice(1), id];
    if (announce) {
      flashToast(
        `Misión llena: saqué ${dropped ? monsterName(dropped) : "uno"} y sumé ${monsterName(m)}`
      );
    }
  } else {
    state.huntIds.push(id);
    if (announce) flashToast(`Sumado: ${monsterName(m)} (${state.huntIds.length}/${MAX_HUNT})`);
  }
  state.focusId = id;
  saveHuntIds();
  renderMonsterRail();
  renderHuntSession();
  document.getElementById("hunt-panel")?.scrollIntoView({ behavior: "smooth", block: "start" });
}

function removeFromHunt(id) {
  state.huntIds = state.huntIds.filter((x) => x !== id);
  if (state.focusId === id) state.focusId = state.huntIds[0] || null;
  saveHuntIds();
  renderMonsterRail();
  renderHuntSession();
}

function clearHunt() {
  state.huntIds = [];
  state.focusId = null;
  saveHuntIds();
  renderMonsterRail();
  renderHuntSession();
}

function elClass(el) {
  return `el-${el || "raw"}`;
}

function aggregateHunt(monsters) {
  const weakMap = new Map();
  const ailments = new Set();
  const locales = new Set();
  let anyCapturable = false;
  let anyElder = false;
  let needsFlash = false;
  let needsShock = false;
  let needsPitfall = false;
  let hard = false;

  for (const m of monsters) {
    for (const w of m.weaknesses || []) {
      if (!["fire", "water", "thunder", "ice", "dragon", "blast", "poison", "paralysis", "sleep"].includes(w.element)) continue;
      const prev = weakMap.get(w.element) || { element: w.element, label: w.label, stars: 0, hits: 0 };
      prev.stars += Number(w.stars) || 0;
      prev.hits += 1;
      weakMap.set(w.element, prev);
    }
    for (const a of m.ailments || []) ailments.add(a);
    for (const l of m.locales || []) locales.add(l);
    if (m.is_elder) anyElder = true;
    else anyCapturable = true;
    if (m.traps?.flash) needsFlash = true;
    if (m.traps?.shock) needsShock = true;
    if (m.traps?.pitfall) needsPitfall = true;
    if (m.threat >= 8 || m.is_elder || String(m.priority).includes("risen") || m.priority === "urgent-next") hard = true;
  }

  const ranked = [...weakMap.values()]
    .map((w) => ({ ...w, score: w.stars / Math.max(1, monsters.length) }))
    .sort((a, b) => b.score - a.score || b.stars - a.stars);

  const bestShared = ranked.filter((w) => ["fire", "water", "thunder", "ice", "dragon"].includes(w.element)).slice(0, 3);

  return {
    ranked,
    bestShared,
    ailments: [...ailments],
    locales: [...locales],
    anyCapturable,
    anyElder,
    needsFlash,
    needsShock,
    needsPitfall,
    hard,
    multi: monsters.length > 1,
  };
}

function missionDangoContext(monsters, agg) {
  const names = monsters.map((m) => monsterName(m));
  const reasons = [];
  if (agg.hard || agg.anyElder) reasons.push("misión dura / elder");
  if (agg.multi) reasons.push(`${monsters.length} bosses`);
  if (agg.anyCapturable && !agg.anyElder) reasons.push("captura posible");
  if (agg.ailments.some((a) => /blight|poison|sleep|blast|blood|defens/i.test(a))) {
    reasons.push("ailments peligrosos");
  }
  if (agg.needsFlash) reasons.push("flash útil");
  return {
    title: names.length ? names.join(" + ") : "Sin misión",
    reasons: reasons.length ? reasons : ["prep general"],
  };
}

function scoreDangosForRole(role, agg) {
  const catalog = state.dangos.catalog || [];
  const byId = Object.fromEntries(catalog.map((d) => [d.id, d]));
  const scores = new Map(catalog.map((d) => [d.id, 0]));
  const bump = (id, n) => scores.set(id, (scores.get(id) || 0) + n);

  // Shared mission pressure (IDs = comida ES / Kiranico)
  if (agg.hard || agg.anyElder) {
    bump("asegurado", 9);
    bump("valor", 7);
    bump("defensor-a", 5);
  }
  if (agg.multi) {
    bump("debilitador", 6);
    bump("superrecuper", 4);
  }
  if (agg.anyCapturable && !agg.anyElder) {
    bump("currante", 4);
    bump("lanzador", 3);
  }
  if (agg.ailments.some((a) => /blight|poison|sleep|blast|blood|defens/i.test(a))) {
    bump("inmunizador", 6);
  }

  if (role === "sns") {
    bump("valor", 5);
    bump("refuerzo", 6);
    bump("bateador", 5);
    bump("defensor-a", 4);
    bump("medico-a", 5);
    bump("revitalizador", 4);
    bump("luchador", 3);
    bump("asegurado", 2);
    if (agg.anyCapturable && !agg.anyElder) bump("lanzador", 4);
    if (agg.hard) bump("cazador", 3);
  } else {
    bump("pulidor", 7);
    bump("gloton", 7);
    bump("luchador", 6);
    bump("refuerzo", 3);
    bump("conector", 3);
    bump("bateador", 3);
    bump("asegurado", 3);
    if (agg.hard) bump("valor", 4);
    if (agg.multi) bump("debilitador", 5);
    if (!agg.hard) bump("adrenalina", 2);
  }

  const picked = [...scores.entries()]
    .sort((a, b) => b[1] - a[1] || (byId[b[0]]?.priority || 0) - (byId[a[0]]?.priority || 0))
    .map(([id]) => byId[id])
    .filter(Boolean)
    .slice(0, 3);

  let why = "";
  if (role === "sns") {
    why = agg.hard
      ? "SnS aguanta el frente: seguro + openings."
      : "SnS abre headlocks y sostiene aggro.";
  } else {
    why = agg.hard
      ? "DB prioriza sobreviver y mantener Demon Mode."
      : "DB: stamina, filo y afinidad para el matchup.";
  }

  return { role, picked, why };
}

function recommendDangos(monsters, agg) {
  const players = state.builds?.players || [
    { id: "p1", name: "Cazador 1", weapon: "sns", weapon_label: "Espada y Escudo", color: "#e07020" },
    { id: "p2", name: "Cazador 2", weapon: "db", weapon_label: "Doble Daga", color: "#2ec4b6" },
  ];
  const mission = missionDangoContext(monsters, agg);
  const byRole = {
    sns: scoreDangosForRole("sns", agg),
    db: scoreDangosForRole("db", agg),
  };

  return {
    mission,
    characters: players.map((p) => {
      const role = p.weapon === "db" ? "db" : "sns";
      const pack = byRole[role];
      return {
        ...p,
        role,
        picked: pack.picked,
        why: pack.why,
      };
    }),
  };
}

function renderHuntSession() {
  const monsters = huntMonsters();
  const empty = document.getElementById("empty-hunt");
  const content = document.getElementById("hunt-content");
  const party = document.getElementById("hunt-party");

  party.innerHTML = `
    <div class="party-bar">
      <div class="party-label">Bosses en esta misión</div>
      <div class="party-slots">
        ${
          monsters.length
            ? monsters
                .map(
                  (m) => `
            <button type="button" class="party-chip ${state.focusId === m.id ? "focus" : ""}" data-id="${m.id}">
              <img src="${m.icon}" alt="" width="36" height="36" />
              <span>${monsterName(m)}</span>
              <span class="party-x" data-remove="${m.id}" title="Quitar">×</span>
            </button>`
                )
                .join("")
            : `<span class="party-empty">Todavía no hay ninguno — usá <strong>+ Agregar</strong> en la lista</span>`
        }
      </div>
      <div class="party-actions">
        <span class="party-count">${monsters.length}/${MAX_HUNT}</span>
        ${monsters.length ? `<button type="button" class="chip" id="clear-hunt">Limpiar</button>` : ""}
      </div>
    </div>`;

  party.querySelectorAll(".party-chip").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      if (e.target.closest("[data-remove]")) {
        removeFromHunt(e.target.closest("[data-remove]").dataset.remove);
        return;
      }
      state.focusId = btn.dataset.id;
      renderHuntSession();
    });
  });
  document.getElementById("clear-hunt")?.addEventListener("click", clearHunt);

  if (!monsters.length) {
    empty.classList.remove("hidden");
    content.classList.add("hidden");
    renderDangoPlan(null, null);
    renderChecklist(null);
    renderQuickItems(null);
    return;
  }

  empty.classList.add("hidden");
  content.classList.remove("hidden");

  const agg = aggregateHunt(monsters);
  const focus = monsters.find((m) => m.id === state.focusId) || monsters[0];
  state.focusId = focus.id;
  const dangoRec = recommendDangos(monsters, agg);

  content.innerHTML = `
    <div class="briefing">
      <div class="brief-head">
        <h3>Briefing de misión</h3>
        <p>${monsters.length} objetivo${monsters.length > 1 ? "s" : ""} · pensado para mirar antes de aceptar la quest</p>
      </div>

      <div class="brief-grid">
        <article class="brief-card">
          <h4>Elementos a llevar</h4>
          <div class="weak-grid compact">
            ${
              agg.bestShared.length
                ? agg.bestShared
                    .map(
                      (w) => `
              <div class="weak-cell">
                <div class="el ${elClass(w.element)}">${w.label}</div>
                <div class="bar"><i style="width:${Math.min(100, (w.score / 3) * 100)}%"></i></div>
                <div class="weak-note">DB / SnS</div>
              </div>`
                    )
                    .join("")
                : `<p class="muted">Sin consenso elemental claro · raw OK</p>`
            }
          </div>
          <p class="muted tip-line">DB cambia arma por matchup. SnS puede ir raw o al mejor elemento compartido.</p>
        </article>

        <article class="brief-card">
          <h4>Herramientas</h4>
          <div class="meta-row">
            <span class="badge ${agg.needsShock ? "on" : "off"}">Shock ${agg.needsShock ? "sí" : "no"}</span>
            <span class="badge ${agg.needsPitfall ? "on" : "off"}">Pitfall ${agg.needsPitfall ? "sí" : "no"}</span>
            <span class="badge ${agg.needsFlash ? "on" : "off"}">Flash ${agg.needsFlash ? "sí" : "no"}</span>
            <span class="badge ${agg.anyCapturable ? "on" : "off"}">${agg.anyCapturable ? "Captura posible" : "Solo kill"}</span>
          </div>
          <p class="muted tip-line">${agg.anyElder ? "Hay elder: no captures ese objetivo." : "Captura acelera farm si hay trampa + Tranq x2."}</p>
        </article>

        <article class="brief-card">
          <h4>Ailments / mapa</h4>
          <div class="meta-row">
            ${
              agg.ailments.length
                ? agg.ailments.slice(0, 8).map((a) => `<span class="badge">${a}</span>`).join("")
                : `<span class="badge">Sin ailment fuerte</span>`
            }
          </div>
          <div class="meta-row" style="margin-top:8px">
            ${agg.locales
              .map((id) => state.locales.find((l) => l.id === id)?.name || id)
              .slice(0, 6)
              .map((n) => `<span class="badge">${n}</span>`)
              .join("")}
          </div>
        </article>
      </div>

      ${renderHuntBuilds(recommendBuildsForHunt(monsters, agg))}
    </div>

    <div class="focus-block">
      <div class="focus-tabs">
        ${monsters
          .map(
            (m) =>
              `<button class="chip ${m.id === focus.id ? "active" : ""}" data-focus="${m.id}">${monsterName(m)}</button>`
          )
          .join("")}
      </div>
      ${renderMonsterDetail(focus)}
    </div>
  `;

  content.querySelectorAll("[data-focus]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.focusId = btn.dataset.focus;
      renderHuntSession();
    });
  });
  wireHuntBuildButtons();

  renderDangoPlan(dangoRec, agg);
  renderChecklist(agg);
  renderQuickItems(agg);
}

function renderMonsterDetail(m) {
  const locales = (m.locales || [])
    .map((id) => state.locales.find((l) => l.id === id)?.name || id)
    .join(" · ");
  const weak = (m.weaknesses || [])
    .filter((w) =>
      ["fire", "water", "thunder", "ice", "dragon", "blast", "poison", "paralysis", "sleep"].includes(w.element)
    )
    .sort((a, b) => b.stars - a.stars);

  return `
    <div class="hunt-hero">
      <img src="${m.icon}" alt="${monsterName(m)}" width="160" height="160" />
      <div>
        <h3 id="drawer-title">${monsterName(m)}</h3>
        <p class="muted" style="margin:4px 0 0">${m.name_es && m.name_es !== m.name ? m.name : m.species}</p>
        <div class="meta-row">
          <span class="badge">Amenaza ★${m.threat}</span>
          <span class="badge ${elClass(m.best_element)}">Mejor: ${m.best_element_label}</span>
          ${m.is_elder ? `<span class="badge">Elder · no captura</span>` : `<span class="badge">Capturable</span>`}
        </div>
        <p style="margin:10px 0 0;color:var(--muted)">${locales || "Zona especial / quest"}</p>
      </div>
    </div>

    <h4 class="section-label">Debilidades</h4>
    <div class="weak-grid">
      ${weak
        .map(
          (w) => `
        <div class="weak-cell">
          <div class="el ${elClass(w.element)}">${w.label}</div>
          <div class="bar"><i style="width:${(w.stars / 3) * 100}%"></i></div>
          <div style="margin-top:6px;font-family:var(--font-mono);font-size:12px">${stars(w.stars)}</div>
        </div>`
        )
        .join("")}
    </div>

    <div class="meta-row" style="margin-bottom:12px">
      ${(m.weak_parts || []).map((p) => `<span class="badge">Parte: ${p}</span>`).join("")}
      ${(m.ailments || []).slice(0, 4).map((a) => `<span class="badge">${a}</span>`).join("")}
    </div>

    <div class="duo-split">
      <article class="role-card sns">
        <h4>Espada y Escudo</h4>
        <p><strong>${(m.duo?.sns?.element || m.best_element || "raw").toUpperCase()}</strong> · ${m.duo?.sns?.role || ""}</p>
        <p style="margin-top:8px">${m.duo?.sns?.notes || ""}</p>
      </article>
      <article class="role-card db">
        <h4>Doble Daga</h4>
        <p><strong>${(m.duo?.db?.element || m.best_element || "raw").toUpperCase()}</strong> · ${m.duo?.db?.role || ""}</p>
        <p style="margin-top:8px">${m.duo?.db?.notes || ""}</p>
      </article>
    </div>

    <ul class="tips">
      ${(m.tips || []).map((t) => `<li>${t}</li>`).join("")}
      <li><strong>Trampas:</strong> Shock ${m.traps?.shock ? "sí" : "no"} · Pitfall ${m.traps?.pitfall ? "sí" : "no"} · Flash ${m.traps?.flash ? "sí" : "no"} — ${m.traps?.note || ""}</li>
    </ul>
  `;
}

function renderDangoPlan(rec, agg) {
  const el = document.getElementById("dango-plan");
  if (!rec?.characters?.length) {
    el.innerHTML = `<p class="muted pad">Sumá bosses a la misión para ver dangos por cazador.</p>`;
    return;
  }

  el.innerHTML = `
    <div class="dango-mission">
      <div class="dango-rec-head">
        <strong>Dangos de esta misión</strong>
        <span class="badge">${rec.mission.reasons.join(" · ")}</span>
      </div>
      <p class="dango-mission-title">${rec.mission.title}</p>
      <div class="dango-by-hunter">
        ${rec.characters
          .map(
            (c) => `
          <section class="dango-hunter ${c.role}">
            <header>
              <span class="dot" style="background:${c.color}"></span>
              <div>
                <strong>${c.name}</strong>
                <span>${c.weapon_label}</span>
              </div>
            </header>
            <p class="muted tip-line">${c.why}</p>
            <ol class="dango-slots">
              ${c.picked
                .map(
                  (d, i) => `
                <li>
                  <span class="slot-n">${i + 1}</span>
                  ${d.icon ? `<img class="dango-icon" src="${d.icon}" alt="" width="40" height="40" />` : ""}
                  <div>
                    <strong>${d.name_es || d.name}</strong>
                    <span class="dango-skill">${d.skill_es || d.name || ""}</span>
                    <span>${d.effect}</span>
                  </div>
                </li>`
                )
                .join("")}
            </ol>
          </section>`
          )
          .join("")}
      </div>
      <p class="muted tip-line">${agg?.hard ? "Cada uno come su set en cantina antes de aceptar." : "Misma misión, sets distintos por rol."}</p>
      <button type="button" class="chip teal" id="goto-dangos">Catálogo de dangos</button>
    </div>`;
  document.getElementById("goto-dangos")?.addEventListener("click", () => switchView("dangos"));
}

function dynamicChecklist(agg) {
  const base = [...(state.progression.pre_hunt_checklist || [])];
  const extra = [];
  if (agg?.needsShock || agg?.needsPitfall) {
    extra.push({ id: "tranq-dyn", label: "Tranq Bomb x2+ (si capturás)" });
  }
  if (agg?.needsFlash) extra.push({ id: "flash-dyn", label: "Flash Bomb stack" });
  if (agg?.ailments.some((a) => /poison/i.test(a))) {
    extra.push({ id: "herbal-dyn", label: "Herbal Medicine / Antídoto" });
  }
  if (agg?.ailments.some((a) => /sleep/i.test(a))) {
    extra.push({ id: "energy-dyn", label: "Energy Drink vs sueño" });
  }
  if (agg?.ailments.some((a) => /blight|fire|water|thunder|ice|blast|blood/i.test(a))) {
    extra.push({ id: "null-dyn", label: "Nulberry para blights" });
  }
  if (agg?.locales.some((id) => ["lava-caverns", "sandy-plains"].includes(id))) {
    extra.push({ id: "cool-dyn", label: "Cool Drink / prep de calor" });
  }
  if (agg?.locales.some((id) => ["frost-islands", "citadel"].includes(id))) {
    extra.push({ id: "hot-dyn", label: "Hot Drink / prep de frío" });
  }
  if (agg?.hard) extra.push({ id: "ancient-dyn", label: "Ancient Potion de backup" });
  extra.push({ id: "dango-sns", label: "Cazador 1 (SnS): comer su set de dangos" });
  extra.push({ id: "dango-db", label: "Cazador 2 (DB): comer su set de dangos" });
  extra.push({ id: "spiribird-dyn", label: "Ruta de Spiribirds al entrar" });

  const seen = new Set(base.map((x) => x.id));
  for (const e of extra) {
    if (!seen.has(e.id)) base.push(e);
  }
  return base;
}

function renderChecklist(agg) {
  const saved = JSON.parse(localStorage.getItem(CHECK_KEY) || "{}");
  const el = document.getElementById("checklist");
  const items = dynamicChecklist(agg);
  el.innerHTML = items
    .map((item) => {
      const checked = saved[item.id] ? "checked" : "";
      return `<label><input type="checkbox" data-check="${item.id}" ${checked}/><span>${item.label}</span></label>`;
    })
    .join("");
  el.querySelectorAll("input").forEach((input) => {
    input.addEventListener("change", () => {
      const data = JSON.parse(localStorage.getItem(CHECK_KEY) || "{}");
      data[input.dataset.check] = input.checked;
      localStorage.setItem(CHECK_KEY, JSON.stringify(data));
    });
  });
}

function renderQuickItems(agg) {
  const el = document.getElementById("quick-items");
  let top = [...state.items.consumables.slice(0, 5), ...state.items.tools.slice(0, 4)];
  if (agg?.anyCapturable) {
    top = [
      ...state.items.tools.filter((t) => ["shock", "pitfall", "tranq"].includes(t.id)),
      ...top,
    ];
  }
  const seen = new Set();
  top = top.filter((i) => (seen.has(i.id) ? false : seen.add(i.id)));
  el.innerHTML = top
    .slice(0, 8)
    .map((i) => `<div class="item-mini"><strong>${i.name}</strong><span>${i.tip}</span></div>`)
    .join("");
}

function renderHuntBuilds(rec) {
  if (!rec?.sns && !rec?.db) return "";
  const elemLabel =
    state.meta.elements.find((e) => e.id === rec.primary)?.label || rec.primary || "Raw";

  return `
    <article class="brief-builds">
      <div class="brief-builds-head">
        <h4>Builds para esta misión (MR ${state.loadouts.mr || 70})</h4>
        <button type="button" class="chip teal" id="open-set-tab">Ver equipo / joyas</button>
      </div>
      <div class="brief-builds-grid">
        <div class="build-rec sns">
          <h5>Cazador 1 · SnS</h5>
          <strong>${rec.sns?.name || "SnS MR73"}</strong>
          <p>${rec.sns?.weapon?.name_es || rec.sns?.weapon?.name || ""}</p>
          <p class="muted">${rec.snsSwap || "Raw/poison del set actual sirve para casi todo."}</p>
          <button type="button" class="chip" data-open-loadout="${rec.sns?.id || ""}">Abrir set SnS</button>
        </div>
        <div class="build-rec db">
          <h5>Cazador 2 · DB</h5>
          <strong>${rec.db?.name || "DB MR73"}</strong>
          <p class="el ${elClass(rec.primary)}">Llevar: ${elemLabel}</p>
          <p>${rec.dbWeapon?.name || rec.dbSwap || "Arma del mejor elemento del briefing"}</p>
          <p class="muted">${rec.dbWeapon?.vs ? `Fuerte vs: ${rec.dbWeapon.vs.join(", ")}` : ""}</p>
          <button type="button" class="chip" data-open-loadout="${rec.db?.id || ""}">Abrir set DB</button>
        </div>
      </div>
      ${
        rec.perMonster?.length > 1
          ? `<div class="per-boss-weapons">
              <h5>Arma DB por boss</h5>
              <div class="per-boss-row">
                ${rec.perMonster
                  .map(
                    (row) => `
                  <div class="per-boss-chip">
                    <img src="${row.monster.icon}" alt="" width="28" height="28" />
                    <div>
                      <strong>${monsterName(row.monster)}</strong>
                      <span class="${elClass(row.element)}">${row.element_label} · ${row.db_weapon}</span>
                    </div>
                  </div>`
                  )
                  .join("")}
              </div>
            </div>`
          : ""
      }
    </article>`;
}

function wireHuntBuildButtons() {
  document.getElementById("open-set-tab")?.addEventListener("click", () => switchView("set"));
  document.querySelectorAll("[data-open-loadout]").forEach((btn) => {
    btn.addEventListener("click", () => {
      if (btn.dataset.openLoadout) state.activeLoadoutId = btn.dataset.openLoadout;
      renderSetView();
      switchView("set");
    });
  });
}


const SKILL_ES = {
  "Attack Boost": "Ataque",
  "Weakness Exploit": "Punto débil",
  "Critical Boost": "Pot. crítico",
  "Critical Eye": "Ojo crítico",
  "Critical Element": "Elem. crítico",
  "Protective Polish": "Barniz protector",
  "Speed Sharpening": "Afilado rápido",
  "Wirebug Whisperer": "Domacordópteros",
  "Flinch Free": "Antiderribo",
  "Shockproof": "Antichoque",
  "Offensive Guard": "Bloqueo agresivo",
  "Guard": "Guardia",
  "Handicraft": "Artesanía",
  "Burst": "Ráfaga",
  "Constitution": "Constitución",
  "Element Attack": "Ataque elem.",
  "Windproof": "Antiviento",
  "Defense Boost": "Defensa",
  "Latent Power": "Poder latente",
  "Blight Resistance": "Res. plaga",
  "Evade Window": "Intervalo evasivo",
  "Agitator": "Instigador",
  "Embolden": "Envalentonar",
  "Foray": "Incursión",
  "Resentment": "Resentimiento",
  "Dereliction": "Abandono",
  "Stun Resistance": "Antiaturdimiento",
  "Grinder (S)": "Afilado (P)",
  "Master's Touch": "Toque maestro",
};

function skillChip(s) {
  const raw = String(s);
  const m = raw.match(/^(.*?)(?:\s+(\d+(?:\s*[–-]\s*\d+)?(?:\+)?|\([^)]+\)))?$/);
  const name = (m?.[1] || raw).trim();
  const lvl = (m?.[2] || "").trim();
  const es = SKILL_ES[name] || name;
  return `<span class="skill-chip" title="${raw}"><em>${es}</em>${lvl ? `<b>${lvl}</b>` : ""}</span>`;
}


const SLOT_LABELS = {
  weapon: "Arma",
  head: "Cabeza",
  chest: "Pechera",
  arms: "Brazos",
  waist: "Cintura",
  legs: "Piernas",
  charm: "Talismán",
};

const SLOT_GLYPHS = {
  weapon: "⚔",
  head: "◉",
  chest: "▣",
  arms: "☰",
  waist: "◇",
  legs: "▽",
  charm: "✦",
};

function parseSlotLevels(piece, plan) {
  if (plan?.slot_levels?.length) return plan.slot_levels;
  const raw = String(piece?.slots || "");
  return [...raw.matchAll(/\d+/g)].map((m) => Number(m[0])).filter((n) => n > 0);
}

function normalizeJewelFills(plan) {
  const fills = plan?.fill || [];
  return fills.map((f, i) => {
    if (typeof f === "string") {
      const m = f.match(/(\d+)\s*$/);
      return { jewel: f, skill: "", slot: m ? Number(m[1]) : plan?.slot_levels?.[i] || 1 };
    }
    return {
      jewel: f.jewel || f.name || "Joya",
      skill: f.skill || "",
      slot: f.slot || plan?.slot_levels?.[i] || 1,
    };
  });
}

function renderDecoDiamonds(levels) {
  if (!levels.length) return `<span class="deco-empty">Sin slots</span>`;
  return levels
    .map(
      (lv) =>
        `<span class="deco-diamond lv-${lv}" title="Slot nivel ${lv}" aria-label="Slot ${lv}">
          <span class="deco-diamond-inner">${lv}</span>
        </span>`
    )
    .join("");
}

function renderJewelSlots(piece, plan) {
  const levels = parseSlotLevels(piece, plan);
  const fills = normalizeJewelFills(plan);
  if (!levels.length && piece?.slot === "charm") {
    return `<div class="jewel-slots charm-ideal">
      <p class="jewel-slot-row"><span class="jewel-slot-tag">Ideal</span><strong>${piece.ideal || "Talismán WEX / Attack"}</strong></p>
    </div>`;
  }
  if (!levels.length) return "";

  return `<div class="jewel-slots" aria-label="Joyas de esta parte">
    ${levels
      .map((lv, i) => {
        const gem = fills[i];
        return `<div class="jewel-slot-row">
          <span class="deco-diamond lv-${lv}" title="Slot ${lv}"><span class="deco-diamond-inner">${lv}</span></span>
          ${
            gem
              ? `<div class="jewel-slot-info">
                  <strong>${gem.jewel}</strong>
                  ${gem.skill ? `<span class="muted">${gem.skill}</span>` : ""}
                </div>`
              : `<div class="jewel-slot-info vacant"><strong>Vacío</strong><span class="muted">Slot ${lv} libre</span></div>`
          }
        </div>`;
      })
      .join("")}
    ${
      fills.length > levels.length
        ? fills
            .slice(levels.length)
            .map(
              (gem) => `<div class="jewel-slot-row overflow">
                <span class="jewel-slot-tag">Alt</span>
                <div class="jewel-slot-info"><strong>${gem.jewel}</strong>${gem.skill ? `<span class="muted">${gem.skill}</span>` : ""}</div>
              </div>`
            )
            .join("")
        : ""
    }
  </div>`;
}

function renderEquipPiece(L, p) {
  const plan = (L.jewel_plan || []).find((j) => j.piece === p.slot);
  const levels = parseSlotLevels(p, plan);
  const rango = p.rango || (p.rarity ? `R${p.rarity}` : "—");
  const color = p.color || "#9a8b78";
  const colorLabel = p.color_label || "Color forja";
  const slotName = p.label || SLOT_LABELS[p.slot] || p.slot;
  const skills = p.armor_skills || p.skills_on_weapon || [];

  return `
    <article class="equip-row" id="${L.id}-${p.slot}" style="--armor:${color}">
      <div class="equip-slot-icon" aria-hidden="true">
        <span>${SLOT_GLYPHS[p.slot] || "◆"}</span>
        <em>${slotName}</em>
      </div>
      <div class="equip-main">
        <div class="equip-title-row">
          <div>
            <p class="equip-slot-label">${slotName}</p>
            <h4>${p.name_es || p.name}</h4>
          </div>
          <div class="equip-find" title="Color y rango para ubicarla en la forja">
            <span class="tag-rango">${rango}</span>
            <span class="tag-color">
              <i style="background:${color}"></i>${colorLabel}
            </span>
          </div>
        </div>
        <div class="equip-slots-line">
          <span class="equip-slots-label">Slots</span>
          <div class="deco-row">${renderDecoDiamonds(levels)}</div>
          ${p.slots ? `<span class="equip-slots-code">${p.slots}</span>` : ""}
        </div>
        ${
          skills.length
            ? `<div class="equip-skills">${skills.map((s) => `<span class="badge">${s}</span>`).join("")}</div>`
            : ""
        }
        ${renderJewelSlots(p, plan)}
        ${
          p.how_to_find
            ? `<p class="equip-howto"><strong>Cómo encontrarla:</strong> ${p.how_to_find}</p>`
            : ""
        }
        ${
          (p.alts || []).length
            ? `<ul class="equip-alts">${p.alts
                .map((a) => `<li><strong>${a.name_es || a.name}</strong> — ${a.when || ""}</li>`)
                .join("")}</ul>`
            : ""
        }
        <p class="equip-farm">${p.source || ""}${(p.farm || []).length ? ` · ${(p.farm || []).slice(0, 2).join(", ")}` : ""}</p>
      </div>
    </article>`;
}

function renderLoadoutColumn(L) {
  if (!L) return "";
  const parts = [L.weapon, ...(L.pieces || []), L.charm].filter(Boolean);
  const accent = L.weapon_type === "db" ? "db" : "sns";
  const skills = L.final_skills || [];
  const switches = L.switch_skills || [];

  return `
    <article class="equip-board panel ${accent}">
      <header class="equip-board-head">
        <div class="equip-board-title">
          <p class="equip-kicker">Cambiar equipo · ${L.weapon_label} · ${L.tier}</p>
          <h3>${L.name}</h3>
          <p class="muted tight">${L.playstyle}</p>
        </div>
        <div class="equip-skill-strip" aria-label="Habilidades del set">
          <span class="strip-label">Skills</span>
          <div class="skill-chip-row">${skills.map(skillChip).join("")}</div>
        </div>
        ${
          switches.length
            ? `<div class="equip-switch-strip">
                <span class="strip-label">Switch</span>
                <div class="switch-chip-row">${switches.map((s) => `<span class="switch-chip">${s}</span>`).join("")}</div>
              </div>`
            : ""
        }
      </header>

      <div class="equip-list">
        ${parts.map((p) => renderEquipPiece(L, p)).join("")}
      </div>

      ${
        L.weapons_by_element
          ? `<div class="elem-swap-bar">
              <span class="strip-label">Arma por elemento</span>
              <div class="elem-swap-rows">
                ${L.weapons_by_element
                  .map(
                    (w) => `
                  <div class="elem-swap-row">
                    <span class="el ${elClass(w.element)}">${w.label}</span>
                    <strong>${w.name_es || w.name}</strong>
                    <em>vs ${(w.vs || []).slice(0, 2).join(", ")}</em>
                  </div>`
                  )
                  .join("")}
              </div>
            </div>`
          : ""
      }
    </article>`;
}

function renderSetView() {
  const toolbar = document.getElementById("set-toolbar");
  const map = document.getElementById("set-map");
  const details = document.getElementById("set-details");
  if (!toolbar || !map || !details) return;

  const loadouts = state.loadouts.loadouts || [];
  if (!loadouts.length) {
    toolbar.innerHTML = `<p class="muted">No hay loadouts MR73 cargados.</p>`;
    map.innerHTML = "";
    details.innerHTML = "";
    return;
  }

  const sns = loadouts.find((l) => l.weapon_type === "sns");
  const db = loadouts.find((l) => l.weapon_type === "db");

  toolbar.innerHTML = `
    <div class="set-toolbar-inner">
      <div>
        <p class="brand-kicker" style="margin:0">MR ${state.loadouts.mr} · menú de equipo</p>
        <h2>${state.loadouts.title}</h2>
        <p class="muted">Como en Rise: partes en orden · joyas por slot · color + rango para ubicarlas en la forja</p>
      </div>
    </div>`;

  map.innerHTML = `
    <div class="set-dual-grid">
      ${renderLoadoutColumn(sns)}
      ${renderLoadoutColumn(db)}
    </div>`;

  details.innerHTML = `
    <p class="set-duo-line muted">SnS: Flor nocturna+ (Phecda = Nargacuga Lunar). DB: misma armadura, cambia el arma. Antichoque + Antiderribo en los dos.</p>`;
}

function renderDangosView() {
  const presets = document.getElementById("dangos-presets");
  const grid = document.getElementById("dangos-grid");
  const by = Object.fromEntries((state.dangos.catalog || []).map((d) => [d.id, d]));

  presets.innerHTML = `
    <div class="panel-head"><h2>Referencias de cantina</h2><p>Los dangos reales salen en <strong>Misión</strong> al sumar bosses · 1 set por cazador</p></div>
    <div class="preset-list">
      ${(state.dangos.presets || [])
        .map((p) => {
          const slots = (p.slots || []).map((id) => by[id]).filter(Boolean);
          return `
          <article class="preset-card">
            <h3>${p.name}</h3>
            <p>${p.when}</p>
            <ol>${slots.map((d) => `<li><strong>${d.name_es || d.name}</strong> — ${d.effect}</li>`).join("")}</ol>
            <button type="button" class="chip active" data-apply-preset="${p.id}">Recalcular desde la misión</button>
          </article>`;
        })
        .join("")}
    </div>`;

  presets.querySelectorAll("[data-apply-preset]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const monsters = huntMonsters();
      if (!monsters.length) {
        flashToast("Primero sumá bosses a la misión");
        switchView("ready");
        return;
      }
      const agg = aggregateHunt(monsters);
      renderDangoPlan(recommendDangos(monsters, agg), agg);
      switchView("ready");
      flashToast("Dangos recalculados por misión y por cazador");
    });
  });

  grid.innerHTML = (state.dangos.catalog || [])
    .slice()
    .sort((a, b) => (a.name_es || a.name || "").localeCompare(b.name_es || b.name || "", "es"))
    .map(
      (d) => `
      <article class="dango-card">
        <div class="dango-card-top">
          ${d.icon ? `<img class="dango-icon lg" src="${d.icon}" alt="${d.name_es || ""}" width="56" height="56" />` : ""}
          <div>
            <h3>${d.name_es || d.name}</h3>
            <p class="dango-skill">${d.skill_es || ""}</p>
          </div>
        </div>
        <p>${d.effect}</p>
        <div class="meta-row">${(d.tags || []).map((t) => `<span class="badge">${t}</span>`).join("")}</div>
      </article>`
    )
    .join("");
}

function renderElementFilters() {
  const wrap = document.getElementById("element-filters");
  const elems = [
    { id: "all", label: "Todos" },
    ...state.meta.elements.filter((e) => ["fire", "water", "thunder", "ice", "dragon"].includes(e.id)),
  ];
  wrap.innerHTML = elems
    .map(
      (e) =>
        `<button class="chip teal ${state.atlasElement === e.id ? "active" : ""}" data-el="${e.id}">${e.label}</button>`
    )
    .join("");
  wrap.querySelectorAll(".chip").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.atlasElement = btn.dataset.el;
      renderElementFilters();
      renderAtlas();
    });
  });

  const threat = document.getElementById("threat-filters");
  const opts = [
    ["all", "Cualquier ★"],
    ["low", "★1-4"],
    ["mid", "★5-7"],
    ["high", "★8-10"],
  ];
  threat.innerHTML = opts
    .map(
      ([id, label]) =>
        `<button class="chip ${state.atlasThreat === id ? "active" : ""}" data-th="${id}">${label}</button>`
    )
    .join("");
  threat.querySelectorAll(".chip").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.atlasThreat = btn.dataset.th;
      renderElementFilters();
      renderAtlas();
    });
  });
}

function renderAtlas() {
  let list = [...state.monsters];
  if (state.atlasElement !== "all") {
    list = list.filter((m) => m.best_element === state.atlasElement);
  }
  if (state.atlasThreat === "low") list = list.filter((m) => m.threat <= 4);
  if (state.atlasThreat === "mid") list = list.filter((m) => m.threat >= 5 && m.threat <= 7);
  if (state.atlasThreat === "high") list = list.filter((m) => m.threat >= 8);
  list.sort((a, b) => b.threat - a.threat || monsterName(a).localeCompare(monsterName(b), "es"));

  const el = document.getElementById("atlas-grid");
  el.innerHTML = list
    .map(
      (m) => `
      <button class="atlas-card" data-id="${m.id}">
        <img src="${m.icon}" alt="${monsterName(m)}" loading="lazy" width="96" height="96" />
        <strong>${monsterName(m)}</strong>
        <span>★${m.threat} · ${m.best_element_label}</span>
      </button>`
    )
    .join("");
  el.querySelectorAll(".atlas-card").forEach((btn) => {
    btn.addEventListener("click", () => openDrawer(btn.dataset.id));
  });
}

function renderBuilds() {
  const sns = document.getElementById("build-sns");
  const db = document.getElementById("build-db");
  sns.innerHTML = buildColumn("sns", "Espada y Escudo", state.builds.sns, false);
  db.innerHTML = buildColumn("db", "Doble Daga", state.builds.db, true);

  const strip = document.getElementById("skills-strip");
  strip.innerHTML = `
    <h3>Skills compartidas (dúo)</h3>
    <div class="skill-grid">
      ${state.builds.shared_priority_skills
        .map((s) => `<article><strong>${s.name}</strong><span>${s.why}</span></article>`)
        .join("")}
    </div>
    <p style="margin:12px 0 0;color:var(--muted)"><strong>Decoraciones a farmear:</strong> ${state.builds.decorations_farm.join(" · ")}</p>
  `;
}

function buildColumn(key, title, data, isDb) {
  const cards = (data.progression || [])
    .map((b) => {
      const loadout = b.loadout_by_element
        ? `<div class="elem-map">${Object.entries(b.loadout_by_element)
            .map(([k, v]) => `<div><strong>${k}</strong><span>${v}</span></div>`)
            .join("")}</div>`
        : "";
      return `
        <article class="build-card ${isDb ? "db" : ""}">
          <div class="tier">${b.tier}</div>
          <h3>${b.name}</h3>
          <p><strong>Arma:</strong> ${b.weapon}</p>
          <p style="color:var(--muted)">${b.why}</p>
          <ul>${(b.skills || []).slice(0, 8).map((s) => `<li>${s}</li>`).join("")}</ul>
          <ul>${(b.switch_skills || []).map((s) => `<li>Switch: ${s}</li>`).join("")}</ul>
          ${loadout}
        </article>`;
    })
    .join("");
  return `
    <div class="build-hero ${isDb ? "db" : ""}">
      <h2>${title}</h2>
      <p>${data.current_focus}</p>
    </div>
    ${cards}`;
}

function renderZones() {
  const el = document.getElementById("zones-grid");
  el.innerHTML = state.locales
    .map(
      (z) => `
      <button class="zone-card" data-id="${z.id}">
        <h3>${z.name}</h3>
        <p>${z.biome} · ${z.name_en}</p>
        <p style="margin-top:8px">${z.notes}</p>
      </button>`
    )
    .join("");
  el.querySelectorAll(".zone-card").forEach((btn) => {
    btn.addEventListener("click", () => showZone(btn.dataset.id));
  });
}

function showZone(id) {
  const z = state.locales.find((x) => x.id === id);
  if (!z) return;
  const mons = state.monsters.filter((m) => (m.locales || []).includes(id));
  const detail = document.getElementById("zone-detail");
  detail.classList.remove("hidden");
  detail.innerHTML = `
    <h2 style="margin:0;font-family:var(--font-display)">${z.name}</h2>
    <p style="color:var(--muted)">${z.notes}</p>
    <div class="meta-row" style="margin-top:10px">
      ${(z.camps || []).map((c) => `<span class="badge">${c}</span>`).join("")}
    </div>
    <div class="meta-row" style="margin-top:8px">
      ${(z.hazards || []).map((h) => `<span class="badge">${h}</span>`).join("")}
      ${(z.endemic || []).map((e) => `<span class="badge">${e}</span>`).join("")}
    </div>
    <h3 style="margin:16px 0 0;font-family:var(--font-display)">Monstruos aquí (${mons.length})</h3>
    <div class="monster-mini-grid">
      ${mons
        .map(
          (m) => `
        <button class="monster-mini" data-id="${m.id}">
          <img src="${m.icon}" alt="${monsterName(m)}" loading="lazy" />
          <span>${monsterName(m)}</span>
        </button>`
        )
        .join("")}
    </div>`;
  detail.querySelectorAll(".monster-mini").forEach((btn) => {
    btn.addEventListener("click", () => {
      addToHunt(btn.dataset.id);
      switchView("ready");
    });
  });
  detail.scrollIntoView({ behavior: "smooth", block: "start" });
}

function renderRuta() {
  const p = state.progression;
  document.getElementById("ruta-hero").innerHTML = `
    <h2>${p.title}</h2>
    <p>Estás en <strong>MR ${p.current_mr}</strong> con tope <strong>MR ${p.current_cap}</strong>.
    Ahora: Urgent Valstrax (DB hielo) para abrir MR100. Sets actuales en la pestaña <strong>Set</strong>.</p>
  `;
  document.getElementById("milestones").innerHTML = p.milestones
    .map(
      (m) => `
      <li class="${m.status}">
        <div class="mr">MR${m.mr}</div>
        <div>
          <h3>${m.title}</h3>
          <ul>${(m.tasks || []).map((t) => `<li>${t}</li>`).join("")}</ul>
        </div>
      </li>`
    )
    .join("");
  document.getElementById("duo-roles").innerHTML = `
    <div class="role-card sns"><h4>SnS</h4><p>${p.duo_roles.sns}</p></div>
    <div class="role-card db"><h4>DB</h4><p>${p.duo_roles.db}</p></div>
  `;
}

function wireNav() {
  document.querySelectorAll(".dock-btn").forEach((btn) => {
    btn.addEventListener("click", () => switchView(btn.dataset.view));
  });
}

function switchView(id) {
  document.querySelectorAll(".view").forEach((v) => v.classList.remove("active"));
  document.querySelectorAll(".dock-btn").forEach((b) => b.classList.remove("active"));
  document.getElementById(`view-${id}`)?.classList.add("active");
  document.querySelector(`.dock-btn[data-view="${id}"]`)?.classList.add("active");
}

function wireSearch() {
  const input = document.getElementById("global-search");
  let timer;
  input.addEventListener("input", () => {
    clearTimeout(timer);
    timer = setTimeout(() => {
      const q = input.value.trim().toLowerCase();
      if (q.length < 2) return;
      const hit = state.monsters.find((m) => {
        const blob = [m.name, m.name_es, m.species, m.best_element_label, ...(m.aliases || [])]
          .filter(Boolean)
          .join(" ")
          .toLowerCase();
        return blob.includes(q);
      });
      if (hit) {
        state.priorityFilter = "all";
        renderPriorityChips();
        addToHunt(hit.id);
        switchView("ready");
        renderMonsterRail();
        return;
      }
      const dango = (state.dangos.catalog || []).find((d) =>
        `${d.name} ${d.name_es} ${d.effect}`.toLowerCase().includes(q)
      );
      if (dango) switchView("dangos");
    }, 160);
  });
}

function wireDrawer() {
  document.getElementById("drawer-close").addEventListener("click", closeDrawer);
  document.getElementById("backdrop").addEventListener("click", closeDrawer);
}

function openDrawer(id) {
  const m = state.monsters.find((x) => x.id === id);
  if (!m) return;
  const body = document.getElementById("drawer-body");
  body.innerHTML = renderMonsterDetail(m);
  body.insertAdjacentHTML(
    "beforeend",
    `<p style="margin-top:16px"><button class="dock-btn active" id="use-hunt" style="position:static;transform:none">Sumar a la misión</button></p>`
  );
  document.getElementById("use-hunt").addEventListener("click", () => {
    addToHunt(id);
    closeDrawer();
    switchView("ready");
  });
  document.getElementById("monster-drawer").classList.remove("hidden");
  document.getElementById("backdrop").classList.remove("hidden");
}

function closeDrawer() {
  document.getElementById("monster-drawer").classList.add("hidden");
  document.getElementById("backdrop").classList.add("hidden");
}

boot().catch((err) => {
  console.error(err);
  document.getElementById("app").innerHTML = `<div class="panel" style="padding:24px"><h2>No se pudo cargar Huntboard</h2><p>${err}</p></div>`;
});
