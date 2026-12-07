# Datos reales
Poné un CSV por activo en esta carpeta (el nombre del archivo es el nombre del activo):

    date,open,high,low,close,volume
    2020-01-01,7195.2,7255.0,7175.1,7200.8,12345.6

- Velas diarias, fechas sin duplicados, precios > 0.
- Usá USD o stablecoin como cotización, y datos del exchange donde operarías.
- Incluí activos que luego cayeron o se deslistaron, no solo los que sobrevivieron.
- Si hay CSV acá, run_backtest.py los usa; si no, usa datos sintéticos (no significan nada).
