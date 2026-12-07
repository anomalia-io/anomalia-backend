# Documentación de Anomalía

Referencia técnica del backend FastAPI, los workers, la base PostgreSQL y la integración con el
stack de observabilidad. Para los procedimientos paso a paso, usá la guía operativa; para ver el
flujo completo en pantalla, la galería de videos.

## Accesos rápidos

- [Portada del sitio](https://anomalia-io.github.io/anomalia-backend/)
- [Guía operativa](https://anomalia-io.github.io/anomalia-backend/guides/index.html)
- [Videos de demostración](https://anomalia-io.github.io/anomalia-backend/guides/videos.html)
- [Repositorio](https://github.com/anomalia-io/anomalia-backend)

## Referencia técnica

| Documento | Contenido |
|---|---|
| [API backend](api-reference.md) | Routers, autenticación, proxies de consolas y contratos principales. |
| [Arquitectura general](architecture/overview.md) | Componentes, flujo de jobs, Parses y observabilidad. |
| [Tenants internos](architecture/internal-tenants.md) | Dominios de control interno y reglas canónicas. |
| [Pipeline AIOps y asistente](aiops-and-chat.md) | Proveedores de IA, contexto, restricciones y chat. |
| [Procesamiento de alertas](aiops/alert-processing.md) | Webhook de Alertmanager, análisis y distribución multicanal. |
| [Videos de demostración](demo-videos.md) | Catálogo de las 11 demos con duración y guía relacionada. |

## Publicación

Este sitio se genera desde `main` con MkDocs Material y se publica en GitHub Pages. Las guías HTML
de `frontend/guides/` se copian tal cual y los videos se sirven desde `/assets/videos/`.
