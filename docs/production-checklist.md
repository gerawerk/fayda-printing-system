# Production Hardening & Official Integration Checklist

1. **TLS / HTTPS:** Terminate TLS at a reverse proxy (Nginx/Caddy/ALB) with HSTS enabled; never expose plain HTTP in production.
2. **Authentication & RBAC:** Set `APP_ENV=production`, `AUTH_REQUIRED=true`, and provide strong `OPERATOR_API_KEY` / `ADMIN_API_KEY` (or OIDC/JWT gateway) via secrets manager.
3. **Zero PII Persistence:** Confirm `LOG_LEVEL=INFO`, verify no identity fields or source PDFs are written to disk or logs.
4. **Approved Assets:** Mount `assets/fonts/NotoSansEthiopic-Regular.ttf` and officially approved Fayda templates read-only (`:ro`).
5. **Official Mode Activation:** Only set `PRINT_MODE=OFFICIAL` after replacing `OfficialDocumentAdapter`, `OfficialAssetAdapter`, and `OfficialTemplateAdapter` with approved Fayda specifications.
