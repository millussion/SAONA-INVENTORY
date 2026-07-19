import customtkinter as ctk
from tkinter import messagebox
import json
import os
from datetime import date, datetime

# ================== ARCHIVOS ==================
ARCHIVO_INVENTARIO = "inventario.json"
ARCHIVO_CAJA = "caja.json"
ARCHIVO_HISTORIAL = "historial.json"

# ================== TEMA / COLORES ==================
ctk.set_appearance_mode("dark")

BG_MAIN = "#0b0f19"
BG_PANEL = "#161c2b"
BG_PANEL_2 = "#1c2436"
BG_INPUT = "#1f2937"

TEAL = "#14b8a6"
PURPLE = "#8b5cf6"
ORANGE = "#f97316"
PINK = "#ec4899"
GREEN = "#22c55e"
RED = "#ef4444"
AMBER = "#f0ad4e"

TEXTO = "#f1f5f9"
TEXTO_MUTED = "#94a3b8"
TEXTO_TENUE = "#64748b"

# Radios de esquina bien redondeados = look estilo iOS
R_CARD = 24
R_PANEL = 22
R_ROW = 18
R_BTN = 16
R_INPUT = 14

F_TITULO = ("Segoe UI", 22, "bold")
F_SUBTITULO = ("Segoe UI", 12)
F_LABEL = ("Segoe UI", 13)
F_LABEL_BOLD = ("Segoe UI", 13, "bold")
F_VALOR_TARJETA = ("Segoe UI", 24, "bold")
F_TITULO_TARJETA = ("Segoe UI", 11, "bold")
F_BOTON = ("Segoe UI", 12, "bold")
F_BOTON_CHICO = ("Segoe UI", 11, "bold")
F_FILA = ("Segoe UI", 13)
F_FILA_CHICA = ("Segoe UI", 10)


def oscurecer(color_hex, factor=0.85):
    color_hex = color_hex.lstrip("#")
    r, g, b = int(color_hex[0:2], 16), int(color_hex[2:4], 16), int(color_hex[4:6], 16)
    r, g, b = int(r * factor), int(g * factor), int(b * factor)
    return f"#{r:02x}{g:02x}{b:02x}"


# ================== PERSISTENCIA ==================
def cargar_json(archivo, valor_por_defecto):
    if os.path.exists(archivo):
        try:
            with open(archivo, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return valor_por_defecto
    return valor_por_defecto


def guardar_json(archivo, datos):
    with open(archivo, "w", encoding="utf-8") as f:
        json.dump(datos, f, indent=4, ensure_ascii=False)


def guardar_inventario():
    guardar_json(ARCHIVO_INVENTARIO, productos)


def guardar_caja():
    guardar_json(ARCHIVO_CAJA, caja)


def guardar_historial():
    guardar_json(ARCHIVO_HISTORIAL, historial)


def registrar_historial(tipo, descripcion, monto=None, producto=None, cantidad=None, precio_unitario=None):
    ahora = datetime.now()
    historial.append({
        "tipo": tipo,
        "descripcion": descripcion,
        "producto": producto,
        "cantidad": cantidad,
        "precio_unitario": precio_unitario,
        "monto": monto,
        "fecha": ahora.strftime("%Y-%m-%d"),
        "hora": ahora.strftime("%H:%M:%S"),
    })
    guardar_historial()


# ================== FORMATO ==================
def formatear_precio(valor):
    try:
        return "${:,.0f}".format(float(valor))
    except (ValueError, TypeError):
        return "$0"


def fecha_hoy():
    return date.today().strftime("%Y-%m-%d")


# ================== DATOS EN MEMORIA ==================
productos = cargar_json(ARCHIVO_INVENTARIO, [])
# Compatibilidad: si algún producto viejo trae "cantidad", se ignora/limpia.
for _p in productos:
    _p.pop("cantidad", None)

caja = cargar_json(ARCHIVO_CAJA, {"base": None, "fecha": None, "hora": None})
historial = cargar_json(ARCHIVO_HISTORIAL, [])

editando_producto = None  # referencia al dict del producto en edición (o None)


# ================== CALCULOS ==================
def total_vendido_hoy():
    hoy = fecha_hoy()
    return sum(
        h.get("monto") or 0
        for h in historial
        if h.get("tipo") == "venta" and h.get("fecha") == hoy
    )


def ventas_hoy_count():
    hoy = fecha_hoy()
    return sum(1 for h in historial if h.get("tipo") == "venta" and h.get("fecha") == hoy)


# ================== VENTANA PRINCIPAL ==================
ventana = ctk.CTk()
ventana.title("Inventario SAONA")
ventana.geometry("1250x760")
ventana.minsize(1000, 640)
ventana.configure(fg_color=BG_MAIN)


def boton(parent, texto, color, comando, ancho=140, alto=40, fuente=F_BOTON, texto_color="white"):
    return ctk.CTkButton(
        parent, text=texto, command=comando, fg_color=color, hover_color=oscurecer(color),
        corner_radius=R_BTN, width=ancho, height=alto, font=fuente, text_color=texto_color, cursor="hand2"
    )


def entrada(parent, ancho=260, placeholder=None):
    return ctk.CTkEntry(
        parent, width=ancho, height=38, corner_radius=R_INPUT, fg_color=BG_INPUT,
        border_width=0, text_color=TEXTO, placeholder_text=placeholder, font=F_LABEL
    )


# ================== ENCABEZADO SUPERIOR ==================
header = ctk.CTkFrame(ventana, fg_color="transparent")
header.pack(fill="x", padx=26, pady=(22, 6))

ctk.CTkLabel(header, text="🍹  Inventario SAONA", font=F_TITULO, text_color=TEXTO).pack(side="left")

lbl_fecha_actual = ctk.CTkLabel(header, font=F_SUBTITULO, text_color=TEXTO_MUTED)
lbl_fecha_actual.pack(side="right")


def actualizar_reloj():
    ahora = datetime.now()
    lbl_fecha_actual.configure(text=ahora.strftime("%A %d/%m/%Y  •  %H:%M"))
    ventana.after(1000 * 15, actualizar_reloj)


actualizar_reloj()

# ================== TABVIEW (PESTAÑAS ESTILO SEGMENTED CONTROL) ==================
tabview = ctk.CTkTabview(
    ventana, corner_radius=R_PANEL, fg_color=BG_PANEL,
    segmented_button_fg_color=BG_INPUT,
    segmented_button_selected_color=TEAL,
    segmented_button_selected_hover_color=TEAL,
    segmented_button_unselected_color=BG_INPUT,
    segmented_button_unselected_hover_color=BG_INPUT,
    text_color=TEXTO, text_color_disabled=TEXTO_MUTED,
)
tabview.pack(fill="both", expand=True, padx=22, pady=16)

tabview.add("📊  Resumen")
tabview.add("📦  Inventario")
tabview.add("🕒  Historial")

tab_resumen = tabview.tab("📊  Resumen")
tab_inventario = tabview.tab("📦  Inventario")
tab_historial = tabview.tab("🕒  Historial")


# ============================================================
#                        TAB RESUMEN
# ============================================================
tarjetas_frame = ctk.CTkFrame(tab_resumen, fg_color="transparent")
tarjetas_frame.pack(fill="x", padx=4, pady=(14, 20))
for i in range(4):
    tarjetas_frame.grid_columnconfigure(i, weight=1, uniform="tarjetas")

var_base_caja = ctk.StringVar(value="Sin definir")
var_vendido_hoy = ctk.StringVar(value="$0")
var_ventas_hoy = ctk.StringVar(value="0")
var_total_productos = ctk.StringVar(value="0")


def crear_tarjeta(parent, col, icono, titulo, variable, color, subtitulo):
    card = ctk.CTkFrame(parent, corner_radius=R_CARD, fg_color=color)
    card.grid(row=0, column=col, sticky="nsew", padx=8)

    top = ctk.CTkFrame(card, fg_color="transparent")
    top.pack(fill="x", padx=20, pady=(18, 0))
    ctk.CTkLabel(top, text=icono, font=("Segoe UI", 18), text_color="white").pack(side="left")
    ctk.CTkLabel(top, text=titulo, font=F_TITULO_TARJETA, text_color="white").pack(side="left", padx=(8, 0))

    ctk.CTkLabel(card, textvariable=variable, font=F_VALOR_TARJETA, text_color="white").pack(anchor="w", padx=20, pady=(10, 0))
    ctk.CTkLabel(card, text=subtitulo, font=("Segoe UI", 9), text_color="#f1f5f9").pack(anchor="w", padx=20, pady=(0, 18))


crear_tarjeta(tarjetas_frame, 0, "💰", "BASE DE CAJA", var_base_caja, TEAL, "Monto inicial del día")
crear_tarjeta(tarjetas_frame, 1, "🧾", "VENDIDO HOY", var_vendido_hoy, PURPLE, "Suma de ventas de hoy")
crear_tarjeta(tarjetas_frame, 2, "🛍️", "VENTAS HOY", var_ventas_hoy, ORANGE, "Cantidad de ventas registradas")
crear_tarjeta(tarjetas_frame, 3, "🗂️", "PRODUCTOS", var_total_productos, PINK, "Referencias registradas")

# --- Panel caja + últimas ventas ---
cuerpo_resumen = ctk.CTkFrame(tab_resumen, fg_color="transparent")
cuerpo_resumen.pack(fill="both", expand=True, padx=4)
cuerpo_resumen.grid_columnconfigure(0, weight=1, uniform="a")
cuerpo_resumen.grid_columnconfigure(1, weight=1, uniform="a")
cuerpo_resumen.grid_rowconfigure(0, weight=1)

# Panel caja
panel_caja = ctk.CTkFrame(cuerpo_resumen, corner_radius=R_PANEL, fg_color=BG_PANEL_2)
panel_caja.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

ctk.CTkLabel(panel_caja, text="Base de caja", font=F_LABEL_BOLD, text_color=TEXTO).pack(anchor="w", padx=22, pady=(20, 4))
ctk.CTkLabel(panel_caja, text="Define cuánto dinero hay disponible al iniciar el día.",
             font=F_SUBTITULO, text_color=TEXTO_MUTED, wraplength=320, justify="left").pack(anchor="w", padx=22)

lbl_estado_caja = ctk.CTkLabel(panel_caja, text="", font=("Segoe UI", 11), text_color=TEXTO_MUTED, wraplength=320, justify="left")
lbl_estado_caja.pack(anchor="w", padx=22, pady=(14, 8))

entry_caja = entrada(panel_caja, ancho=200, placeholder="Ej: 100000")
entry_caja.pack(anchor="w", padx=22, pady=(0, 14))

botones_caja = ctk.CTkFrame(panel_caja, fg_color="transparent")
botones_caja.pack(anchor="w", padx=22, pady=(0, 22))
boton(botones_caja, "Guardar / Actualizar", TEAL, lambda: guardar_base_caja(), ancho=190).grid(row=0, column=0, padx=(0, 10), pady=4)
boton(botones_caja, "Eliminar base", RED, lambda: eliminar_base_caja(), ancho=140).grid(row=0, column=1, pady=4)

# Panel últimas ventas
panel_ventas = ctk.CTkFrame(cuerpo_resumen, corner_radius=R_PANEL, fg_color=BG_PANEL_2)
panel_ventas.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

ctk.CTkLabel(panel_ventas, text="Últimas ventas", font=F_LABEL_BOLD, text_color=TEXTO).pack(anchor="w", padx=22, pady=(20, 12))
lista_ultimas_ventas = ctk.CTkFrame(panel_ventas, fg_color="transparent")
lista_ultimas_ventas.pack(fill="both", expand=True, padx=22, pady=(0, 18))


def refrescar_ultimas_ventas():
    for w in lista_ultimas_ventas.winfo_children():
        w.destroy()

    ventas = [h for h in historial if h.get("tipo") == "venta"]
    ventas = list(reversed(ventas))[:6]

    if not ventas:
        ctk.CTkLabel(lista_ultimas_ventas, text="Todavía no se ha registrado ninguna venta.",
                     font=F_SUBTITULO, text_color=TEXTO_MUTED).pack(anchor="w", pady=8)
        return

    for v in ventas:
        fila = ctk.CTkFrame(lista_ultimas_ventas, corner_radius=R_ROW, fg_color=BG_PANEL)
        fila.pack(fill="x", pady=4)
        ctk.CTkLabel(fila, text=f"{v.get('producto', '—')}  ×{v.get('cantidad', '')}",
                     font=F_LABEL, text_color=TEXTO).pack(side="left", padx=14, pady=10)
        ctk.CTkLabel(fila, text=v.get("hora", ""), font=F_FILA_CHICA, text_color=TEXTO_TENUE).pack(side="right", padx=14)
        ctk.CTkLabel(fila, text=formatear_precio(v.get("monto", 0)),
                     font=F_LABEL_BOLD, text_color=GREEN).pack(side="right", padx=6)


# ============================================================
#                       TAB INVENTARIO
# ============================================================
cuerpo_inv = ctk.CTkFrame(tab_inventario, fg_color="transparent")
cuerpo_inv.pack(fill="both", expand=True, pady=(14, 0))

# ---- IZQUIERDA: formulario ----
form_container = ctk.CTkFrame(cuerpo_inv, corner_radius=R_PANEL, fg_color=BG_PANEL_2, width=300)
form_container.pack(side="left", fill="y", padx=(0, 16))
form_container.pack_propagate(False)

form = ctk.CTkFrame(form_container, fg_color="transparent")
form.pack(fill="x", padx=22, pady=24)

lbl_modo_form = ctk.CTkLabel(form, text="Nuevo producto", font=F_LABEL_BOLD, text_color=TEXTO)
lbl_modo_form.pack(anchor="w", pady=(0, 16))


def crear_campo(texto, placeholder=None):
    ctk.CTkLabel(form, text=texto, text_color=TEXTO_MUTED, font=F_LABEL).pack(anchor="w", pady=(6, 4))
    entry = entrada(form, ancho=250, placeholder=placeholder)
    entry.pack(fill="x")
    return entry


entry_nombre = crear_campo("Nombre del producto", placeholder="Ej: Vive 100")
entry_precio = crear_campo("Precio", placeholder="Ej: 3000")

frame_btn_form = ctk.CTkFrame(form, fg_color="transparent")
frame_btn_form.pack(fill="x", pady=(20, 0))

btn_guardar_producto = boton(frame_btn_form, "Guardar", TEAL, lambda: guardar_producto(), ancho=118)
btn_guardar_producto.grid(row=0, column=0, padx=(0, 8), pady=4)
btn_cancelar_edicion = boton(frame_btn_form, "Cancelar", BG_INPUT, lambda: cancelar_edicion(), ancho=118)
btn_cancelar_edicion.grid(row=0, column=1, pady=4)
btn_cancelar_edicion.grid_remove()  # solo visible en modo edición

# ---- DERECHA: buscador + lista ----
panel_lista = ctk.CTkFrame(cuerpo_inv, fg_color="transparent")
panel_lista.pack(side="right", fill="both", expand=True)

buscador_frame = ctk.CTkFrame(panel_lista, fg_color="transparent")
buscador_frame.pack(fill="x", pady=(0, 14))

entry_buscar = entrada(buscador_frame, ancho=300, placeholder="🔍  Buscar producto...")
entry_buscar.pack(side="left")
boton(buscador_frame, "Mostrar todos", BG_INPUT, lambda: (entry_buscar.delete(0, "end"), renderizar_productos()),
      ancho=140).pack(side="left", padx=10)

# Lista de productos con scroll (redondeada, sin bordes cuadrados)
lista_productos_frame = ctk.CTkScrollableFrame(panel_lista, fg_color="transparent", corner_radius=R_PANEL)
lista_productos_frame.pack(fill="both", expand=True)


def renderizar_productos(filtro=None):
    for w in lista_productos_frame.winfo_children():
        w.destroy()

    datos = filtro if filtro is not None else productos

    if not datos:
        ctk.CTkLabel(lista_productos_frame, text="No hay productos para mostrar.",
                     font=F_SUBTITULO, text_color=TEXTO_MUTED).pack(pady=30)
        return

    for idx, p in enumerate(datos):
        color_fila = BG_PANEL_2 if idx % 2 == 0 else BG_PANEL
        fila = ctk.CTkFrame(lista_productos_frame, corner_radius=R_ROW, fg_color=color_fila)
        fila.pack(fill="x", pady=5)
        fila.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(fila, text=p["nombre"], font=F_FILA, text_color=TEXTO, anchor="w").grid(
            row=0, column=0, sticky="ew", padx=(18, 10), pady=14)
        ctk.CTkLabel(fila, text=formatear_precio(p["precio"]), font=F_LABEL_BOLD, text_color=TEXTO_MUTED).grid(
            row=0, column=1, padx=6)

        acciones = ctk.CTkFrame(fila, fg_color="transparent")
        acciones.grid(row=0, column=2, padx=(10, 14))

        boton(acciones, "Vendido", GREEN, lambda prod=p: vender_producto(prod), ancho=84, alto=32, fuente=F_BOTON_CHICO).grid(row=0, column=0, padx=3)
        boton(acciones, "Editar", AMBER, lambda prod=p: iniciar_edicion(prod), ancho=76, alto=32, fuente=F_BOTON_CHICO).grid(row=0, column=1, padx=3)
        boton(acciones, "Eliminar", RED, lambda prod=p: eliminar_producto(prod), ancho=84, alto=32, fuente=F_BOTON_CHICO).grid(row=0, column=2, padx=3)


# ============================================================
#                       TAB HISTORIAL
# ============================================================
resumen_hist = ctk.CTkFrame(tab_historial, fg_color="transparent")
resumen_hist.pack(fill="x", pady=(14, 14))

lbl_resumen_hist = ctk.CTkLabel(resumen_hist, font=F_LABEL_BOLD, text_color=TEXTO, justify="left")
lbl_resumen_hist.pack(anchor="w")

# Encabezado de columnas
encabezado_hist = ctk.CTkFrame(tab_historial, corner_radius=R_ROW, fg_color=BG_INPUT)
encabezado_hist.pack(fill="x", pady=(0, 8))
for i, ancho in enumerate([1, 1, 1.3, 3, 1]):
    encabezado_hist.grid_columnconfigure(i, weight=int(ancho * 10))

ctk.CTkLabel(encabezado_hist, text="FECHA", font=F_TITULO_TARJETA, text_color=TEXTO_MUTED).grid(row=0, column=0, sticky="w", padx=(18, 4), pady=10)
ctk.CTkLabel(encabezado_hist, text="HORA", font=F_TITULO_TARJETA, text_color=TEXTO_MUTED).grid(row=0, column=1, sticky="w")
ctk.CTkLabel(encabezado_hist, text="TIPO", font=F_TITULO_TARJETA, text_color=TEXTO_MUTED).grid(row=0, column=2, sticky="w")
ctk.CTkLabel(encabezado_hist, text="DETALLE", font=F_TITULO_TARJETA, text_color=TEXTO_MUTED).grid(row=0, column=3, sticky="w")
ctk.CTkLabel(encabezado_hist, text="MONTO", font=F_TITULO_TARJETA, text_color=TEXTO_MUTED).grid(row=0, column=4, sticky="w", padx=(0, 18))

lista_historial_frame = ctk.CTkScrollableFrame(tab_historial, fg_color="transparent", corner_radius=R_PANEL)
lista_historial_frame.pack(fill="both", expand=True)

COLOR_TIPO = {"venta": GREEN, "base": TEAL, "base_eliminada": RED}
ETIQUETA_TIPO = {"venta": "Venta", "base": "Base de caja", "base_eliminada": "Base eliminada"}


def renderizar_historial():
    for w in lista_historial_frame.winfo_children():
        w.destroy()

    if not historial:
        ctk.CTkLabel(lista_historial_frame, text="Todavía no hay movimientos registrados.",
                     font=F_SUBTITULO, text_color=TEXTO_MUTED).pack(pady=30)
    else:
        for idx, h in enumerate(reversed(historial)):
            color_fila = BG_PANEL_2 if idx % 2 == 0 else BG_PANEL
            tipo = h.get("tipo")
            fila = ctk.CTkFrame(lista_historial_frame, corner_radius=R_ROW, fg_color=color_fila)
            fila.pack(fill="x", pady=4)
            for i, ancho in enumerate([1, 1, 1.3, 3, 1]):
                fila.grid_columnconfigure(i, weight=int(ancho * 10))

            ctk.CTkLabel(fila, text=h.get("fecha", ""), font=F_FILA, text_color=TEXTO_MUTED).grid(row=0, column=0, sticky="w", padx=(18, 4), pady=12)
            ctk.CTkLabel(fila, text=h.get("hora", ""), font=F_FILA, text_color=TEXTO_MUTED).grid(row=0, column=1, sticky="w")
            ctk.CTkLabel(fila, text=ETIQUETA_TIPO.get(tipo, tipo), font=F_LABEL_BOLD, text_color=COLOR_TIPO.get(tipo, TEXTO)).grid(row=0, column=2, sticky="w")
            ctk.CTkLabel(fila, text=h.get("descripcion", ""), font=F_FILA, text_color=TEXTO, anchor="w").grid(row=0, column=3, sticky="ew", padx=(0, 10))
            monto = formatear_precio(h["monto"]) if h.get("monto") is not None else "—"
            ctk.CTkLabel(fila, text=monto, font=F_LABEL_BOLD, text_color=TEXTO).grid(row=0, column=4, sticky="w", padx=(0, 18))

    lbl_resumen_hist.configure(
        text=f"Base del día: {formatear_precio(caja['base']) if caja.get('base') is not None else 'Sin definir'}"
             f"      •      Vendido hoy: {formatear_precio(total_vendido_hoy())}"
    )


# ============================================================
#                    LOGICA DE PRODUCTOS
# ============================================================
def limpiar_formulario():
    entry_nombre.delete(0, "end")
    entry_precio.delete(0, "end")


def validar_formulario():
    nombre = entry_nombre.get().strip()
    precio_txt = entry_precio.get().strip()

    if not nombre:
        messagebox.showerror("Error", "El nombre es obligatorio")
        return None

    try:
        precio = float(precio_txt) if precio_txt else 0.0
    except ValueError:
        messagebox.showerror("Error", "El precio debe ser un número válido")
        return None

    if precio < 0:
        messagebox.showerror("Error", "El precio no puede ser negativo")
        return None

    return nombre, precio


def guardar_producto():
    global editando_producto

    datos = validar_formulario()
    if datos is None:
        return
    nombre, precio = datos

    if editando_producto is not None:
        editando_producto["nombre"] = nombre
        editando_producto["precio"] = precio
        editando_producto = None
        lbl_modo_form.configure(text="Nuevo producto")
        btn_cancelar_edicion.grid_remove()
    else:
        productos.append({"nombre": nombre, "precio": precio})

    guardar_inventario()
    limpiar_formulario()
    actualizar_todo()


def iniciar_edicion(producto):
    global editando_producto
    editando_producto = producto

    entry_nombre.delete(0, "end")
    entry_nombre.insert(0, producto["nombre"])
    entry_precio.delete(0, "end")
    entry_precio.insert(0, str(producto["precio"]))

    lbl_modo_form.configure(text=f"Editando: {producto['nombre']}")
    btn_cancelar_edicion.grid()


def cancelar_edicion():
    global editando_producto
    editando_producto = None
    limpiar_formulario()
    lbl_modo_form.configure(text="Nuevo producto")
    btn_cancelar_edicion.grid_remove()


def eliminar_producto(producto):
    confirmar = messagebox.askyesno(
        "Eliminar producto",
        f"¿Seguro que quieres eliminar '{producto['nombre']}' del inventario?"
    )
    if not confirmar:
        return

    productos.remove(producto)
    guardar_inventario()

    global editando_producto
    if editando_producto is producto:
        cancelar_edicion()

    actualizar_todo()


def vender_producto(producto):
    dialogo = ctk.CTkInputDialog(
        text=f"¿Cuántas unidades de '{producto['nombre']}' vendiste?",
        title="Registrar venta"
    )
    respuesta = dialogo.get_input()
    if respuesta is None:
        return
    respuesta = respuesta.strip()
    if not respuesta:
        return

    try:
        cantidad = int(respuesta)
        if cantidad <= 0:
            raise ValueError
    except ValueError:
        messagebox.showerror("Error", "Ingresa un número entero mayor a 0")
        return

    total = cantidad * producto["precio"]
    confirmar = messagebox.askyesno(
        "Confirmar venta",
        f"Vender {cantidad} x {producto['nombre']}\n"
        f"Precio unitario: {formatear_precio(producto['precio'])}\n"
        f"Total: {formatear_precio(total)}\n\n¿Confirmas la venta?"
    )
    if not confirmar:
        return

    registrar_historial(
        "venta",
        f"{cantidad} x {producto['nombre']}",
        monto=total,
        producto=producto["nombre"],
        cantidad=cantidad,
        precio_unitario=producto["precio"],
    )

    actualizar_todo()
    messagebox.showinfo("Venta registrada", "La venta se registró correctamente y el total del día fue actualizado.")


def buscar_productos(event=None):
    texto = entry_buscar.get().lower().strip()
    if not texto:
        renderizar_productos()
        return
    filtrados = [p for p in productos if texto in p["nombre"].lower()]
    renderizar_productos(filtrados)


entry_buscar.bind("<KeyRelease>", buscar_productos)


# ============================================================
#                    LOGICA DE CAJA
# ============================================================
def actualizar_estado_caja():
    if caja.get("base") is not None:
        lbl_estado_caja.configure(
            text=f"Base actual: {formatear_precio(caja['base'])}\nDefinida el {caja.get('fecha','')} a las {caja.get('hora','')}",
            text_color=TEAL
        )
        var_base_caja.set(formatear_precio(caja["base"]))
        entry_caja.delete(0, "end")
        entry_caja.insert(0, str(caja["base"]))
    else:
        lbl_estado_caja.configure(text="Todavía no has definido una base de caja.", text_color=TEXTO_MUTED)
        var_base_caja.set("Sin definir")


def guardar_base_caja():
    valor_txt = entry_caja.get().strip()
    if not valor_txt:
        messagebox.showerror("Error", "Ingresa un monto para la base de caja")
        return
    try:
        valor = float(valor_txt)
        if valor < 0:
            raise ValueError
    except ValueError:
        messagebox.showerror("Error", "El monto debe ser un número válido y positivo")
        return

    es_edicion = caja.get("base") is not None
    ahora = datetime.now()
    caja["base"] = valor
    caja["fecha"] = ahora.strftime("%Y-%m-%d")
    caja["hora"] = ahora.strftime("%H:%M:%S")
    guardar_caja()

    registrar_historial(
        "base",
        f"{'Base de caja actualizada' if es_edicion else 'Base de caja establecida'} en {formatear_precio(valor)}",
        monto=valor
    )

    actualizar_todo()
    messagebox.showinfo("Caja", "Base de caja guardada correctamente.")


def eliminar_base_caja():
    if caja.get("base") is None:
        messagebox.showinfo("Caja", "No hay ninguna base de caja definida.")
        return

    confirmar = messagebox.askyesno("Eliminar base de caja", "¿Seguro que quieres eliminar la base de caja actual?")
    if not confirmar:
        return

    registrar_historial("base_eliminada", f"Base de caja eliminada (era {formatear_precio(caja['base'])})")

    caja["base"] = None
    caja["fecha"] = None
    caja["hora"] = None
    guardar_caja()
    entry_caja.delete(0, "end")

    actualizar_todo()


# ============================================================
#                  ACTUALIZACION GENERAL
# ============================================================
def actualizar_todo():
    renderizar_productos()
    renderizar_historial()
    refrescar_ultimas_ventas()
    actualizar_estado_caja()

    var_vendido_hoy.set(formatear_precio(total_vendido_hoy()))
    var_ventas_hoy.set(str(ventas_hoy_count()))
    var_total_productos.set(str(len(productos)))


actualizar_todo()
ventana.mainloop()
