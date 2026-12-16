from __future__ import annotations

from statistics import NormalDist

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from modelos import (
    arbol_expansion_minima,
    asignacion_minima,
    equilibrios_puros,
    estrategias_dominantes,
    metricas_erlang_a,
    politica_inventario,
    simular_inventario,
)


st.set_page_config(page_title="OptiTelecom", page_icon="📡", layout="wide")
st.sidebar.title("📡 OptiTelecom")
st.sidebar.caption("Sistema de decisión · 5G / FTTH")
pagina = st.sidebar.radio(
    "Módulos",
    ["Resumen", "Teoría de juegos", "Inventario", "Atención Erlang A", "Transporte", "Cuadrillas", "Red de fibra"],
)
modo_tv = st.sidebar.checkbox("Modo televisor", value=True)
st.sidebar.divider()
st.sidebar.caption("Escenario simulado · Parámetros editables")

if modo_tv:
    css = """
    <style>
    .block-container {max-width: 1760px; padding: 1.35rem 2.2rem 2.5rem;}
    [data-testid="stAppViewContainer"] {background: #081827; color: #f1f5f9;}
    [data-testid="stHeader"] {background: rgba(8,24,39,.92);}
    [data-testid="stSidebar"] {background: #10283b; min-width: 285px !important;}
    [data-testid="stSidebar"] * {color: #e6f0f5;}
    .hero {padding: 1.45rem 1.8rem; border-radius: 18px; background: linear-gradient(112deg,#12334c,#087f8c); color: white; margin-bottom: 1.25rem; box-shadow: 0 8px 24px #0004;}
    .hero h1 {margin: 0 0 .4rem 0; font-size: 2.65rem; line-height: 1.12;}
    .hero p {margin: 0; color: #e2f7f7; font-size: 1.2rem;}
    .note {padding: .85rem 1.1rem; border-left: 5px solid #35c6b2; background: #eaf8f5; border-radius: 6px; color: #173743; font-size: 1.06rem;}
    [data-testid="stMetric"] {background: #10283b; border: 1px solid #28516a; padding: 1rem 1.15rem; border-radius: 14px; min-height: 112px;}
    [data-testid="stMetricLabel"] {color: #c4d7e2; font-size: 1.03rem;}
    [data-testid="stMetricValue"] {color: #ffffff; font-size: 2.15rem;}
    [data-testid="stMetricDelta"] {font-size: .95rem;}
    [data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li {font-size: 1.08rem; line-height: 1.45;}
    [data-testid="stWidgetLabel"] p {font-size: 1.04rem; color: #d5e3ea;}
    h2 {font-size: 1.75rem !important;} h3 {font-size: 1.4rem !important;}
    .stTabs [data-baseweb="tab"] {font-size: 1.08rem;}
    </style>
    """
    plt.rcParams.update({"font.size": 13, "axes.titlesize": 16, "axes.labelsize": 13, "xtick.labelsize": 11, "ytick.labelsize": 11})
else:
    css = """
    <style>
    .block-container {max-width: 1500px; padding-top: 1.5rem; padding-bottom: 2rem;}
    .hero {padding: 1.2rem 1.5rem; border-radius: 16px; background: linear-gradient(120deg,#102c46,#176b75); color: white; margin-bottom: 1.1rem;}
    .hero h1 {margin: 0 0 .35rem 0; font-size: 2.1rem;}
    .hero p {margin: 0; opacity: .9;}
    .note {padding: .75rem 1rem; border-left: 4px solid #168c8c; background: #edf7f6; border-radius: 5px; color: #173743;}
    </style>
    """
    plt.rcParams.update({"font.size": 11})
st.markdown(css, unsafe_allow_html=True)


def encabezado(titulo: str, bajada: str) -> None:
    st.markdown(f'<div class="hero"><h1>{titulo}</h1><p>{bajada}</p></div>', unsafe_allow_html=True)


def bolivianos(valor: float) -> str:
    return f"Bs {valor:,.0f}"


def fmt_unidades(valor: float) -> str:
    return f"{valor:,.0f}"


if pagina == "Resumen":
    encabezado("OPTITELECOM", "Optimización de operaciones comerciales y logísticas 5G / FTTH · Eje troncal de Bolivia")
    st.markdown(
        "**Panel ejecutivo** · Explore seis modelos de Investigación Operativa para La Paz, Cochabamba y Santa Cruz. Los valores operativos son supuestos simulados y editables."
    )
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Churn esperado", "2,6 %", "meta del escenario")
    c2.metric("Espera en hora pico", "5,6 min", "con 8 ejecutivos")
    c3.metric("Logística semanal", "Bs 44.000", "4 viajes consolidados")
    c4.metric("Red de fibra", "85,4 km", "24,6 km menos")
    st.subheader("Seis modelos, un escenario")
    cards = st.columns(3)
    cards[0].markdown("**01 · Estrategia comercial**\n\nMatriz de pagos, estrategias dominantes y equilibrio de Nash.")
    cards[1].markdown("**02 · Inventario ONT/CPE**\n\nEOQ, punto de reorden, nivel objetivo y simulación semanal *(s, S)*.")
    cards[2].markdown("**03 · Atención en agencias**\n\nErlang A para estimar cola, espera, abandono y dotación.")
    cards = st.columns(3)
    cards[0].markdown("**04 · Transporte regional**\n\nConsolidación semanal de routers y bobinas desde Cochabamba.")
    cards[1].markdown("**05 · Cuadrillas técnicas**\n\nAsignación binaria de cuatro cuadrillas a cuatro zonas.")
    cards[2].markdown("**06 · Red metropolitana**\n\nÁrbol de expansión mínima para los enlaces de fibra.")
    st.subheader("Indicadores del escenario")
    indicadores = pd.DataFrame([
        {"Indicador": "Churn mensual", "Base": "3,8 %", "Meta": "≤ 2,6 %", "Resultado esperado": "2,6 %"},
        {"Indicador": "Espera en agencia", "Base": "41,0 min", "Meta": "≤ 10,0 min", "Resultado esperado": "5,6 min"},
        {"Indicador": "Abandono de atención", "Base": "17,0–18,0 %", "Meta": "≤ 4,0 %", "Resultado esperado": "2,7 %"},
        {"Indicador": "Servicio de inventario", "Base": "Sin estándar", "Meta": "95,0 %", "Resultado esperado": "95,0 % · s=1.658 · S=2.619"},
        {"Indicador": "Costo logístico semanal", "Base": "Bs 52.500", "Meta": "≤ Bs 46.000", "Resultado esperado": "Bs 44.000"},
        {"Indicador": "Horas de cuadrilla", "Base": "31,0 h", "Meta": "≤ 22,0 h", "Resultado esperado": "20,0 h"},
        {"Indicador": "Fibra metropolitana", "Base": "110,0 km", "Meta": "≤ 90,0 km", "Resultado esperado": "85,4 km"},
    ])
    st.dataframe(indicadores, hide_index=True, use_container_width=True)
    st.markdown('<div class="note">Las métricas del panel son resultados esperados del caso simulado. En cada módulo puedes modificar parámetros y observar su efecto en el modelo.</div>', unsafe_allow_html=True)


elif pagina == "Teoría de juegos":
    encabezado("Competencia promocional", "Matriz bimatriz de dos operadores. Los pagos se expresan en millones de Bs simulados.")
    st.caption("P = promoción agresiva · S = promoción segmentada. Edita los pagos para observar cómo cambia la decisión estratégica.")
    estrategias = ["P", "S"]
    por_fila_a = [[92.0, 118.0], [96.0, 128.0]]
    por_fila_b = [[88.0, 95.0], [112.0, 120.0]]
    pagos_a = [[0.0, 0.0], [0.0, 0.0]]
    pagos_b = [[0.0, 0.0], [0.0, 0.0]]
    for i, fila in enumerate(estrategias):
        columnas = st.columns(2)
        for j, col in enumerate(estrategias):
            with columnas[j]:
                st.markdown(f"**ENTEL {fila} / Tigo {col}**")
                ca, cb = st.columns(2)
                pagos_a[i][j] = ca.number_input(
                    "Pago ENTEL", value=por_fila_a[i][j], step=1.0, key=f"game_a_{i}_{j}", label_visibility="collapsed"
                )
                pagos_b[i][j] = cb.number_input(
                    "Pago Tigo", value=por_fila_b[i][j], step=1.0, key=f"game_b_{i}_{j}", label_visibility="collapsed"
                )
    equilibrios = equilibrios_puros(pagos_a, pagos_b)
    dom_a, dom_b = estrategias_dominantes(pagos_a, pagos_b)
    tabla = pd.DataFrame(
        [[f"({pagos_a[i][j]:g} ; {pagos_b[i][j]:g})" for j in range(2)] for i in range(2)],
        index=[f"ENTEL {s}" for s in estrategias],
        columns=[f"Tigo {s}" for s in estrategias],
    )
    st.subheader("Matriz de pagos")
    st.dataframe(tabla, use_container_width=True)
    c1, c2, c3 = st.columns(3)
    c1.metric("Equilibrios de Nash puros", len(equilibrios))
    c2.metric("Dominante de ENTEL", ", ".join(estrategias[i] for i in dom_a) or "No hay")
    c3.metric("Dominante de Tigo", ", ".join(estrategias[j] for j in dom_b) or "No hay")
    if equilibrios:
        st.success("Equilibrio de Nash: " + ", ".join(f"({estrategias[i]}, {estrategias[j]})" for i, j in equilibrios))
        if (1, 1) in equilibrios:
            st.write("Con el escenario del documento, la promoción segmentada preserva el margen y favorece la retención.")
    else:
        st.warning("No hay equilibrio puro para los pagos seleccionados.")

    st.subheader("Indicador de churn")
    st.latex(r"\text{Churn mensual (\%)}=\frac{\text{clientes que se desconectan en el mes}}{\text{clientes activos al inicio del mes}}\times 100")
    a, b, c = st.columns(3)
    activos = a.number_input("Clientes activos al inicio del mes", min_value=1, value=100_000, step=5_000)
    bajas_base = b.number_input("Desconexiones en escenario base", min_value=0, value=3_800, step=100)
    bajas_segmentadas = c.number_input("Desconexiones con campaña segmentada", min_value=0, value=2_600, step=100)
    churn_base = bajas_base / activos * 100
    churn_segmentado = bajas_segmentadas / activos * 100
    a, b = st.columns(2)
    a.metric("Churn base calculado", f"{churn_base:.2f} %")
    b.metric("Churn con campaña segmentada", f"{churn_segmentado:.2f} %", f"{churn_segmentado - churn_base:+.2f} pp")
    fig, ax = plt.subplots(figsize=(9, 3.3))
    ax.bar(["Base", "Campaña segmentada"], [churn_base, churn_segmentado], color=["#94a3b8", "#168c8c"])
    ax.axhline(2.6, color="#e38b2c", linestyle="--", linewidth=2, label="Meta del documento: 2,6 %")
    ax.set(ylabel="Churn mensual (%)", title="Comparación de desconexiones")
    ax.legend(frameon=False)
    ax.grid(axis="y", alpha=.2)
    fig.tight_layout()
    st.pyplot(fig, clear_figure=True, use_container_width=True)
    st.caption("Las desconexiones son entradas simuladas. La matriz de pagos analiza la estrategia; la fórmula calcula el KPI por separado.")
    st.caption("La matriz es un juego simultáneo de información completa. El cálculo identifica mejores respuestas con los pagos que se ven en pantalla.")


elif pagina == "Inventario":
    encabezado("Inventario de routers ONT/CPE", "Compara el lote EOQ determinístico con la política estocástica semanal (s, S).")
    tab_ss, tab_eoq = st.tabs(["Política semanal (s, S)", "Lote económico EOQ"])
    with tab_ss:
        a, b, c = st.columns(3)
        with a:
            demanda = st.slider("Demanda media semanal (routers)", 100, 2000, 850, 25)
            desviacion = st.slider("Desviación semanal", 0, 800, 190, 10)
            plazo = st.slider("Plazo de entrega (semanas)", 0.5, 6.0, 1.5, 0.5)
        with b:
            costo_pedido = st.number_input("Costo por pedido (Bs)", min_value=1, value=1800, step=100)
            costo_unitario = st.number_input("Costo unitario del router (Bs)", min_value=1, value=1400, step=100)
            tasa_mant_pct = st.slider("Tasa anual de mantenimiento (%)", 5, 50, 20, 1)
        with c:
            servicio_pct = st.slider("Nivel de servicio objetivo (%)", 80, 99, 95, 1)
            semanas = st.select_slider("Horizonte de simulación (semanas)", options=[4, 8, 12], value=4)
            semilla = st.number_input("Semilla de demanda", min_value=1, max_value=9999, value=7, step=1)
        costo_mant = costo_unitario * tasa_mant_pct / 100
        revision = 1
        servicio = servicio_pct / 100
        z = NormalDist().inv_cdf(servicio)
        m = politica_inventario(demanda, desviacion, costo_pedido, costo_mant, plazo, revision, z)
        k1, k2, k3, k4, k5 = st.columns(5)
        k1.metric("Lote EOQ Q*", f"{m['eoq']:,.0f} routers")
        k2.metric("Ciclo económico T", f"{m['semanas_entre_pedidos']:.3f} sem")
        k3.metric("Punto de reorden s", f"{m['punto_reorden']:,.0f}")
        k4.metric("Nivel objetivo S", f"{m['nivel_objetivo']:,.0f}")
        k5.metric("Stock seguridad", f"{m['seguridad_periodica']:,.0f}")
        st.caption(f"Z = {z:.3f} para servicio de {servicio:.0%}. Costo de mantenimiento: {bolivianos(costo_mant)} por router/año. Revisión semanal; plazo de {plazo:g} semanas.")
        st.latex(r"Q^*=\sqrt{\frac{2DK}{H}}\qquad s=\mu L+Z\sigma\sqrt{L}\qquad S=\mu(L+1)+Z\sigma\sqrt{L+1}")
        simulacion = simular_inventario(m, demanda, desviacion, plazo, revision, semanas, int(semilla))
        fig, ax = plt.subplots(figsize=(12, 5.0))
        x = list(range(1, semanas + 1))
        ax.plot(x, simulacion["inventario"], color="#087f8c", linewidth=2, marker="o", markersize=3, label="Stock disponible al cierre")
        semanas_pedido = [i + 1 for i, cantidad in enumerate(simulacion["pedidos"]) if cantidad > 0]
        stock_pedido = [simulacion["inventario"][i] for i, cantidad in enumerate(simulacion["pedidos"]) if cantidad > 0]
        if semanas_pedido:
            ax.scatter(semanas_pedido, stock_pedido, color="#c45b57", marker="v", s=110, zorder=4, label="Revisión que activa pedido")
        ax.axhline(m["punto_reorden"], color="#e38b2c", linestyle="--", label=f"Punto de reorden s = {m['punto_reorden']:.0f}")
        ax.axhline(m["nivel_objetivo"], color="#64748b", linestyle=":", label=f"Nivel objetivo S = {m['nivel_objetivo']:.0f}")
        ax.set(xlabel="Semana", ylabel="Routers", title="Simulación de inventario con demanda aleatoria")
        ax.grid(alpha=.2)
        ax.legend(loc="upper right", frameon=False)
        fig.tight_layout()
        st.pyplot(fig, clear_figure=True, use_container_width=True)
        pedidos_realizados = sum(simulacion["pedidos"])
        st.write(f"En {semanas} semanas simuladas se pedirían **{fmt_unidades(pedidos_realizados)} routers**. Cambia demanda, variación, plazo o semilla para comparar trayectorias.")
        st.markdown('<div class="note">El umbral s se redondea hacia arriba a unidades enteras para conservar el nivel de protección calculado. La revisión permanece semanal, como plantea el escenario.</div>', unsafe_allow_html=True)
    with tab_eoq:
        st.subheader("Lote económico de pedido")
        st.latex(r"Q^*=\sqrt{\frac{2DK}{H}}")
        st.write("D es la demanda anual, K el costo fijo por pedido y H el costo anual de mantener una unidad.")
        fig, ax = plt.subplots(figsize=(9, 3.6))
        q = m["eoq"]
        x = [0, q, 2 * q]
        y = [q, 0, q]
        ax.step(x, y, where="post", color="#087f8c", linewidth=2.5)
        ax.set(xlabel="Tiempo (ciclos ilustrativos)", ylabel="Unidades", title=f"Ciclo EOQ de referencia, Q* = {q:,.0f}")
        ax.set_xticks(x, ["Pedido", "Reorden", "Pedido"])
        ax.grid(alpha=.2)
        fig.tight_layout()
        st.pyplot(fig, clear_figure=True, use_container_width=True)
        st.metric("Costo anual de ordenar + mantener", bolivianos(m["costo_anual_eoq"]))
        st.caption("La gráfica representa consumo determinístico sin faltantes; la reposición se trata como instantánea.")


elif pagina == "Atención Erlang A":
    encabezado("Atención en agencias", "M/M/c+M: llegadas aleatorias, varios ejecutivos y abandono por impaciencia.")
    a, b, c, d = st.columns(4)
    llegadas = a.slider("Llegadas λ (clientes/h)", 5, 80, 36)
    servicio = b.slider("Servicio μ por ejecutivo (clientes/h)", 1, 15, 5)
    paciencia = c.slider("Tasa de impaciencia θ (1/h)", 0.05, 1.0, 0.30, 0.05)
    base = d.slider("Ejecutivos base", 1, 12, 6)
    propuesta = st.slider("Ejecutivos propuestos", 1, 16, 8)
    m_base = metricas_erlang_a(llegadas, servicio, paciencia, base)
    m_prop = metricas_erlang_a(llegadas, servicio, paciencia, propuesta)
    st.caption(f"Servicio medio: {60 / servicio:.0f} min. Paciencia media: {60 / paciencia:.0f} min. Wq se calcula con la tasa efectiva de clientes atendidos.")
    tabla = pd.DataFrame([
        {"Indicador": "Capacidad nominal", "Base": f"{base * servicio} clientes/h", "Propuesta": f"{propuesta * servicio} clientes/h"},
        {"Indicador": "Utilización", "Base": f"{m_base['utilizacion']:.1%}", "Propuesta": f"{m_prop['utilizacion']:.1%}"},
        {"Indicador": "Clientes medios en cola (Lq)", "Base": f"{m_base['cola_media']:.2f}", "Propuesta": f"{m_prop['cola_media']:.2f}"},
        {"Indicador": "Espera media (Wq)", "Base": f"{m_base['espera_media_min']:.1f} min", "Propuesta": f"{m_prop['espera_media_min']:.1f} min"},
        {"Indicador": "Probabilidad de abandono", "Base": f"{m_base['abandono']:.1%}", "Propuesta": f"{m_prop['abandono']:.1%}"},
    ])
    st.dataframe(tabla, hide_index=True, use_container_width=True)
    c1, c2, c3 = st.columns(3)
    c1.metric("Reducción de espera", f"{m_base['espera_media_min'] - m_prop['espera_media_min']:.1f} min")
    c2.metric("Cambio de abandono", f"{(m_prop['abandono'] - m_base['abandono']) * 100:+.1f} pp")
    c3.metric("Tasa efectiva atendida", f"{m_prop['tasa_efectiva']:.1f} clientes/h", f"con {propuesta} ejecutivos")
    puntos = list(range(1, 17))
    resultados = [metricas_erlang_a(llegadas, servicio, paciencia, n) for n in puntos]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8))
    ax1.plot(puntos, [x["espera_media_min"] for x in resultados], marker="o", color="#087f8c")
    ax1.axhline(10, color="#c45b57", linestyle=":", linewidth=2, label="Meta: 10 min")
    ax1.axvline(base, color="#64748b", linestyle="--", label=f"Base: {base}")
    ax1.axvline(propuesta, color="#e38b2c", linestyle="--", label=f"Propuesta: {propuesta}")
    ax1.set(xlabel="Ejecutivos", ylabel="Minutos", title="Espera media Wq")
    ax1.legend(frameon=False)
    ax2.plot(puntos, [x["abandono"] * 100 for x in resultados], marker="o", color="#c45b57")
    ax2.axhline(4, color="#087f8c", linestyle=":", linewidth=2, label="Meta: 4 %")
    ax2.axvline(base, color="#64748b", linestyle="--", label=f"Base: {base}")
    ax2.axvline(propuesta, color="#e38b2c", linestyle="--")
    ax2.set(xlabel="Ejecutivos", ylabel="Porcentaje", title="Probabilidad de abandono")
    ax2.legend(frameon=False)
    for ax in (ax1, ax2):
        ax.grid(alpha=.2)
    fig.tight_layout()
    st.pyplot(fig, clear_figure=True, use_container_width=True)
    st.markdown('<div class="note">Las llegadas, servicio y paciencia siguen una distribución exponencial. El abandono es θLq/λ y la espera se estima con la ley de Little sobre la tasa efectiva atendida.</div>', unsafe_allow_html=True)


elif pagina == "Transporte":
    encabezado("Transporte regional", "Plan semanal consolidado desde el almacén central de Cochabamba.")
    st.caption("Edita cantidades, viajes y costo por destino. Los costos del escenario son estimaciones del proyecto.")
    st.latex(r"\min Z=\sum_j c_j v_j\qquad\text{con }v_j=\text{viajes requeridos para cubrir la demanda regional}")
    st.markdown("**Parámetros editables del despacho**")
    plan_base = pd.DataFrame([
        {"Destino": "La Paz", "Routers ONT/CPE": 850, "Bobinas": 45, "Viajes": 1, "Costo por viaje (Bs)": 11000},
        {"Destino": "Cochabamba", "Routers ONT/CPE": 700, "Bobinas": 37, "Viajes": 1, "Costo por viaje (Bs)": 3000},
        {"Destino": "Santa Cruz", "Routers ONT/CPE": 950, "Bobinas": 50, "Viajes": 2, "Costo por viaje (Bs)": 15000},
    ])
    plan = st.data_editor(
        plan_base,
        key="plan_transporte_v31",
        hide_index=True,
        use_container_width=True,
        disabled=["Destino"],
        column_config={
            "Routers ONT/CPE": st.column_config.NumberColumn("Routers ONT/CPE", min_value=0, step=50, format="%d"),
            "Bobinas": st.column_config.NumberColumn("Bobinas", min_value=0, step=1, format="%d"),
            "Viajes": st.column_config.NumberColumn("Viajes", min_value=0, step=1, format="%d"),
            "Costo por viaje (Bs)": st.column_config.NumberColumn("Costo por viaje (Bs)", min_value=0, step=500, format="%d"),
        },
    )
    routers = int(plan["Routers ONT/CPE"].sum())
    bobinas = int(plan["Bobinas"].sum())
    viajes = int(plan["Viajes"].sum())
    costos_ruta = plan["Viajes"] * plan["Costo por viaje (Bs)"]
    costo = int(costos_ruta.sum())
    detalle_costos = plan[["Destino", "Routers ONT/CPE", "Bobinas", "Viajes", "Costo por viaje (Bs)"]].copy()
    detalle_costos["Costo semanal (Bs)"] = costos_ruta
    st.markdown("**Distribución y costo semanal calculado**")
    st.dataframe(detalle_costos, hide_index=True, use_container_width=True)
    oferta_a, oferta_b, costo_base_input = st.columns(3)
    oferta_routers = oferta_a.number_input("Oferta semanal de routers", min_value=0, value=2500, step=50)
    oferta_bobinas = oferta_b.number_input("Oferta semanal de bobinas", min_value=0, value=132, step=5)
    costo_no_consolidado = costo_base_input.number_input("Costo no consolidado de referencia (Bs)", min_value=0, value=52500, step=2500)
    if routers != oferta_routers or bobinas != oferta_bobinas:
        st.warning(f"La oferta y la demanda no coinciden: {routers:,}/{oferta_routers:,} routers y {bobinas:,}/{oferta_bobinas:,} bobinas.")
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Routers distribuidos", f"{routers:,}", f"oferta {oferta_routers:,}")
    k2.metric("Bobinas distribuidas", f"{bobinas:,}", f"oferta {oferta_bobinas:,}")
    k3.metric("Viajes consolidados", f"{viajes}")
    ahorro = costo_no_consolidado - costo
    k4.metric("Costo semanal", bolivianos(costo), f"ahorro {bolivianos(ahorro)}")
    st.caption(f"Meta del documento: ≤ Bs 46.000. Variación frente al costo no consolidado: {ahorro / costo_no_consolidado:.1%}" if costo_no_consolidado else "Ingresa un costo de referencia mayor que cero para calcular el ahorro.")
    if costo <= 46000 and costo < costo_no_consolidado:
        st.success("El plan consolidado cumple la meta semanal y cuesta menos que el escenario no consolidado.")
    elif costo < costo_no_consolidado:
        st.warning("El plan consolidado ahorra frente a la referencia, pero supera la meta de Bs 46.000.")
    else:
        st.warning("Con estos parámetros, el plan consolidado no reduce el costo de referencia.")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 4.8))
    ax1.bar(["No consolidado", "Plan consolidado"], [costo_no_consolidado, costo], color=["#94a3b8", "#168c8c"])
    ax1.axhline(46000, color="#e38b2c", linestyle="--", linewidth=2, label="Meta: Bs 46.000")
    ax1.set(ylabel="Costo semanal (Bs)", title="Ahorro por consolidación")
    ax1.legend(frameon=False)
    ax1.grid(axis="y", alpha=.2)
    ax2.bar(plan["Destino"], costos_ruta, color=["#168c8c", "#45b5a8", "#e38b2c"])
    ax2.set(ylabel="Costo semanal (Bs)", title="Costo por regional")
    ax2.grid(axis="y", alpha=.2)
    fig.tight_layout()
    st.pyplot(fig, clear_figure=True, use_container_width=True)
    st.markdown('<div class="note">El plan del documento parte de un solo almacén central. Por eso el flujo a cada ciudad sigue su demanda; la pantalla permite actualizar cantidades y costos y comparar la consolidación con el plan no consolidado.</div>', unsafe_allow_html=True)


elif pagina == "Cuadrillas":
    encabezado("Asignación de cuadrillas", "Asigna una cuadrilla a cada zona para minimizar las horas de instalación por jornada.")
    st.caption("Matriz de tiempos del documento v3.1 · cambia cualquier celda para recalcular la asignación.")
    nombres = ["C1", "C2", "C3", "C4"]
    zonas = ["La Paz centro", "Cochabamba norte", "Santa Cruz este", "Santa Cruz norte"]
    base_tiempos = [[5, 9, 8, 11], [10, 6, 7, 9], [9, 8, 5, 7], [7, 8, 9, 4]]
    df = pd.DataFrame(base_tiempos, index=nombres, columns=zonas)
    editado = st.data_editor(
        df,
        key="matriz_cuadrillas_v31",
        use_container_width=True,
        column_config={c: st.column_config.NumberColumn(c, min_value=0, max_value=100, step=1, format="%.0f") for c in zonas},
    )
    matriz = editado.to_numpy(dtype=float).tolist()
    pares, horas = asignacion_minima(matriz)
    datos = [{"Cuadrilla": nombres[i], "Zona asignada": zonas[j], "Tiempo estimado": f"{matriz[i][j]:g} h"} for i, j in pares]
    st.dataframe(pd.DataFrame(datos), hide_index=True, use_container_width=True)
    manual = st.number_input("Tiempo de referencia manual (h/jornada)", min_value=1.0, value=31.0, step=1.0)
    ahorro = manual - horas
    c1, c2, c3 = st.columns(3)
    c1.metric("Asignación óptima", f"{horas:g} h")
    c2.metric("Referencia manual", f"{manual:g} h")
    c3.metric("Reducción estimada", f"{ahorro / manual:.1%}" if manual else "—", f"{ahorro:g} h")
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.bar(["Plan manual", "Asignación óptima"], [manual, horas], color=["#94a3b8", "#168c8c"])
    ax.axhline(22, color="#e38b2c", linestyle="--", linewidth=2, label="Meta: 22 h")
    ax.set(ylabel="Horas por jornada", title="Comparación del tiempo total de instalación")
    ax.legend(frameon=False)
    ax.grid(axis="y", alpha=.2)
    fig.tight_layout()
    st.pyplot(fig, clear_figure=True, use_container_width=True)
    st.markdown('<div class="note">Cada cuadrilla recibe una zona y cada zona una cuadrilla. La asignación se calcula separada del modelo de transporte.</div>', unsafe_allow_html=True)


elif pagina == "Red de fibra":
    encabezado("Árbol de expansión mínima", "Selecciona la menor longitud de enlaces para conectar los nodos de cada ciudad.")
    st.caption("Las distancias iniciales reproducen el escenario del documento v3.1. Ajusta la tabla para simular otros levantamientos.")
    datos_aristas = []
    aristas_base = {
        "La Paz": [("A", "B", 8.0), ("B", "C", 8.0), ("C", "D", 8.1), ("A", "C", 15.0), ("A", "D", 18.0), ("B", "D", 14.0)],
        "Cochabamba": [("A", "B", 8.5), ("B", "C", 8.5), ("C", "D", 9.0), ("A", "C", 18.0), ("A", "D", 20.0), ("B", "D", 16.0)],
        "Santa Cruz": [("A", "B", 11.0), ("B", "C", 12.0), ("C", "D", 12.3), ("A", "C", 23.0), ("A", "D", 24.0), ("B", "D", 20.0)],
    }
    for ciudad, lista in aristas_base.items():
        for a, b, km in lista:
            datos_aristas.append({"Ciudad": ciudad, "Nodo A": a, "Nodo B": b, "Distancia km": km})
    tabla_aristas = st.data_editor(
        pd.DataFrame(datos_aristas),
        key="aristas_red",
        use_container_width=True,
        hide_index=True,
        disabled=["Ciudad", "Nodo A", "Nodo B"],
        column_config={"Distancia km": st.column_config.NumberColumn("Distancia km", min_value=0.1, max_value=500, step=0.1, format="%.1f km")},
    )
    base_cols = st.columns(3)
    referencias = {
        "La Paz": base_cols[0].number_input("Red base La Paz (km)", min_value=1.0, value=31.0, step=1.0),
        "Cochabamba": base_cols[1].number_input("Red base Cochabamba (km)", min_value=1.0, value=33.0, step=1.0),
        "Santa Cruz": base_cols[2].number_input("Red base Santa Cruz (km)", min_value=1.0, value=46.0, step=1.0),
    }
    seleccion: dict[str, list[tuple[str, str, float]]] = {}
    resumen = []
    for ciudad in aristas_base:
        subset = tabla_aristas[tabla_aristas["Ciudad"] == ciudad]
        aristas = [(str(r["Nodo A"]), str(r["Nodo B"]), float(r["Distancia km"])) for _, r in subset.iterrows()]
        mst = arbol_expansion_minima(["A", "B", "C", "D"], aristas)
        seleccion[ciudad] = mst
        longitud = sum(e[2] for e in mst)
        base_ciudad = referencias[ciudad]
        resumen.append({"Ciudad": ciudad, "Red base": base_ciudad, "Árbol mínimo": longitud, "Ahorro": base_ciudad - longitud, "Reducción": (base_ciudad - longitud) / base_ciudad})
    referencia = sum(referencias.values())
    total_km = sum(r["Árbol mínimo"] for r in resumen)
    reduccion = (referencia - total_km) / referencia if referencia else 0
    c1, c2, c3 = st.columns(3)
    c1.metric("Longitud mínima total", f"{total_km:.1f} km")
    c2.metric("Red de referencia", f"{referencia:.1f} km")
    c3.metric("Reducción estimada", f"{reduccion:.1%}")
    st.dataframe(pd.DataFrame(resumen).style.format({"Red base": "{:.1f} km", "Árbol mínimo": "{:.1f} km", "Ahorro": "{:.1f} km", "Reducción": "{:.1%}"}), hide_index=True, use_container_width=True)
    fig, axes = plt.subplots(1, 3, figsize=(14, 5))
    posiciones = {"A": (0.0, 0.0), "B": (1.0, 0.0), "C": (1.0, 1.0), "D": (0.0, 1.0)}
    for ax, ciudad in zip(axes, aristas_base):
        todas = [(str(r["Nodo A"]), str(r["Nodo B"]), float(r["Distancia km"])) for _, r in tabla_aristas[tabla_aristas["Ciudad"] == ciudad].iterrows()]
        elegidas = {(min(a, b), max(a, b)) for a, b, _ in seleccion[ciudad]}
        for a, b, km in todas:
            x1, y1 = posiciones[a]
            x2, y2 = posiciones[b]
            elegido = (min(a, b), max(a, b)) in elegidas
            ax.plot([x1, x2], [y1, y2], color="#087f8c" if elegido else "#cbd5e1", linewidth=3 if elegido else 1, zorder=1)
            ax.text((x1+x2)/2, (y1+y2)/2 + .04, f"{km:g} km", fontsize=10, color="#173743")
        for nodo, (x, y) in posiciones.items():
            ax.scatter(x, y, s=430, color="#143c55", zorder=2)
            ax.text(x, y, nodo, ha="center", va="center", color="white", weight="bold", zorder=3)
        ax.set_title(f"{ciudad}\n{sum(e[2] for e in seleccion[ciudad]):.1f} km")
        ax.set_xlim(-.25, 1.25)
        ax.set_ylim(-.2, 1.25)
        ax.axis("off")
    fig.tight_layout()
    st.pyplot(fig, clear_figure=True, use_container_width=True)
    st.caption("Cada enlace se etiqueta con su longitud en km. Las líneas turquesa forman el árbol; las grises son alternativas no seleccionadas.")

