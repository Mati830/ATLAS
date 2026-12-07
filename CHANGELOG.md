# Registro de cambios

## 0.1.0 (prototipo)
- Motor spot diario, sin apalancamiento. Ejecución a la apertura del día siguiente a la señal.
- Estrategias: Dólares, Comprar y mantener, DCA, ATLAS (tendencia SMA 20/100 + tamaño por volatilidad objetivo 50% + banda de 10% para no sobreoperar).
- Costos: comisión 0,10%, spread 0,05%, deslizamiento 0,05% por lado, orden mínima US$5.
- Evaluación: cortes dev/validación/hold-out, ventanas de 180 días por régimen, veredicto codificado.
- Parámetros de ATLAS elegidos a priori, NO optimizados. Sin noticias ni IA todavía.
