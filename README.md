# Sistema Web de Gestión de Pedidos y Entregas — Dark Kitchen

Prototipo funcional en Streamlit del proyecto RUP/UML (UPN — Modelamiento y Análisis de Software).
Implementa los 4 roles definidos en el documento (AS-01 a AS-04): **Cliente, Cocina (KDS), Repartidor
y Administrador**, en una sola app con selector de rol en la barra lateral.

Estilo visual aplicado según el sistema de diseño "Silk" generado en Stitch:
- Primario `#7C8CFB`, Secundario `#F0F2F5`, Terciario `#C58A00`, Neutral `#77767F`
- Tipografía Plus Jakarta Sans
- KDS de alto contraste (RNF-04) con alerta visual si un pedido supera 25 min (RN-03)

## Funcionalidades por rol

- **Cliente**: menú digital por categorías, carrito, cálculo de envío (RN-05: S/5.00 + S/1.50/km
  adicional), checkout, seguimiento de estado y historial de pedidos.
- **Cocina (KDS)**: tablero Kanban (Pendiente / En preparación / Listo), tiempo transcurrido y
  alerta a los 25 minutos.
- **Repartidor**: acepta pedidos listos, actualiza estado (En camino / Entregado).
- **Administrador**: dashboard de KPIs (ventas, tiempo promedio, % entregas a tiempo, mermas),
  gestión de menú, inventario, asignación de repartidores, usuarios y reportes de ventas.

## ⚠️ Alcance del prototipo

Los datos viven en `st.session_state` (memoria del navegador de cada sesión) para fines de
demostración académica. **No hay base de datos persistente**: si cierras o refrescas la pestaña
sin conservar la sesión, o si el servidor de Streamlit se reinicia, los datos vuelven a los
valores semilla. Para producción se recomienda backend con PostgreSQL, tal como se plantea en
la arquitectura del informe (sección VII.1).

## Cómo correrlo localmente

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Cómo publicarlo en Streamlit Community Cloud

1. Crea un repositorio en GitHub y sube estos 3 elementos tal cual están:
   - `app.py`
   - `requirements.txt`
   - `.streamlit/config.toml`
2. Entra a [share.streamlit.io](https://share.streamlit.io) con tu cuenta de GitHub.
3. Click en **"New app"** → selecciona el repositorio y la rama.
4. En **"Main file path"** escribe `app.py`.
5. Click en **"Deploy"**. En 1–2 minutos tendrás una URL pública tipo
   `https://tu-app.streamlit.app` para compartir en tu sustentación.
