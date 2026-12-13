use axum::{
    extract::{Path, State},
    http::StatusCode,
    response::{Html, IntoResponse},
    routing::get,
    Json, Router,
};
use serde_json::Value;
use std::{net::SocketAddr, sync::Arc};
use tower_http::{cors::CorsLayer, services::ServeDir, trace::TraceLayer};
use tracing_subscriber::EnvFilter;

#[derive(Clone)]
struct AppState {
    monsters: Value,
    locales: Value,
    builds: Value,
    progression: Value,
    items: Value,
    dangos: Value,
    loadouts: Value,
    meta: Value,
}

fn load_json(path: &str) -> anyhow::Result<Value> {
    let raw = std::fs::read_to_string(path)?;
    Ok(serde_json::from_str(&raw)?)
}

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    tracing_subscriber::fmt()
        .with_env_filter(EnvFilter::try_from_default_env().unwrap_or_else(|_| "info".into()))
        .init();

    let state = AppState {
        monsters: load_json("data/monsters.json")?,
        locales: load_json("data/locales.json")?,
        builds: load_json("data/builds.json")?,
        progression: load_json("data/progression.json")?,
        items: load_json("data/items.json")?,
        dangos: load_json("data/dangos.json")?,
        loadouts: load_json("data/loadouts.json")?,
        meta: load_json("data/meta.json")?,
    };

    let api = Router::new()
        .route("/api/health", get(|| async { "ok" }))
        .route("/api/meta", get(get_meta))
        .route("/api/monsters", get(get_monsters))
        .route("/api/monsters/{id}", get(get_monster))
        .route("/api/locales", get(get_locales))
        .route("/api/builds", get(get_builds))
        .route("/api/progression", get(get_progression))
        .route("/api/items", get(get_items))
        .route("/api/dangos", get(get_dangos))
        .route("/api/loadouts", get(get_loadouts))
        .route("/api/search", get(search_all))
        .with_state(Arc::new(state));

    let app = Router::new()
        .merge(api)
        .route("/", get(index))
        .nest_service("/img", ServeDir::new("static/img"))
        .nest_service("/css", ServeDir::new("static/css"))
        .nest_service("/js", ServeDir::new("static/js"))
        .nest_service("/data", ServeDir::new("static/data"))
        .layer(CorsLayer::permissive())
        .layer(TraceLayer::new_for_http());

    let addr = SocketAddr::from(([127, 0, 0, 1], 7878));
    tracing::info!("Huntboard Rise en http://{addr}");
    let listener = tokio::net::TcpListener::bind(addr).await?;
    axum::serve(listener, app).await?;
    Ok(())
}

async fn index() -> impl IntoResponse {
    match std::fs::read_to_string("static/index.html") {
        Ok(html) => Html(html).into_response(),
        Err(_) => (StatusCode::NOT_FOUND, "index.html no encontrado").into_response(),
    }
}

async fn get_meta(State(state): State<Arc<AppState>>) -> Json<Value> {
    Json(state.meta.clone())
}

async fn get_monsters(State(state): State<Arc<AppState>>) -> Json<Value> {
    Json(state.monsters.clone())
}

async fn get_monster(
    State(state): State<Arc<AppState>>,
    Path(id): Path<String>,
) -> impl IntoResponse {
    let Some(list) = state.monsters.as_array() else {
        return StatusCode::INTERNAL_SERVER_ERROR.into_response();
    };
    match list.iter().find(|m| m["id"] == id) {
        Some(m) => Json(m.clone()).into_response(),
        None => StatusCode::NOT_FOUND.into_response(),
    }
}

async fn get_locales(State(state): State<Arc<AppState>>) -> Json<Value> {
    Json(state.locales.clone())
}

async fn get_builds(State(state): State<Arc<AppState>>) -> Json<Value> {
    Json(state.builds.clone())
}

async fn get_progression(State(state): State<Arc<AppState>>) -> Json<Value> {
    Json(state.progression.clone())
}

async fn get_items(State(state): State<Arc<AppState>>) -> Json<Value> {
    Json(state.items.clone())
}

async fn get_dangos(State(state): State<Arc<AppState>>) -> Json<Value> {
    Json(state.dangos.clone())
}

async fn get_loadouts(State(state): State<Arc<AppState>>) -> Json<Value> {
    Json(state.loadouts.clone())
}

fn monster_matches(m: &Value, q: &str) -> bool {
    let fields = [
        m["name"].as_str().unwrap_or(""),
        m["name_es"].as_str().unwrap_or(""),
        m["species"].as_str().unwrap_or(""),
        m["best_element"].as_str().unwrap_or(""),
        m["best_element_label"].as_str().unwrap_or(""),
    ];
    if fields.iter().any(|f| f.to_lowercase().contains(q)) {
        return true;
    }
    m["aliases"]
        .as_array()
        .map(|arr| {
            arr.iter()
                .any(|a| a.as_str().unwrap_or("").to_lowercase().contains(q))
        })
        .unwrap_or(false)
}

async fn search_all(
    State(state): State<Arc<AppState>>,
    axum::extract::Query(params): axum::extract::Query<std::collections::HashMap<String, String>>,
) -> Json<Value> {
    let q = params
        .get("q")
        .map(|s| s.to_lowercase())
        .unwrap_or_default();
    if q.is_empty() {
        return Json(serde_json::json!({ "monsters": [], "locales": [], "dangos": [] }));
    }
    let monsters = state
        .monsters
        .as_array()
        .cloned()
        .unwrap_or_default()
        .into_iter()
        .filter(|m| monster_matches(m, &q))
        .take(24)
        .collect::<Vec<_>>();
    let locales = state
        .locales
        .as_array()
        .cloned()
        .unwrap_or_default()
        .into_iter()
        .filter(|l| {
            l["name"]
                .as_str()
                .unwrap_or("")
                .to_lowercase()
                .contains(&q)
                || l["name_en"]
                    .as_str()
                    .unwrap_or("")
                    .to_lowercase()
                    .contains(&q)
        })
        .collect::<Vec<_>>();
    let dangos = state.dangos["catalog"]
        .as_array()
        .cloned()
        .unwrap_or_default()
        .into_iter()
        .filter(|d| {
            d["name"].as_str().unwrap_or("").to_lowercase().contains(&q)
                || d["name_es"].as_str().unwrap_or("").to_lowercase().contains(&q)
                || d["effect"].as_str().unwrap_or("").to_lowercase().contains(&q)
        })
        .take(12)
        .collect::<Vec<_>>();
    Json(serde_json::json!({ "monsters": monsters, "locales": locales, "dangos": dangos }))
}
