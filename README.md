# Huntboard Rise

Companion web para dúo SnS + Dual Blades en *Monster Hunter Rise: Sunbreak* (MR 70).

## Uso local

```bash
cargo run --release
```

Abrí http://127.0.0.1:7878

Fallback sin Rust:

```bash
node tools/dev_server.mjs
```

## Editar

- Datos: `data/*.json` (copiá a `static/data/` si publicás estático)
- UI: `static/`
- Builds MR70: `data/loadouts.json`
- Dangos: `data/dangos.json`

Tras cambiar JSON de datos:

```bash
copy data\*.json static\data\
```

## Publicación

GitHub Pages despliega la carpeta `static/` en cada push a `main`.
