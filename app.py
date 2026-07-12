import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(
    page_title="Dark Kitchen | Gestión de Pedidos",
    page_icon="🍲",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# PALETA "SILK" — tokens del sistema de diseño generado en Stitch
# ---------------------------------------------------------------------------
PRIMARY = "#7C8CFB"
PRIMARY_DARK = "#4B57C9"
SECONDARY = "#F0F2F5"
TERTIARY = "#C58A00"
NEUTRAL = "#77767F"
WHITE = "#FFFFFF"
INK = "#1A1A1A"

ESTADOS = ["Pendiente", "En preparación", "Listo", "En camino", "Entregado"]
COLOR_ESTADO = {
    "Pendiente": "#F5C242",
    "En preparación": "#F2994A",
    "Listo": "#56B7F2",
    "En camino": "#9B6BE0",
    "Entregado": "#3FB27F",
}

# ---------------------------------------------------------------------------
# CSS GLOBAL
# ---------------------------------------------------------------------------
def inject_css():
    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Plus Jakarta Sans', sans-serif;
    }}
    .stApp {{ background-color: {WHITE}; }}
    section[data-testid="stSidebar"] {{ background-color: {SECONDARY}; }}
    h1, h2, h3 {{ font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 700; color: {INK}; }}

    .stButton > button {{
        background-color: {PRIMARY};
        color: white;
        border: none;
        border-radius: 10px;
        font-weight: 600;
        padding: 0.5rem 1.2rem;
    }}
    .stButton > button:hover {{ background-color: {PRIMARY_DARK}; color: white; }}

    .badge {{
        display: inline-block;
        padding: 4px 12px;
        border-radius: 999px;
        font-weight: 700;
        font-size: 0.78rem;
        color: white;
    }}
    .card {{
        background-color: {SECONDARY};
        border-radius: 14px;
        padding: 1rem 1.2rem;
        margin-bottom: 0.8rem;
        border: 1px solid #e3e5ea;
    }}
    .kpi {{
        background-color: {SECONDARY};
        border-radius: 14px;
        padding: 1rem;
        text-align: center;
    }}
    .kpi .value {{ font-size: 1.8rem; font-weight: 800; color: {PRIMARY_DARK}; }}
    .kpi .label {{ font-size: 0.85rem; color: {NEUTRAL}; font-weight: 600; }}

    .kds-card {{
        background-color: #1E1F26;
        color: white;
        border-radius: 14px;
        padding: 1rem;
        margin-bottom: 0.9rem;
        border-left: 8px solid {PRIMARY};
    }}
    .kds-card.alerta {{ border-left: 8px solid #E85C4A; background-color: #2A1618; }}
    .kds-title {{ font-size: 1.3rem; font-weight: 800; }}
    .kds-item {{ font-size: 1.05rem; font-weight: 500; }}
    </style>
    """, unsafe_allow_html=True)


def badge(estado):
    color = COLOR_ESTADO.get(estado, NEUTRAL)
    return f'<span class="badge" style="background-color:{color}">{estado}</span>'


# ---------------------------------------------------------------------------
# ESTADO INICIAL — simula base de datos en memoria (dura la sesión del navegador)
# ---------------------------------------------------------------------------
def init_state():
    if "inicializado" in st.session_state:
        return
    st.session_state.inicializado = True

    st.session_state.menu = [
        {"id": 1, "nombre": "Lomo Saltado", "categoria": "Platos de fondo", "precio": 22.0, "disponible": True, "emoji": "🥩"},
        {"id": 2, "nombre": "Ají de Gallina", "categoria": "Platos de fondo", "precio": 19.0, "disponible": True, "emoji": "🍛"},
        {"id": 3, "nombre": "Pollo a la Brasa 1/4", "categoria": "Platos de fondo", "precio": 18.0, "disponible": True, "emoji": "🍗"},
        {"id": 4, "nombre": "Ceviche Mixto", "categoria": "Entradas", "precio": 24.0, "disponible": True, "emoji": "🐟"},
        {"id": 5, "nombre": "Causa Limeña", "categoria": "Entradas", "precio": 14.0, "disponible": True, "emoji": "🥔"},
        {"id": 6, "nombre": "Chicha Morada 1L", "categoria": "Bebidas", "precio": 9.0, "disponible": True, "emoji": "🥤"},
        {"id": 7, "nombre": "Inca Kola 500ml", "categoria": "Bebidas", "precio": 6.0, "disponible": True, "emoji": "🧃"},
        {"id": 8, "nombre": "Suspiro a la Limeña", "categoria": "Postres", "precio": 10.0, "disponible": True, "emoji": "🍮"},
    ]
    st.session_state.next_menu_id = 9

    st.session_state.inventario = [
        {"insumo": "Pollo (kg)", "stock": 18.0, "minimo": 5},
        {"insumo": "Papa (kg)", "stock": 25.0, "minimo": 8},
        {"insumo": "Arroz (kg)", "stock": 30.0, "minimo": 10},
        {"insumo": "Limón (kg)", "stock": 4.0, "minimo": 5},
        {"insumo": "Ají amarillo (kg)", "stock": 6.0, "minimo": 3},
        {"insumo": "Pescado (kg)", "stock": 9.0, "minimo": 4},
    ]

    st.session_state.repartidores = [
        {"nombre": "Carlos Mamani", "estado": "Disponible"},
        {"nombre": "Ana Torres", "estado": "Disponible"},
        {"nombre": "Luis Quispe", "estado": "Disponible"},
    ]

    st.session_state.usuarios = [
        {"nombre": "Guillermo Llamoja", "rol": "Administrador", "correo": "guillermo@darkkitchen.pe"},
        {"nombre": "Eduardo Rodriguez", "rol": "Administrador", "correo": "eduardo@darkkitchen.pe"},
        {"nombre": "Cocina Turno 1", "rol": "Cocinero", "correo": "cocina1@darkkitchen.pe"},
    ]

    st.session_state.mermas = []
    st.session_state.pedidos = []
    st.session_state.next_pedido_id = 1001
    st.session_state.carrito = []
    st.session_state.cliente_nombre = "Cliente Demo"


def ahora():
    return datetime.now()


def calcular_costo_envio(distancia_km):
    # RN-05: Costo = S/ 5.00 + S/ 1.50 por kilómetro adicional
    return round(5.0 + max(0, distancia_km - 1) * 1.5, 2)


def crear_pedido(cliente, items, direccion, distancia_km, metodo_pago):
    subtotal = sum(i["precio"] * i["cantidad"] for i in items)
    envio = calcular_costo_envio(distancia_km)
    pedido = {
        "id": st.session_state.next_pedido_id,
        "cliente": cliente,
        "items": items,
        "direccion": direccion,
        "distancia_km": distancia_km,
        "subtotal": subtotal,
        "envio": envio,
        "total": round(subtotal + envio, 2),
        "metodo_pago": metodo_pago,
        "estado": "Pendiente",
        "repartidor": None,
        "creado": ahora(),
        "historial": [("Pendiente", ahora())],
    }
    st.session_state.pedidos.append(pedido)
    st.session_state.next_pedido_id += 1
    return pedido


def avanzar_estado(pedido, nuevo_estado):
    pedido["estado"] = nuevo_estado
    pedido["historial"].append((nuevo_estado, ahora()))
    if nuevo_estado == "En camino" and pedido["repartidor"]:
        for r in st.session_state.repartidores:
            if r["nombre"] == pedido["repartidor"]:
                r["estado"] = "Ocupado"
    if nuevo_estado == "Entregado" and pedido["repartidor"]:
        for r in st.session_state.repartidores:
            if r["nombre"] == pedido["repartidor"]:
                r["estado"] = "Disponible"


def minutos_desde(t):
    return (ahora() - t).total_seconds() / 60


# ---------------------------------------------------------------------------
# VISTA: CLIENTE  (RF-01, RF-02 consulta, RF-03, RF-04 seguimiento)
# ---------------------------------------------------------------------------
def vista_cliente():
    st.title("🍲 Dark Kitchen — Pedidos")

    with st.sidebar:
        st.markdown("### 👤 Tu cuenta")
        st.session_state.cliente_nombre = st.text_input("Nombre", value=st.session_state.cliente_nombre)

    tab_menu, tab_carrito, tab_seguimiento, tab_historial = st.tabs(
        ["🍽️ Menú", f"🛒 Carrito ({len(st.session_state.carrito)})", "📍 Seguimiento", "🧾 Historial"]
    )

    with tab_menu:
        categorias = sorted(set(p["categoria"] for p in st.session_state.menu))
        for cat in categorias:
            st.subheader(cat)
            platos_cat = [p for p in st.session_state.menu if p["categoria"] == cat]
            cols = st.columns(3)
            for i, plato in enumerate(platos_cat):
                with cols[i % 3]:
                    st.markdown(f"""
                    <div class="card">
                        <div style="font-size:2rem">{plato['emoji']}</div>
                        <b>{plato['nombre']}</b><br>
                        <span style="color:{NEUTRAL}">S/ {plato['precio']:.2f}</span>
                    </div>
                    """, unsafe_allow_html=True)
                    disabled = not plato["disponible"]
                    if st.button("Agregar" if plato["disponible"] else "Agotado", key=f"add_{plato['id']}", disabled=disabled):
                        existente = next((c for c in st.session_state.carrito if c["id"] == plato["id"]), None)
                        if existente:
                            existente["cantidad"] += 1
                        else:
                            st.session_state.carrito.append(
                                {"id": plato["id"], "nombre": plato["nombre"], "precio": plato["precio"], "cantidad": 1}
                            )
                        st.rerun()

    with tab_carrito:
        if not st.session_state.carrito:
            st.info("Tu carrito está vacío. Agrega platos desde el Menú.")
        else:
            for item in st.session_state.carrito:
                c1, c2, c3, c4 = st.columns([3, 1, 1, 1])
                c1.write(f"**{item['nombre']}**")
                item["cantidad"] = c2.number_input(
                    "Cant.", min_value=0, value=item["cantidad"], key=f"cant_{item['id']}", label_visibility="collapsed"
                )
                c3.write(f"S/ {item['precio']*item['cantidad']:.2f}")
                if c4.button("🗑️", key=f"del_{item['id']}"):
                    st.session_state.carrito = [c for c in st.session_state.carrito if c["id"] != item["id"]]
                    st.rerun()
            st.session_state.carrito = [c for c in st.session_state.carrito if c["cantidad"] > 0]

            subtotal = sum(i["precio"] * i["cantidad"] for i in st.session_state.carrito)
            st.divider()
            direccion = st.text_input("Dirección de entrega", "Av. Ejemplo 123, San Isidro")
            distancia = st.slider("Distancia estimada (km)", 0.5, 12.0, 3.0, 0.5)
            metodo_pago = st.radio("Método de pago", ["Tarjeta", "Yape/Plin", "Efectivo"], horizontal=True)
            envio = calcular_costo_envio(distancia)
            total = subtotal + envio

            st.markdown(f"""
            <div class="card">
              Subtotal: S/ {subtotal:.2f}<br>
              Costo de envío: S/ {envio:.2f}<br>
              <b>Total: S/ {total:.2f}</b>
            </div>
            """, unsafe_allow_html=True)

            if st.button("Confirmar y pagar pedido", type="primary"):
                items_copia = [dict(i) for i in st.session_state.carrito]
                pedido = crear_pedido(st.session_state.cliente_nombre, items_copia, direccion, distancia, metodo_pago)
                st.session_state.carrito = []
                st.success(f"✅ Pedido #{pedido['id']} confirmado. Pago procesado por {metodo_pago}.")
                st.rerun()

    with tab_seguimiento:
        pedidos_cliente = [
            p for p in st.session_state.pedidos
            if p["cliente"] == st.session_state.cliente_nombre and p["estado"] != "Entregado"
        ]
        if not pedidos_cliente:
            st.info("No tienes pedidos en curso.")
        for p in pedidos_cliente:
            st.markdown(f"#### Pedido #{p['id']}  {badge(p['estado'])}", unsafe_allow_html=True)
            idx = ESTADOS.index(p["estado"])
            st.progress((idx + 1) / len(ESTADOS))
            cols = st.columns(len(ESTADOS))
            for i, est in enumerate(ESTADOS):
                color = PRIMARY_DARK if i <= idx else NEUTRAL
                cols[i].markdown(f"<div style='text-align:center;font-size:0.75rem;color:{color}'>{est}</div>", unsafe_allow_html=True)
            if p["repartidor"]:
                st.caption(f"Repartidor asignado: {p['repartidor']}")
            st.divider()

    with tab_historial:
        pedidos_hist = [p for p in st.session_state.pedidos if p["cliente"] == st.session_state.cliente_nombre]
        if not pedidos_hist:
            st.info("Aún no has realizado pedidos.")
        for p in reversed(pedidos_hist):
            with st.expander(f"Pedido #{p['id']} — {p['creado'].strftime('%d/%m %H:%M')} — {p['estado']}"):
                for it in p["items"]:
                    st.write(f"- {it['cantidad']}x {it['nombre']} (S/ {it['precio']*it['cantidad']:.2f})")
                st.write(f"**Total: S/ {p['total']:.2f}**  |  Envío: S/ {p['envio']:.2f}  |  Pago: {p['metodo_pago']}")


# ---------------------------------------------------------------------------
# VISTA: COCINA / KDS  (RF-04, RN-01, RN-03 — alto contraste, RNF-04)
# ---------------------------------------------------------------------------
def vista_cocina():
    st.markdown(f"<h1 style='color:{INK}'>👨‍🍳 Monitor de Cocina (KDS)</h1>", unsafe_allow_html=True)
    if st.button("🔄 Actualizar"):
        st.rerun()

    activos = [p for p in st.session_state.pedidos if p["estado"] in ("Pendiente", "En preparación", "Listo")]
    col1, col2, col3 = st.columns(3)
    columnas = {"Pendiente": col1, "En preparación": col2, "Listo": col3}
    siguiente_estado = {"Pendiente": "En preparación", "En preparación": "Listo"}

    for estado, col in columnas.items():
        with col:
            st.markdown(f"### {badge(estado)}", unsafe_allow_html=True)
            pedidos_estado = [p for p in activos if p["estado"] == estado]
            if not pedidos_estado:
                st.caption("Sin pedidos")
            for p in pedidos_estado:
                mins = minutos_desde(p["creado"])
                alerta = mins > 25
                clase = "kds-card alerta" if alerta else "kds-card"
                items_html = "".join(f"<div class='kds-item'>• {it['cantidad']}x {it['nombre']}</div>" for it in p["items"])
                st.markdown(f"""
                <div class="{clase}">
                    <div class="kds-title">Pedido #{p['id']} {'⚠️' if alerta else ''}</div>
                    <div>{items_html}</div>
                    <div style="margin-top:6px;font-size:0.85rem;opacity:0.8">⏱ {int(mins)} min</div>
                </div>
                """, unsafe_allow_html=True)
                if estado in siguiente_estado:
                    if st.button(f"➡ Marcar '{siguiente_estado[estado]}'", key=f"kds_{p['id']}"):
                        avanzar_estado(p, siguiente_estado[estado])
                        st.rerun()


# ---------------------------------------------------------------------------
# VISTA: REPARTIDOR  (RF-05, RF-06, RN-02)
# ---------------------------------------------------------------------------
def vista_repartidor():
    st.title("🛵 App de Repartidor")
    nombres = [r["nombre"] for r in st.session_state.repartidores]
    repartidor_actual = st.selectbox("Repartidor conectado", nombres)

    st.subheader("Pedidos listos para asignar")
    listos_sin_asignar = [p for p in st.session_state.pedidos if p["estado"] == "Listo" and not p["repartidor"]]
    if not listos_sin_asignar:
        st.info("No hay pedidos listos por asignar en este momento.")
    for p in listos_sin_asignar:
        st.markdown(f"""
        <div class="card">
        <b>Pedido #{p['id']}</b><br>
        📍 {p['direccion']} ({p['distancia_km']} km)<br>
        Total: S/ {p['total']:.2f}
        </div>
        """, unsafe_allow_html=True)
        if st.button(f"Aceptar pedido #{p['id']}", key=f"aceptar_{p['id']}"):
            p["repartidor"] = repartidor_actual
            st.rerun()

    st.subheader("Mis entregas en curso")
    mias = [p for p in st.session_state.pedidos if p["repartidor"] == repartidor_actual and p["estado"] in ("Listo", "En camino")]
    if not mias:
        st.caption("No tienes entregas asignadas.")
    for p in mias:
        st.markdown(f"#### Pedido #{p['id']}  {badge(p['estado'])}", unsafe_allow_html=True)
        st.write(f"📍 {p['direccion']}")
        c1, _ = st.columns(2)
        if p["estado"] == "Listo":
            if c1.button("🚴 Iniciar entrega (En camino)", key=f"camino_{p['id']}"):
                avanzar_estado(p, "En camino")
                st.rerun()
        if p["estado"] == "En camino":
            if c1.button("✅ Confirmar entrega", key=f"entregado_{p['id']}"):
                avanzar_estado(p, "Entregado")
                st.rerun()
        st.divider()


# ---------------------------------------------------------------------------
# VISTA: ADMINISTRADOR  (RF-02, gestión, reportes — OBN-01..04)
# ---------------------------------------------------------------------------
def vista_administrador():
    st.title("📊 Panel de Administración")
    tabs = st.tabs(["Dashboard", "Menú", "Inventario", "Asignaciones", "Usuarios", "Reportes"])

    # --- Dashboard ---
    with tabs[0]:
        hoy = ahora().date()
        pedidos_hoy = [p for p in st.session_state.pedidos if p["creado"].date() == hoy]
        entregados_hoy = [p for p in pedidos_hoy if p["estado"] == "Entregado"]
        ventas_hoy = sum(p["total"] for p in entregados_hoy)

        tiempos_prep = []
        for p in st.session_state.pedidos:
            hist = dict(p["historial"])
            if "Pendiente" in hist and "Listo" in hist:
                tiempos_prep.append((hist["Listo"] - hist["Pendiente"]).total_seconds() / 60)
        tiempo_prom = sum(tiempos_prep) / len(tiempos_prep) if tiempos_prep else 0

        entregas_totales = [p for p in st.session_state.pedidos if p["estado"] == "Entregado"]
        a_tiempo = 0
        for p in entregas_totales:
            hist = dict(p["historial"])
            if "Pendiente" in hist and "Entregado" in hist:
                total_min = (hist["Entregado"] - hist["Pendiente"]).total_seconds() / 60
                if total_min <= 30:
                    a_tiempo += 1
        pct_a_tiempo = (a_tiempo / len(entregas_totales) * 100) if entregas_totales else 0
        costo_mermas = sum(m["costo"] for m in st.session_state.mermas)

        k1, k2, k3, k4 = st.columns(4)
        for col, val, label in [
            (k1, f"S/ {ventas_hoy:.2f}", "Ventas del día"),
            (k2, f"{tiempo_prom:.0f} min", "Tiempo prom. preparación"),
            (k3, f"{pct_a_tiempo:.0f}%", "Entregas a tiempo (≤30min)"),
            (k4, f"S/ {costo_mermas:.2f}", "Mermas registradas"),
        ]:
            col.markdown(f"<div class='kpi'><div class='value'>{val}</div><div class='label'>{label}</div></div>", unsafe_allow_html=True)

        st.divider()
        st.subheader("Pedidos activos")
        activos = [p for p in st.session_state.pedidos if p["estado"] != "Entregado"]
        if activos:
            df = pd.DataFrame([{
                "ID": p["id"], "Cliente": p["cliente"], "Estado": p["estado"],
                "Total": p["total"], "Repartidor": p["repartidor"] or "—"
            } for p in activos])
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.caption("No hay pedidos activos.")

    # --- Menú ---
    with tabs[1]:
        st.subheader("Gestión de menú")
        with st.expander("➕ Agregar nuevo plato"):
            c1, c2, c3, c4 = st.columns(4)
            nombre = c1.text_input("Nombre del plato")
            categoria = c2.selectbox("Categoría", ["Entradas", "Platos de fondo", "Bebidas", "Postres"])
            precio = c3.number_input("Precio (S/)", min_value=0.0, step=0.5)
            emoji = c4.text_input("Emoji", "🍽️")
            if st.button("Guardar plato"):
                if nombre:
                    st.session_state.menu.append({
                        "id": st.session_state.next_menu_id, "nombre": nombre, "categoria": categoria,
                        "precio": precio, "disponible": True, "emoji": emoji
                    })
                    st.session_state.next_menu_id += 1
                    st.success(f"'{nombre}' agregado al menú.")
                    st.rerun()

        for plato in st.session_state.menu:
            c1, c2, c3, c4, c5 = st.columns([3, 2, 2, 2, 2])
            c1.write(f"{plato['emoji']} **{plato['nombre']}**")
            c2.write(plato["categoria"])
            c3.write(f"S/ {plato['precio']:.2f}")
            plato["disponible"] = c4.toggle("Disponible", value=plato["disponible"], key=f"disp_{plato['id']}")
            if c5.button("Eliminar", key=f"elim_{plato['id']}"):
                st.session_state.menu = [m for m in st.session_state.menu if m["id"] != plato["id"]]
                st.rerun()

    # --- Inventario ---
    with tabs[2]:
        st.subheader("Inventario de insumos")
        for i, ins in enumerate(st.session_state.inventario):
            c1, c2, c3, c4 = st.columns([3, 2, 2, 2])
            c1.write(f"**{ins['insumo']}**")
            ins["stock"] = c2.number_input("Stock", min_value=0.0, value=float(ins["stock"]), key=f"stock_{i}")
            if ins["stock"] <= ins["minimo"]:
                c3.markdown(f"<span style='color:#E85C4A;font-weight:700'>⚠ Bajo mínimo ({ins['minimo']})</span>", unsafe_allow_html=True)
            else:
                c3.markdown("<span style='color:#3FB27F'>OK</span>", unsafe_allow_html=True)
            if c4.button("Registrar merma", key=f"merma_{i}"):
                st.session_state[f"mostrar_merma_{i}"] = True
            if st.session_state.get(f"mostrar_merma_{i}"):
                cant = st.number_input(f"Cantidad de merma — {ins['insumo']}", min_value=0.0, key=f"mermacant_{i}")
                costo = st.number_input("Costo estimado (S/)", min_value=0.0, key=f"mermacosto_{i}")
                if st.button("Confirmar merma", key=f"mermaconfirm_{i}"):
                    st.session_state.mermas.append({"fecha": ahora(), "insumo": ins["insumo"], "cantidad": cant, "costo": costo})
                    ins["stock"] = max(0, ins["stock"] - cant)
                    st.session_state[f"mostrar_merma_{i}"] = False
                    st.rerun()

    # --- Asignaciones ---
    with tabs[3]:
        st.subheader("Asignación de repartidores")
        st.write("Repartidores")
        st.dataframe(pd.DataFrame(st.session_state.repartidores), use_container_width=True, hide_index=True)

        st.write("Pedidos listos sin repartidor asignado")
        listos = [p for p in st.session_state.pedidos if p["estado"] == "Listo" and not p["repartidor"]]
        if not listos:
            st.caption("No hay pedidos pendientes de asignación.")
        for p in listos:
            disponibles = [r["nombre"] for r in st.session_state.repartidores if r["estado"] == "Disponible"]
            c1, c2 = st.columns([3, 2])
            c1.write(f"Pedido #{p['id']} — {p['direccion']}")
            if disponibles:
                elegido = c2.selectbox("Asignar a", disponibles, key=f"asign_{p['id']}")
                if c2.button("Asignar", key=f"btnasign_{p['id']}"):
                    p["repartidor"] = elegido
                    st.rerun()
            else:
                c2.caption("Sin repartidores disponibles")

    # --- Usuarios ---
    with tabs[4]:
        st.subheader("Gestión de usuarios y roles")
        with st.expander("➕ Agregar usuario"):
            c1, c2, c3 = st.columns(3)
            nombre_u = c1.text_input("Nombre completo")
            rol_u = c2.selectbox("Rol", ["Administrador", "Cocinero", "Repartidor", "Cliente"])
            correo_u = c3.text_input("Correo")
            if st.button("Guardar usuario"):
                if nombre_u:
                    st.session_state.usuarios.append({"nombre": nombre_u, "rol": rol_u, "correo": correo_u})
                    st.rerun()
        st.dataframe(pd.DataFrame(st.session_state.usuarios), use_container_width=True, hide_index=True)

    # --- Reportes ---
    with tabs[5]:
        st.subheader("Reportes de ventas")
        entregados = [p for p in st.session_state.pedidos if p["estado"] == "Entregado"]
        if entregados:
            df = pd.DataFrame([{"Fecha": p["creado"].strftime("%d/%m"), "Total": p["total"]} for p in entregados])
            st.bar_chart(df.groupby("Fecha")["Total"].sum())
        else:
            st.info("Aún no hay pedidos entregados para reportar.")


# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------
def main():
    init_state()
    inject_css()

    st.sidebar.markdown("## 🍲 Dark Kitchen")
    st.sidebar.caption("Sistema de Gestión de Pedidos y Entregas")
    rol = st.sidebar.radio("Selecciona tu rol", ["Cliente", "Cocina (KDS)", "Repartidor", "Administrador"])
    st.sidebar.divider()
    st.sidebar.caption("Prototipo académico — RUP / UML\nUPN · Modelamiento y Análisis de Software")

    if rol == "Cliente":
        vista_cliente()
    elif rol == "Cocina (KDS)":
        vista_cocina()
    elif rol == "Repartidor":
        vista_repartidor()
    elif rol == "Administrador":
        vista_administrador()


if __name__ == "__main__":
    main()
