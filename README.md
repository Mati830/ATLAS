# ATLAS v0.1 (prototipo)

Simulador de cripto spot, sin apalancamiento, que compara una estrategia activa (ATLAS) contra
Dólares, Comprar y mantener y DCA, con los mismos aportes y costos.

    pip install -r requirements.txt
    python tests/test_atlas.py                       # pruebas de integridad
    python run_backtest.py --segment dev             # desarrollo
    python run_backtest.py --segment validation      # fuera de muestra
    python run_backtest.py --segment holdout --final-confirm   # UNA sola vez

## Estructura
- `atlas/config.py` parámetros y costos · `data.py` carga CSV y datos sintéticos
- `atlas/portfolio.py` cartera y costos · `engine.py` simulación diaria
- `atlas/strategies.py` las 4 estrategias · `risk.py` tamaño por volatilidad
- `atlas/metrics.py` Sharpe, Sortino, caída máxima, costos · `evaluate.py` criterio de éxito
- `tests/test_atlas.py` sin información del futuro, mismos aportes, costos, sin apalancamiento
- `SUCCESS_CRITERIA.md`, `CHANGELOG.md`

## Estado
- Con datos sintéticos solo se verifica que el código funciona. No hay evidencia sobre rentabilidad.
- Falta: datos reales (con deslistados), capa de noticias/IA, interfaz, paper trading en vivo.
- Información general, no asesoramiento financiero.
