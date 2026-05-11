# Vega Lyrae — Proyecto de Asistente WhatsApp

Centralización de trabajo sobre el asistente Vega Lyrae, construido sobre OpenClaw 2026.4.2.

## Estado actual (2026-04-21)

- Plataforma: OpenClaw 2026.4.2 (Windows 11)
- Modelo: `google/gemini-2.5-flash`
- Canal: WhatsApp dedicado `+57 320 403 6343`
- Dashboard local: http://127.0.0.1:18789/

## Problema original

Vega respondía mensajes entrantes correctamente pero **no ejecutaba acciones programadas** ("mándame un saludo a las 6pm" no llegaba). El modelo prometía pero arquitecturalmente no había mecanismo que ejecutara la acción al vencer el tiempo.

## Diagnóstico

- `HEARTBEAT.md` en el workspace era solo texto guía para el LLM, no código que se ejecutara.
- El skill `todo` es una lista de tareas, no un scheduler con disparo temporal.
- **Descubrimiento clave**: OpenClaw sí tiene un cron scheduler nativo (`openclaw cron`). Lo que faltaba era que Vega lo usara.

## Solución implementada

Skill custom `vega-scheduler` que envuelve `openclaw cron add` con una interfaz sencilla:

- **Ubicación (productiva):** `C:\Users\jggv2\.openclaw\workspace\skills\vega-scheduler\`
- **Copia fuente:** `C:\Users\jggv2\OneDrive\Escritorio\Claude\Vega Lyrae\skills\vega-scheduler\`
- Scripts:
  - `schedule_once.py` — mensajes únicos en el futuro
  - `schedule_recurring.py` — tareas recurrentes (cron)
  - `list_jobs.py` — listar programados
  - `cancel_job.py` — cancelar por ID
  - `lib/parse_when.py` — parser de expresiones temporales (`6pm`, `30m`, `18:30`, ISO)
  - `lib/openclaw_bin.py` — resuelve la ruta del binario `openclaw.cmd` en Windows

Instrucción explícita a Vega agregada en `SOUL.md` para que invoque el skill ante cualquier petición temporal, con ejemplos y la allowlist de números.

## Pruebas realizadas

| # | Método | Resultado |
|---|--------|-----------|
| 1 | `openclaw cron add` directo | ✅ Mensaje entregado |
| 2 | `schedule_once.py` vía skill | ✅ Mensaje entregado |
| 3 | Vega invocando el skill desde WhatsApp (Juan) | ✅ "prueba definitiva" entregada 9:31 PM |
| 4 | Relay entre usuarios (amigo → Juan) | ⏳ Pendiente tras agregar `send_now.py` y reglas en SOUL.md |
| 5 | Creación de evento en Google Calendar vía `gog` | ⏳ Pendiente |

## Comandos útiles

```bash
# Ver jobs programados
openclaw cron list

# Ver historial de ejecución de un job
openclaw cron runs --id <uuid>

# Cancelar un job
openclaw cron rm <uuid>

# Verificar que el skill está reconocido
openclaw skills list | grep vega-scheduler
```

## Próximos pasos pendientes

1. Confirmar que Vega invoca el skill tras actualizar `SOUL.md`.
2. Programar el heartbeat matutino real (resumen 7 AM) vía `schedule_recurring.py`.
3. Programar revisión vespertina (5 PM) para recordatorios del día siguiente.
4. Activar sesiones de Guti y Eli en WhatsApp.
5. Evaluar si vale la pena actualizar OpenClaw de v2026.4.2 a v2026.4.20.
