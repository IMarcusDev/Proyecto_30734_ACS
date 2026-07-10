# Despliegue en el laboratorio virtualizado

Guía para desplegar la plataforma en el laboratorio de VMs (Arquitectura.md §9). El objetivo es reproducir un escenario cliente–servidor–atacante en red controlada para el pentest del cierre (OE-9).

## 1. Topología de red

Red **host-only** en VirtualBox/VMware (ej. `192.168.56.0/24`), sin acceso a Internet una vez configurado el lab (aislamiento):

| VM | Rol | IP sugerida | Software |
|---|---|---|---|
| **Ubuntu Server** | Host de la plataforma | `192.168.56.10` | Docker + Compose (crypto, gateway, frontend, PostgreSQL) |
| **Ubuntu Desktop** | Cliente legítimo | `192.168.56.20` | Navegador → `http://192.168.56.10:3001`; genera tráfico "normal" |
| **Kali Linux** | Atacante / auditor | `192.168.56.30` | Nmap, OWASP ZAP, sqlmap, Burp, nikto |
| **Metasploitable2** | Objetivo vulnerable | `192.168.56.40` | Práctica de escaneo/detección (no forma parte de la app) |

```
                 host-only 192.168.56.0/24
   ┌────────────┐   ┌──────────────┐   ┌────────────┐   ┌──────────────────┐
   │Ubuntu Server│   │Ubuntu Desktop│   │ Kali Linux │   │ Metasploitable2  │
   │   .10       │   │    .20       │   │    .30     │   │      .40         │
   │ plataforma  │◄──┤ cliente web  │   │ atacante   │──►│ objetivo aparte  │
   └─────┬───────┘   └──────────────┘   └─────┬──────┘   └──────────────────┘
         └──────────────── pentest ───────────┘
```

Solo se exponen los puertos **3000** (gateway) y **3001** (frontend) del Ubuntu Server; PostgreSQL y el servicio cripto quedan en la red Docker interna `backend` (no accesibles desde las otras VMs).

## 2. Provisión del Ubuntu Server

Como usuario con sudo en la VM Ubuntu Server:

```sh
# 1. Docker + Compose (script oficial)
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker "$USER"   # re-login tras esto

# 2. Clonar el repo y configurar secretos
git clone <URL_DEL_REPO> sellodigital && cd sellodigital/infra
cp example.env .env
../deploy/gen-secrets.sh          # genera secretos fuertes en .env

# 3. Levantar el stack
docker compose up -d --build
docker compose ps                 # los 4 servicios "Up"; db "healthy"
```

Verificación rápida (desde el propio server):

```sh
../deploy/smoke.sh http://localhost:3000
```

## 3. Endurecimiento del host (mínimo privilegio, RS-15)

```sh
# Firewall: solo SSH desde la red del lab + puertos de la app
sudo ufw default deny incoming
sudo ufw allow from 192.168.56.0/24 to any port 22 proto tcp
sudo ufw allow 3000/tcp
sudo ufw allow 3001/tcp
sudo ufw enable
```

- El contenedor cripto corre como usuario `appuser` (uid 10001), gateway/frontend como `node`.
- La red `backend` es `internal: true`: Postgres y crypto no son alcanzables desde Kali.
- Secretos solo en `infra/.env` (gitignored), nunca en la imagen.

## 4. Operación

```sh
docker compose logs -f crypto      # auditoría estructurada en vivo
docker compose down                # detener (conserva volúmenes)
docker compose down -v             # detener y borrar datos
```
