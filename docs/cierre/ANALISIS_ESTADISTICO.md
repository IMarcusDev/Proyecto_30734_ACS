# Análisis Estadístico de Pruebas (OE-10)

Plantilla para el análisis cuantitativo de las pruebas del sistema. Rellenar con los datos reales tras la corrida completa en el laboratorio.

## 1. Cobertura de pruebas

| Categoría | Total | Pasadas | Fallidas | % |
|---|---|---|---|---|
| Tests unitarios/integración (pytest) | 31 | 31 | 0 | 100% |
| Controles de seguridad (app-tests.sh) | 9 | 9 | 0 | 100% |
| Pruebas de pentest manuales | _N_ | _N_ | _N_ | _%_ |

## 2. Vulnerabilidades por severidad

| Severidad | Detectadas | Mitigadas | Aceptadas | Abiertas |
|---|---|---|---|---|
| Crítica | 0 | 0 | 0 | 0 |
| Alta | 3 | 3 | 0 | 0 |
| Media | 4 | 4 | 0 | 0 |
| Baja | _N_ | _N_ | _N_ | _N_ |

> Fuente: `security/VULNERABILIDADES.md`. Graficar como barras apiladas (mitigadas vs. aceptadas).

## 3. Rendimiento (llenar con mediciones)

Medir con `ab`, `hey` o `k6` contra el gateway. Requisito de referencia: `Requisitos.md` §3.2.

| Operación | Muestras | Media (ms) | p95 (ms) | p99 (ms) |
|---|---|---|---|---|
| `POST /auth/` (login) | | | | |
| `POST /cert/` (emisión RSA-3072) | | | | |
| `POST /document/{}/sign` (firma) | | | | |
| `GET /verify/{}` (verificación) | | | | |

Ejemplo de medición:

```sh
hey -n 200 -c 10 -m POST -H 'Content-Type: application/json' \
  -d '{"username":"u","password":"p"}' http://192.168.56.10:3000/auth/
```

## 4. Gráficos sugeridos

- **Barras:** vulnerabilidades por severidad (detectadas vs. mitigadas).
- **Líneas/histograma:** distribución de latencias por operación.
- **Radar:** controles OWASP cubiertos (`Requisitos.md` §4).
- **Embudo:** intentos de ataque → bloqueados por capa (borde/RBAC/RLS).

## 5. Conclusiones (redactar)

- Efectividad de los controles: _% de ataques automatizados bloqueados_.
- Operaciones criptográficas dentro del umbral de rendimiento: _sí/no_.
- Deuda de seguridad restante: _riesgos aceptados y plan_.
