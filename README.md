# OptiTelecom

Prototipo local en Python para explorar decisiones de un operador de telecomunicaciones en La Paz, Cochabamba y Santa Cruz. La interfaz corre en el navegador y permite editar los parámetros del escenario durante una demostración.

La interfaz abre con **Modo televisor** activado: usa fondo oscuro, texto grande y gráficos amplios para proyección. Se puede desactivar desde el menú lateral.

## Requisitos

- Python 3.10 o posterior
- Conexión a internet para instalar las dependencias la primera vez

## Inicio en Windows

1. Abre la carpeta del proyecto.
2. Ejecuta `ejecutar_app.bat`.
3. La primera ejecución crea el entorno virtual `entorno`, instala lo indicado en `requeriments/requirements.txt` y abre la aplicación local.

También puedes iniciar manualmente desde PowerShell:

```powershell
py -3 -m venv entorno
.\entorno\Scripts\python.exe -m pip install -r .\requeriments\requirements.txt
.\entorno\Scripts\python.exe -m streamlit run app.py
```

## Módulos

- **Teoría de juegos:** matriz editable ENTEL/Tigo, estrategias dominantes, equilibrio puro de Nash y cálculo del churn mensual.
- **Inventario:** lote EOQ, ciclo económico `T`, punto de reorden `s`, nivel objetivo `S` y simulación semanal de demanda.
- **Atención:** modelo Erlang A `M/M/c+M`, con comparación de capacidad, utilización, espera, cola y abandono.
- **Transporte:** plan editable de routers y bobinas desde Cochabamba, cuatro viajes consolidados y comparación con el costo de referencia.
- **Cuadrillas:** asignación de tiempo mínimo con la matriz del documento v3.1.
- **Red de fibra:** árbol de expansión mínima para cada ciudad y comparación por ciudad con la red base.

## Procedencia de los datos y límites

El documento v3.1 define seis modelos, el escenario inicial de 850 routers por semana, la matriz de pagos, la matriz de tiempos de cuadrillas y los resultados esperados. Los PDF de la asignatura sustentan los conceptos de inventario y teoría de juegos que utiliza el proyecto.

Los datos de churn, costos, demanda, tiempos y distancias operativas son supuestos simulados del documento. El prototipo no accede a sistemas privados ni debe presentarse como medición real de ENTEL, Tigo o Viva. El transporte representa el único origen especificado, Cochabamba, y calcula el costo del plan consolidado; antes de una aplicación empresarial, los resultados deben validarse con costos, registros y levantamientos reales.

## Archivos

- `app.py`: interfaz y gráficos.
- `modelos.py`: cálculos de los modelos de investigación operativa.
- `requeriments/requirements.txt`: dependencias de Python.
- `entorno/`: entorno virtual local, creado al ejecutar el iniciador.
