---
name: vega-scheduler
description: Programa mensajes futuros Y envía mensajes inmediatos entre usuarios. Úsalo SIEMPRE en tres casos (1) peticiones temporales ("a las 6pm", "en 30m", "cada día a las 7"), (2) relay entre usuarios autorizados ("dile a Juan que...", "avísale a Pipe"), (3) tareas recurrentes como el heartbeat matutino. Usa el scheduler nativo de OpenClaw (comando `openclaw cron`).
---

# vega-scheduler

Programa acciones futuras usando el cron interno de OpenClaw. Resuelve el problema de mensajería proactiva: sin este skill, Vega "promete" enviar mensajes a futuro pero no puede cumplirlos.

## Cuándo usarlo

Úsalo cuando el usuario pida cualquier acción temporal:

- "Mándame un saludo a las 6pm" → one-shot `--at`
- "Recuérdame en 30 minutos que tome agua" → one-shot con `--at "30m"`
- "Todos los días a las 7am dame el resumen" → recurrente `--cron "0 7 * * *"`
- "Cada lunes a las 9am" → recurrente `--cron "0 9 * * 1"`
- "Revisa mis correos cada 2 horas" → intervalo `--every "2h"`

Si el usuario NO pide algo temporal, no uses este skill.

## Contexto operativo

- **Zona horaria por defecto:** `America/Bogota` (Colombia, UTC-5)
- **Canal por defecto:** `whatsapp`
- **Destinatario por defecto:** el número del usuario que envió la petición
- **Números autorizados:**
  - Juan: `+573102580830`
  - Pipe: `+573103850305`
  - Pepe: `+573208516519`
  - Guti: `+573115408507`
  - Eli: `+14318662864`

## Cómo programar (scripts)

Usa los scripts Python en `scripts/`:

### Enviar un mensaje AHORA a otro usuario (relay)

Úsalo cuando alguien autorizado te pida pasar un recado a otra persona autorizada. Se entrega en ~5 segundos.

```bash
python3 scripts/send_now.py \
  --to "+573102580830" \
  --message "Pepe te escribe: tiene un tema serio que comentarte." \
  --name "relay-pepe-juan"
```

Formatea el mensaje con atribución clara (de quién viene). Después confirma al remitente diciendo "ya le escribí a Juan" (no "le escribiré").

### Programar un mensaje único

```bash
python3 scripts/schedule_once.py \
  --when "6pm" \
  --to "+573102580830" \
  --message "🌇 Hola Juan, este es el saludo que pediste"
```

Formatos aceptados en `--when`:
- Duración relativa: `30m`, `2h`, `1d`
- Hora del día hoy/mañana: `18:00`, `6pm`, `07:30`
- ISO completo: `2026-04-22T18:00:00-05:00`

### Programar una tarea recurrente

```bash
python3 scripts/schedule_recurring.py \
  --cron "0 7 * * *" \
  --to "+573102580830" \
  --task "Prepara el resumen matutino: eventos de calendario, correos importantes, y un recordatorio útil"
```

El `--task` es una instrucción para Vega (no el texto literal del mensaje). Vega la ejecutará y su respuesta se entregará al destinatario.

### Listar programados

```bash
python3 scripts/list_jobs.py
```

### Cancelar un programado

```bash
python3 scripts/cancel_job.py --id <job-id>
```

## Diferencia crítica: mensaje literal vs. tarea

- **Mensaje literal** (`schedule_once.py`): Vega recibe la instrucción "envía EXACTAMENTE este texto" y lo reenvía. Úsalo para saludos, recordatorios simples, mensajes prefabricados.
- **Tarea** (`schedule_recurring.py`): Vega recibe una instrucción y debe pensar/ejecutar (consultar calendario, resumir correos, etc). Úsalo para digests, reportes, chequeos.

## Después de programar

Confirma al usuario con la hora absoluta en su zona horaria, no con "a las 6pm". Ejemplo:

> Listo Juan, programé el mensaje para hoy 21 de abril a las 6:00 PM (hora Colombia). ID del job: `abc123`.

Si el usuario pide algo ambiguo ("mañana temprano"), pregunta la hora exacta antes de programar.
