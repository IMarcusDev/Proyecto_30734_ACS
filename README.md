**CARRERA DE INGENIERÍA DE SOFTWARE**

**INGENIERÍA DE SEGURIDAD DEL SOFTWARE**

**Proyecto Final de Asignatura**

**Nombre del Proyecto:**
**Desarrollo de una Plataforma Web Segura de Firma Digital y Validación Criptográfica Aplicando DevSecOps.**

## **Objetivo General**

Desarrollar una plataforma web segura utilizando principios de Ingeniería de Software, Criptografía Aplicada y DevSecOps, capaz de generar, firmar, validar y proteger documentos digitales mediante funciones hash, criptografía simétrica y asimétrica, certificados digitales y una Autoridad Certificadora (CA) simulada, implementada en un entorno virtualizado de red controlada en Linux.

El proyecto deberá integrar:

* frontend,
* backend,
* bases de datos,
* operaciones CRUD,
* seguridad informática,
* pruebas de validación,
* automatización DevSecOps

fortaleciendo competencias propias de la Ingeniería de Software moderna.

## **Contexto Académico**

Proyecto orientado a estudiantes de:

* 7mo semestre de Ingeniería de Software.

Duración:

* 8-10 semanas.

Dedicación estimada:

* entre 4 y 5 horas semanales.

Modalidad:

* grupos de 2 o 3 estudiantes (recomendado).

El alcance del proyecto está delimitado para que pueda ser desarrollado de manera realista dentro del nivel académico de los estudiantes.

## **Propósito Formativo**

Este proyecto busca fortalecer competencias en:

* Ingeniería de Software,
* desarrollo full stack,
* diseño de sistemas seguros,
* criptografía aplicada,
* DevSecOps,
* pruebas y validación,
* investigación aplicada,
* y redacción científica.

Los estudiantes deberán integrar conocimientos adquiridos durante la carrera en:

* programación,
* arquitectura de software,
* redes,
* bases de datos,
* seguridad informática,
* y metodologías ágiles.

**Desarrollo Bajo Metodologías Ágiles (Obligatorio)**

La plataforma deberá desarrollarse utilizando alguna metodología ágil.

**Arquitectura de Software Esperada**

La solución deberá implementar una arquitectura cliente-servidor que incluya:

### Frontend

Interfaz gráfica para interacción con usuarios.

Puede desarrollarse con:

* HTML/CSS/JavaScript,
  o
* React básico.

### Backend

Lógica de negocio y servicios criptográficos.

Uso obligatorio de:

* Python.

Framework sugerido:

* Flask,
  o
* FastAPI.

### Conexión Base de Datos

Persistencia de información del sistema.

Opciones:

* PostgreSQL,
* SQLite.

### CRUD Obligatorio

El sistema deberá implementar operaciones CRUD para al menos:

#### Usuarios

* Crear,
* Consultar,
* Actualizar,
* Eliminar.

#### Certificados

* Emitir,
* Consultar,
* Revocar.

#### Documentos

* Subir,
* Firmar,
* Consultar,
* Eliminar.

## **Entorno Virtualizado Obligatorio**

El proyecto deberá implementarse en un entorno virtualizado compuesto por:

* Kali Linux
* Ubuntu Desktop
* Ubuntu Server
* Metasploitable 2

## **Objetivo Técnico del Sistema**

La plataforma deberá permitir:

* autenticación segura,
* generación de claves criptográficas,
* firma digital de documentos,
* verificación de integridad mediante hash,
* emisión y validación de certificados digitales,
* cifrado y descifrado de archivos,
* monitoreo básico de seguridad,
* gestión CRUD,
* y aplicación de prácticas DevSecOps.

## **DevSecOps — Requisito Obligatorio**

La plataforma deberá integrar principios DevSecOps durante todo el ciclo de vida del software.

### Requisitos mínimos DevSecOps

#### Seguridad en el desarrollo

* validación de entradas,
* manejo seguro de credenciales,
* prevención básica de vulnerabilidades.

#### Control de versiones

Uso obligatorio de:

* Git

Repositorio:

* GitHub o GitLab.

#### Integración continua básica

Implementar:

* pruebas automáticas simples,
* ejecución automática mediante commits,
* análisis estático básico.

Herramientas sugeridas:

* GitHub Actions,
* GitLab CI/CD.

#### Escaneo de seguridad

Aplicar herramientas como:

* Bandit,
* Nmap,
* Trivy,
* OWASP Dependency Check.

#### Gestión de vulnerabilidades

Documentar:

* vulnerabilidades detectadas,
* severidad,
* mitigaciones implementadas.

## **Temas Criptográficos Obligatorios**

### 1. Hash

Implementar:

* SHA-256.

Aplicaciones:

* integridad,
* protección de contraseñas.

### 2. Criptografía Simétrica

Implementar:

* AES.

Aplicación:

* cifrado de archivos.

### 3. Criptografía Asimétrica

Implementar:

* RSA.

Aplicaciones:

* firma digital,
* intercambio seguro de claves.

### 4. Firma Digital

La plataforma deberá:

* firmar documentos,
* verificar autenticidad,
* detectar alteraciones.

### 5. Certificados Digitales

Implementar:

* emisión,
* validación,
* expiración básica.

### 6. Autoridad Certificadora Simulada

La plataforma deberá incluir:

* generación de certificados,
* firma de certificados,
* validación básica de confianza.

## Escenario de Red Controlada

### Ubuntu Server

Hospedará:

* backend,
* base de datos,
* APIs criptográficas.

### Ubuntu Desktop

Funcionará como:

* cliente legítimo.

### Kali Linux

Se utilizará para:

* pruebas de seguridad,
* escaneo,
* validación de vulnerabilidades.

### Metasploitable2

Se utilizará para:

* análisis controlado de riesgos,
* pruebas de detección y monitoreo.

## **Funcionalidades Obligatorias**

### Gestión de Usuarios

* login seguro,
* contraseñas hasheadas,
* control de sesiones.

### Firma Digital

* firmar archivos,
* verificar firmas.

### Integridad

* generación y comparación de hashes.

### Cifrado

* cifrado y descifrado de archivos.

### Certificados Digitales

* emisión,
* validación.

### CRUD Completo

Implementación de:

* formularios,
* consultas,
* actualización de registros,
* eliminación lógica o física.

### Logs y Auditoría

Registrar:

* accesos,
* eventos criptográficos,
* errores,
* validaciones.

### Pipeline DevSecOps

Demostrar:

* automatización básica,
* pruebas automáticas,
* análisis de seguridad.

## **Evaluación Experimental del Sistema**

La plataforma deberá someterse a pruebas de:

* evaluación,
* verificación,
* validación.

## **Verificación de la Implementación**

Los estudiantes deberán demostrar:

* funcionamiento correcto de módulos,
* integridad de operaciones criptográficas,
* consistencia de resultados.

### Ejemplos mínimos

#### Verificación de Hash

* mismo archivo → mismo hash,
* archivo alterado → hash diferente.

#### Verificación de Firma

* documento modificado → firma inválida.

#### Verificación de Certificados

* certificados válidos,
* expirados,
* alterados.

## **Validación del Sistema**

La validación deberá demostrar:

* cumplimiento de objetivos,
* funcionamiento bajo escenarios reales simulados.

### Escenarios mínimos

* autenticación segura,
* firma válida,
* detección de alteraciones,
* cifrado funcional,
* validación correcta de certificados,
* pruebas desde Kali Linux,
* identificación básica de vulnerabilidades.

## **Análisis Estadístico Obligatorio**

Los grupos deberán realizar un análisis estadístico simple derivado de las pruebas realizadas.

### Métricas sugeridas

* tiempo promedio de cifrado,
* tiempo promedio de validación,
* porcentaje de detección de alteraciones,
* tasa de éxito de autenticación,
* vulnerabilidades detectadas,
* porcentaje mitigado.

### Herramientas sugeridas

* Python,
* pandas,
* matplotlib,
* Excel,
* Jupyter Notebook.

## **Organización del Grupo**

El proyecto es responsabilidad conjunta de los tres integrantes.

Todos los integrantes deberán participar en:

* análisis,
* diseño,
* implementación,
* pruebas,
* documentación,
* validación,
* despliegue,
* y defensa final.

## Planificación Recomendada (8 semanas)

| **Semana** | **Actividad** |
| --- | --- |
| 1 | Investigación y planificación ágil |
| 2 | Configuración del entorno virtual |
| 3 | Desarrollo frontend, backend y CRUD |
| 4 | Implementación de autenticación y hash |
| 5 | Implementación criptográfica |
| 6 | Firma digital, certificados y DevSecOps |
| 7 | Evaluación, pruebas y análisis estadístico |
| 8 | Artículo técnico y defensa final |

## **Artículo Técnico — Producto Final Obligatorio**

Cada grupo deberá redactar un artículo técnico derivado del proyecto.

### Contenido mínimo del artículo

#### 1. Introducción

* problema,
* importancia de la seguridad.

#### 2. Marco Teórico

* criptografía,
* firmas digitales,
* certificados,
* DevSecOps,
* metodologías ágiles.

#### 3. Metodología

* arquitectura,
* entorno virtual,
* herramientas utilizadas,
* metodología ágil aplicada.

#### 4. Implementación

* frontend,
* backend,
* CRUD,
* base de datos,
* integración criptográfica.

#### 5. Evaluación Experimental

* pruebas realizadas,
* métricas,
* resultados.

#### 6. Verificación y Validación

* escenarios,
* funcionamiento,
* análisis técnico.

#### 7. Resultados

* tablas,
* gráficos,
* estadísticas.

#### 8. Conclusiones

* aprendizajes,
* limitaciones,
* mejoras futuras.

## **Entregables**

1. Código Fuente
   Repositorio Git funcional y documentado.
2. Plataforma Implementada
   Funcionando en entorno virtualizado.
3. Informe Técnico.
4. Artículo Técnico.
5. Video Demostrativo.
6. Presentación y Defensa Final.

## Sistema de Evaluación

| **Componente** | **Peso** |
| --- | --- |
| Implementación del Proyecto | 50% |
| Artículo Técnico | 25% |
| Defensa del Proyecto | 25% |

## **Competencias Esperadas**

Al finalizar el proyecto, los estudiantes habrán fortalecido competencias en:

* Ingeniería de Software,
* desarrollo full stack,
* metodologías ágiles,
* criptografía aplicada,
* DevSecOps,
* validación experimental,
* seguridad informática,
* virtualización,
* investigación aplicada,
* y escritura científica.

**Fecha de entrega:** Últimos días de Clases.
