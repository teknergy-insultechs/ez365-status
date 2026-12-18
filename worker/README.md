# Trigger de Cloudflare para update-status

Cloudflare Cron Trigger (fiable, cada 10 min) que llama a `workflow_dispatch` del workflow `update.yml`.

## 1. Token de GitHub
GitHub > Settings > Developer settings > Fine-grained tokens:
- Repository access: solo `teknergy-insultechs/ez365-status`
- Permissions: **Actions: Read and write**

## 2. Despliegue
```bash
cd worker
npx wrangler login
npx wrangler secret put GH_TOKEN     # pega el token
npx wrangler deploy
```

## 3. Verificar
Cloudflare Dashboard > Workers > ez365-status-trigger > Triggers (cron) y Logs.
En GitHub > Actions deben aparecer ejecuciones `workflow_dispatch` cada ~10 min.

Opcional: `npx wrangler secret put MANUAL_KEY` y abrir `https://<worker>.workers.dev/?key=<valor>` para disparar a mano.
