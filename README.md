# Cuenta Restaurante

[![CI](https://github.com/PacoLabEdu/cuenta-restaurante/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/PacoLabEdu/cuenta-restaurante/actions/workflows/ci.yml)

Mini calculadora web de cuentas para un restaurante: suma los consumos de la mesa, desglosa el IGV (18 %) incluido en los precios, agrega la propina (0 % a 30 %) y divide el total entre 1 a 50 comensales **sin perder céntimos**.

Proyecto del Examen Final de **Construcción de Software (ASUC00947)**, Universidad Continental.
Autor: Diego Franklin Paco Paucar.

## Tecnologías

| Herramienta | Uso |
|---|---|
| Python 3.13 + Flask 3.1 | Aplicación web |
| pytest 9 + pytest-cov | Pruebas unitarias, de integración y cobertura |
| Git + GitHub | Control de versiones (Git Flow: `main`, `develop`, `feature/*`) |
| Docker (Dockerfile) | Contenedor con gunicorn, usuario sin privilegios y healthcheck |
| GitHub Actions | Integración continua: pruebas, build de la imagen, prueba de humo y publicación en GHCR |

## Estructura

```
cuenta/
  calculadora.py   lógica de negocio (Decimal, IGV, propina, reparto)
  carta.py         platos y precios
  app.py           rutas Flask: GET /, POST /, GET /salud
  templates/ static/
tests/
  test_calculadora.py   pruebas unitarias CP-01 a CP-15
  test_app.py           pruebas de integración CP-16 a CP-20
docs/evidencias/        salidas reales de cada etapa (rojo → verde)
Dockerfile
.github/workflows/ci.yml
```

## Ejecutar en local

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
flask --app cuenta.app run          # http://127.0.0.1:5000
pytest --cov=cuenta --cov-report=term-missing
```

## Ejecutar con Docker

```bash
docker build -t cuenta-restaurante:1.0 .
docker run -d --name cuenta -p 8080:5000 cuenta-restaurante:1.0
curl http://localhost:8080/salud     # {"estado":"ok"}
```

O directamente desde el registro de GitHub:

```bash
docker run -d -p 8080:5000 ghcr.io/pacolabedu/cuenta-restaurante:latest
```

## Flujo de ramas

- `main`: versión estable; cada push publica la imagen en GHCR.
- `develop`: integración de funcionalidades.
- `feature/*`: una rama por funcionalidad, fusionada a `develop` con `--no-ff`.

## Experimentos registrados (TDD)

| Exp. | Hipótesis | Resultado |
|---|---|---|
| E1 | `float` basta para sumar soles | Falla: `0.10 + 0.20 = 0.30000000000000004`. Corregido con `Decimal`. |
| E2 | Redondear `total / personas` basta para dividir | Falla: 100 / 3 → 3 × 33.33 = 99.99 (se pierde 1 céntimo). Corregido con reparto de céntimos sobrantes. |

Detalle en `docs/evidencias/`.
