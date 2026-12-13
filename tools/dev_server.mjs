#!/usr/bin/env node
/** Fallback static+API server while Rust toolchain finishes installing. */
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "..");
const PORT = 7878;

const data = {
  monsters: JSON.parse(fs.readFileSync(path.join(ROOT, "data/monsters.json"), "utf8")),
  locales: JSON.parse(fs.readFileSync(path.join(ROOT, "data/locales.json"), "utf8")),
  builds: JSON.parse(fs.readFileSync(path.join(ROOT, "data/builds.json"), "utf8")),
  progression: JSON.parse(fs.readFileSync(path.join(ROOT, "data/progression.json"), "utf8")),
  items: JSON.parse(fs.readFileSync(path.join(ROOT, "data/items.json"), "utf8")),
  dangos: JSON.parse(fs.readFileSync(path.join(ROOT, "data/dangos.json"), "utf8")),
  loadouts: JSON.parse(fs.readFileSync(path.join(ROOT, "data/loadouts.json"), "utf8")),
  meta: JSON.parse(fs.readFileSync(path.join(ROOT, "data/meta.json"), "utf8")),
};

const mime = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".png": "image/png",
  ".svg": "image/svg+xml",
  ".ico": "image/x-icon",
};

function sendJson(res, value, status = 200) {
  const body = JSON.stringify(value);
  res.writeHead(status, {
    "Content-Type": "application/json; charset=utf-8",
    "Access-Control-Allow-Origin": "*",
  });
  res.end(body);
}

function sendFile(res, filePath) {
  if (!fs.existsSync(filePath) || !fs.statSync(filePath).isFile()) {
    res.writeHead(404).end("not found");
    return;
  }
  const ext = path.extname(filePath).toLowerCase();
  res.writeHead(200, { "Content-Type": mime[ext] || "application/octet-stream" });
  fs.createReadStream(filePath).pipe(res);
}

const server = http.createServer((req, res) => {
  const url = new URL(req.url || "/", `http://${req.headers.host}`);
  const p = url.pathname;

  if (p === "/api/health") return res.end("ok");
  if (p === "/api/meta") return sendJson(res, data.meta);
  if (p === "/api/monsters") return sendJson(res, data.monsters);
  if (p === "/api/locales") return sendJson(res, data.locales);
  if (p === "/api/builds") return sendJson(res, data.builds);
  if (p === "/api/progression") return sendJson(res, data.progression);
  if (p === "/api/items") return sendJson(res, data.items);
  if (p === "/api/dangos") return sendJson(res, data.dangos);
  if (p === "/api/loadouts") return sendJson(res, data.loadouts);
  if (p.startsWith("/api/monsters/")) {
    const id = decodeURIComponent(p.slice("/api/monsters/".length));
    const m = data.monsters.find((x) => x.id === id);
    return m ? sendJson(res, m) : sendJson(res, { error: "not found" }, 404);
  }
  if (p === "/api/search") {
    const q = (url.searchParams.get("q") || "").toLowerCase();
    const monsters = data.monsters
      .filter((m) => {
        const blob = [m.name, m.name_es, m.species, m.best_element, m.best_element_label, ...(m.aliases || [])]
          .filter(Boolean)
          .join(" ")
          .toLowerCase();
        return blob.includes(q);
      })
      .slice(0, 24);
    const locales = data.locales.filter(
      (l) => l.name.toLowerCase().includes(q) || (l.name_en || "").toLowerCase().includes(q)
    );
    const dangos = (data.dangos.catalog || [])
      .filter((d) => `${d.name} ${d.name_es} ${d.effect}`.toLowerCase().includes(q))
      .slice(0, 12);
    return sendJson(res, { monsters, locales, dangos });
  }

  if (p === "/" || p === "/index.html") return sendFile(res, path.join(ROOT, "static/index.html"));
  if (p.startsWith("/css/")) return sendFile(res, path.join(ROOT, "static", p));
  if (p.startsWith("/js/")) return sendFile(res, path.join(ROOT, "static", p));
  if (p.startsWith("/img/")) return sendFile(res, path.join(ROOT, "static", p));
  if (p.startsWith("/data/")) return sendFile(res, path.join(ROOT, "static", p));

  res.writeHead(404).end("not found");
});

server.listen(PORT, "127.0.0.1", () => {
  console.log(`Huntboard (node fallback) http://127.0.0.1:${PORT}`);
});
