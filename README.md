# anomalia-backend

API y workers del backend de **Anomalia**, la plataforma multitenant de observabilidad con AIOps.

Incluye la **consola web** (JavaScript Vanilla) servida por el propio backend, con el mount
estático `/guides` para las guías operativas HTML.

## 👤 Para Usuario Final (probar el backend)

No necesitas clonar este repo ni correr el backend a mano: el stack completo se despliega desde
[`anomalia-infra`](https://github.com/anomalia-io/anomalia-infra) con Ansible. Esa es la forma
soportada para producción; allí se gestionan Nginx, TLS, firewall, PostgreSQL, vmagent y el resto
del ecosistema.

## Documentación publicada

La documentación navegable está publicada en GitHub Pages:

- [Portada](https://anomalia-io.github.io/anomalia-backend/)
- [Guía operativa](https://anomalia-io.github.io/anomalia-backend/guides/)
- [Referencia técnica](https://anomalia-io.github.io/anomalia-backend/reference/)
- [Videos de demostración](https://anomalia-io.github.io/anomalia-backend/guides/videos.html)

## 🎬 Videos de demostración

Once demos cortas del flujo completo. La galería reproducible con los videos embebidos está en
[GitHub Pages](https://anomalia-io.github.io/anomalia-backend/guides/videos.html) y en la instancia
desplegada, `/guides/videos.html`. El catálogo con duraciones y guías relacionadas está en
[`docs/demo-videos.md`](docs/demo-videos.md).

| Demo | Duración | Guía | Video |
|---|---|---|---|
| [![Alta de tenant](frontend/assets/videos/posters/alta-tenant.jpg)](https://anomalia-io.github.io/anomalia-backend/guides/videos.html#alta-tenant) | 4:35 | [Tenants](https://anomalia-io.github.io/anomalia-backend/guides/tenants-workflow.html) | [alta-tenant.mp4](https://anomalia-io.github.io/anomalia-backend/assets/videos/alta-tenant.mp4) |
| [![Alta de usuario](frontend/assets/videos/posters/alta-de-usuario.jpg)](https://anomalia-io.github.io/anomalia-backend/guides/videos.html#alta-de-usuario) | 1:23 | [IAM y ABM](https://anomalia-io.github.io/anomalia-backend/guides/iam-abm.html) | [alta-de-usuario.mp4](https://anomalia-io.github.io/anomalia-backend/assets/videos/alta-de-usuario.mp4) |
| [![Asignación de roles](frontend/assets/videos/posters/asignacion-de-roles.jpg)](https://anomalia-io.github.io/anomalia-backend/guides/videos.html#asignacion-de-roles) | 1:39 | [IAM y ABM](https://anomalia-io.github.io/anomalia-backend/guides/iam-abm.html) | [asignacion-de-roles.mp4](https://anomalia-io.github.io/anomalia-backend/assets/videos/asignacion-de-roles.mp4) |
| [![Workflow de solicitud de roles](frontend/assets/videos/posters/workflow-solicitud-roles.jpg)](https://anomalia-io.github.io/anomalia-backend/guides/videos.html#workflow-solicitud-roles) | 2:48 | [IAM y ABM](https://anomalia-io.github.io/anomalia-backend/guides/iam-abm.html) | [workflow-solicitud-roles.mp4](https://anomalia-io.github.io/anomalia-backend/assets/videos/workflow-solicitud-roles.mp4) |
| [![App móvil](frontend/assets/videos/posters/app-movil.jpg)](https://anomalia-io.github.io/anomalia-backend/guides/videos.html#app-movil) | 3:34 | [Inicio rápido](https://anomalia-io.github.io/anomalia-backend/guides/inicio-rapido.html) | [app-movil.mp4](https://anomalia-io.github.io/anomalia-backend/assets/videos/app-movil.mp4) |
| [![Login SSO](frontend/assets/videos/posters/login-sso.jpg)](https://anomalia-io.github.io/anomalia-backend/guides/videos.html#login-sso) | 1:36 | [SSO / OIDC](https://anomalia-io.github.io/anomalia-backend/guides/sso-oidc.html) | [login-sso.mp4](https://anomalia-io.github.io/anomalia-backend/assets/videos/login-sso.mp4) |
| [![Configuración de IA](frontend/assets/videos/posters/configuracion-ia.jpg)](https://anomalia-io.github.io/anomalia-backend/guides/videos.html#configuracion-ia) | 0:56 | [Alertas](https://anomalia-io.github.io/anomalia-backend/guides/alertas-notificaciones.html) · [AIOps](https://anomalia-io.github.io/anomalia-backend/reference/aiops-and-chat.html) | [configuracion-ia.mp4](https://anomalia-io.github.io/anomalia-backend/assets/videos/configuracion-ia.mp4) |
| [![Configuración SMTP](frontend/assets/videos/posters/smtp-configuracion.jpg)](https://anomalia-io.github.io/anomalia-backend/guides/videos.html#smtp-configuracion) | 2:45 | [Alertas](https://anomalia-io.github.io/anomalia-backend/guides/alertas-notificaciones.html) | [smtp-configuracion.mp4](https://anomalia-io.github.io/anomalia-backend/assets/videos/smtp-configuracion.mp4) |
| [![Auditoría de dashboards](frontend/assets/videos/posters/auditoria-dashboards.jpg)](https://anomalia-io.github.io/anomalia-backend/guides/videos.html#auditoria-dashboards) | 3:32 | [Dashboards](https://anomalia-io.github.io/anomalia-backend/guides/dashboards-parses.html) | [auditoria-dashboards.mp4](https://anomalia-io.github.io/anomalia-backend/assets/videos/auditoria-dashboards.mp4) |
| [![Import/export de backup](frontend/assets/videos/posters/import-export-backup.jpg)](https://anomalia-io.github.io/anomalia-backend/guides/videos.html#import-export-backup) | 3:45 | [Backup e import](https://anomalia-io.github.io/anomalia-backend/guides/backup-importacion.html) | [import-export-backup.mp4](https://anomalia-io.github.io/anomalia-backend/assets/videos/import-export-backup.mp4) |
| [![Infraestructura](frontend/assets/videos/posters/infraestructura.jpg)](https://anomalia-io.github.io/anomalia-backend/guides/videos.html#infraestructura) | 1:34 | [Infraestructura](https://anomalia-io.github.io/anomalia-backend/guides/administracion-infraestructura.html) | [infraestructura.mp4](https://anomalia-io.github.io/anomalia-backend/assets/videos/infraestructura.mp4) |

> Las miniaturas abren la galería publicada en GitHub Pages, donde los videos se reproducen con
> HTML5. El visor de MP4 del repositorio de GitHub no reproduce estos archivos: solo ofrece
> `Raw`/`Download`. La galería también está disponible en la instancia desplegada, en
> `/guides/videos.html`.

## Desarrollo local

Prerrequisitos:

- Python 3.10
- PostgreSQL accesible mediante `DATABASE_URL`
- Dependencias de `requirements.txt`

```bash
cd anomalia-backend
python3.10 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

El proceso escucha en `8000` y **no termina TLS**: en el deploy es Nginx
(`anomalia_gw_tls`) quien publica `80`/`443` y reenvía al backend en claro. `--reload` es solo
para desarrollo. En producción, los workers en background se ejecutan una sola vez gracias a
`ANOMALIA_RUN_WORKERS` y un `pg_try_advisory_lock` de PostgreSQL; el gate evita duplicar jobs
si hay más de un proceso de la app.

Al arrancar, `init_db` crea el esquema y siembra roles, tenants internos y el **catálogo de
perfiles predefinido**. Los perfiles no se crean ni se editan desde la API:
`GET /api/v1/admin/profiles` es de solo lectura y sirve para poblar los checkboxes de roles.
No existe un perfil `alertmanager`: el perfil canónico para reglas vmalert y Alertmanager es
`alerts_manager`. Las operaciones por tenant exigen **perfil y acceso a ese tenant**
(`user_tenants ∪ role_tenants`); el rol `alerts_manager` recibe asignaciones de tenants
explícitamente.

### Documentación

La referencia técnica se genera con MkDocs Material y se publica en GitHub Pages:

```bash
pip install -r requirements-docs.txt
bash scripts/build_pages.sh
```

El sitio combinado queda en `_site/` (portada, guías operativas, videos y referencia técnica).
El workflow [`.github/workflows/pages.yml`](.github/workflows/pages.yml) lo publica desde `main`.

### Endpoints principales

- `GET /healthz` - Health check
- `GET /metrics` - Métricas Prometheus
- `GET /api/v1/status` - Estado del sistema
- `POST /api/v1/auth/login` - Login local
- `POST /api/v1/admin/tenants` - Alta de tenant (202 + `job_id`)
- `POST /api/v1/system/backup/import` - Importar backup (auth requerido)
- `GET /api/v1/admin/jobs` - Listado de jobs (admin)
- `GET /guides/` - Guías operativas HTML

### Configuración y secretos

La configuración operativa (SMTP, proveedor OIDC, service account JSON de FCM) se guarda en la
base de datos y no se devuelve al navegador: las respuestas exponen solo flags como
`has_smtp_password`, `has_client_secret` o `has_service_account`. El token del webhook de
Alertmanager se lee de `ALERTMANAGER_WEBHOOK_TOKEN`. El JWT interno usa `ADMIN_JWT_SECRET`; el
fallback por defecto del código **debe cambiarse en producción**.

El bootstrap inicial crea solo si la tabla `users` está vacía el usuario
`root@anomalia.local` con contraseña `admin123` (solo primera instalación). Además, el login
local mantiene un fallback que acepta esa combinación; **cambiala y desactivá/reeplazá el
fallback antes de exponer el servicio**.

### Pruebas integradas (ejecutables después de deploy)

- `scripts/smtp-test/run-test-smtp.sh` - receptor local `aiosmtpd`
- `scripts/smtp-test/etch-test.sh` - envío real a Ethereal
- `scripts/oidc-test/run-test-idp.sh` - IdP mock para SSO

## Licencia

- Código: [Apache-2.0](./LICENSE)
- Documentación: [CC BY-SA 4.0](./LICENSE-DOCS)
