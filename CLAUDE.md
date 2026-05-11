# Proyecto: Vega Lyrae

## Descripción
Asistente de WhatsApp construido sobre **OpenClaw 2026.4.2** con modelo `google/gemini-2.5-flash`.
Nombre del asistente: **Vega**
Canal: WhatsApp `+57 320 403 6343`
Dashboard local: http://127.0.0.1:18789/

---

## Acceso al VPS

- **IP:** 46.224.223.222
- **Usuario:** juan (sudo sin contraseña)
- **Llave SSH:** `C:\Users\jggv2\OneDrive\Escritorio\Claude\Vega Lyrae\vega-hetzner`

```powershell
ssh -i "C:\Users\jggv2\OneDrive\Escritorio\Claude\Vega Lyrae\vega-hetzner" juan@46.224.223.222
```

⚠️ También hay una llave `ssh-key-2026-05-03.key` en esta carpeta (llave alternativa/anterior).

---

## Estructura local

```
Vega Lyrae/
    vega-hetzner          <- llave SSH privada (¡no compartir!)
    vega-hetzner.pub      <- llave SSH pública
    ssh-key-2026-05-03.key <- llave SSH anterior
    openclaw-backup.tar.gz <- backup del workspace de OpenClaw
    openclaw-backup.zip   <- ídem
    skills/
        vega-scheduler/   <- skill custom para programar mensajes
            schedule_once.py
            schedule_recurring.py
            list_jobs.py
            cancel_job.py
            lib/
                parse_when.py      <- parser de expresiones temporales
                openclaw_bin.py    <- resuelve ruta del binario openclaw
    README.md
```

---

## Skill vega-scheduler

Permite a Vega programar mensajes en el futuro usando el cron nativo de OpenClaw.

**Ubicación productiva** (en la máquina donde corre OpenClaw):
```
C:\Users\jggv2\.openclaw\workspace\skills\vega-scheduler\
```

**Copia fuente** (para versionar/respaldo):
```
C:\Users\jggv2\OneDrive\Escritorio\Claude\Vega Lyrae\skills\vega-scheduler\
```

### Cómo usar desde terminal:
```bash
# Mensaje único en el futuro
python schedule_once.py "+57XXXXXXXXXX" "Texto del mensaje" "6pm"
python schedule_once.py "+57XXXXXXXXXX" "Texto del mensaje" "30m"

# Mensaje recurrente
python schedule_recurring.py "+57XXXXXXXXXX" "Buenos días!" "0 7 * * *"

# Listar programados
python list_jobs.py

# Cancelar
python cancel_job.py <uuid>
```

---

## Comandos útiles de OpenClaw

```bash
openclaw cron list                    # Ver jobs programados
openclaw cron runs --id <uuid>        # Historial de ejecución
openclaw cron rm <uuid>               # Cancelar job
openclaw skills list | grep vega      # Verificar skill registrado
```

---

## Gotchas importantes

1. **sessions.json** — Si se invalida la sesión de WhatsApp, Vega deja de responder. Hay que re-escanear el QR en el dashboard (http://127.0.0.1:18789/).
2. **Argumentos en una sola línea** — Los skills de OpenClaw reciben los args en una sola línea, no multilínea.
3. **SOUL.md** — La personalidad y reglas de Vega están en `C:\Users\jggv2\.openclaw\workspace\SOUL.md`. Si se modifica, OpenClaw lo recarga automáticamente.

---

## Estado (mayo 2026)

- ✅ Vega responde mensajes de WhatsApp
- ✅ Skill vega-scheduler funcionando (mensajes programados)
- ✅ Prueba definitiva completada: Vega programó y entregó mensaje desde WhatsApp
- 🔲 Pendiente: relay entre usuarios (amigo → Juan)
- 🔲 Pendiente: heartbeat matutino 7 AM
- 🔲 Pendiente: revisión vespertina 5 PM
- 🔲 Pendiente: activar sesiones de Guti y Eli
- 🔲 Evaluar actualización OpenClaw v2026.4.2 → v2026.4.20
