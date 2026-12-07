# Criterio de éxito de ATLAS (fijado ANTES de ver resultados reales)

ATLAS "gana" solo si, **neto de costos** y en tramos **fuera de muestra** (validación y hold-out):

1. Su Sharpe (retorno ponderado por tiempo, sin efecto de aportes) supera al de DCA, y
2. su caída máxima no es peor que la de DCA, y
3. cumple 1 y 2 en ventanas de al menos **2 regímenes distintos** (alcista, bajista, lateral).

Referencias obligatorias: Dólares, Comprar y mantener (US$ iniciales de una vez), DCA.
Todas reciben los mismos aportes en las mismas fechas y pagan los mismos costos.

Hipótesis nula: **no hay ventaja**. Si no pasa, la conclusión es "sin ventaja demostrada".

Reglas de proceso:
- Se ajusta SOLO con el tramo `dev`. `validation` se mide, no se ajusta.
- `holdout` se mira una sola vez con la versión congelada (queda registrado en `holdout_access.log`).
- Cualquier cambio de reglas o parámetros = nueva versión en CHANGELOG.md y el período de prueba vuelve a cero.
- Arreglar un error de código está permitido y se documenta; "perdió plata" no es motivo para cambiar reglas.
- Los datos reales deben incluir monedas deslistadas (evitar sesgo de supervivencia).
