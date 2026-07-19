# Inventario SAONA — Nueva versión

## Qué cambió

**Estética**
- Rediseño completo con **CustomTkinter**, una librería que da esquinas redondeadas, botones suaves y look plano estilo iOS (nada de bordes cuadrados de Tkinter clásico).
- 3 pestañas tipo "segmented control" de iOS: **Resumen**, **Inventario** e **Historial**.
- Tarjetas de resumen a color (Base de caja, Vendido hoy, Ventas hoy, Productos).

**Sin stock**
- Se eliminó por completo el manejo de cantidades/stock. Cada producto ahora solo tiene **nombre** y **precio**.
- Al vender, solo se pide cuántas unidades vendiste (para calcular el total), sin validar contra ningún inventario.

**Caja**
- En la pestaña **Resumen** puedes ingresar la **base de caja** (dinero inicial del día).
- Botón **Guardar / Actualizar**: crea la base o la edita si ya existe.
- Botón **Eliminar base**: la borra (con confirmación).

**Ventas**
- En la pestaña **Inventario**, cada producto tiene su propio botón **Vendido**.
- Al hacer clic pide la cantidad vendida, muestra una alerta de confirmación con el total, y si confirmas:
  - suma el monto al **total vendido del día** (tarjeta "Vendido hoy", se actualiza sola),
  - queda guardado en el historial con fecha y hora.

**Historial**
- Pestaña **Historial**: lista con fecha y hora de cada evento — creación/edición/eliminación de la base de caja y cada venta registrada (producto, cantidad, monto).

## Archivos de datos
- `inventario.json` — tus productos (nombre y precio, sin stock). Ya incluye el producto que tenías.
- `caja.json` — la base de caja actual (se crea solo al guardar la primera vez).
- `historial.json` — el registro histórico (se crea solo al primer evento).

Todos se guardan en la misma carpeta donde está `main.py`.

## Cómo ejecutarla

1. Instala la librería de interfaz (solo una vez):
   ```
   pip install customtkinter
   ```
2. Corre la app:
   ```
   python main.py
   ```

## Cómo generar el .exe (sin necesitar Windows)

Los `.exe` de Windows solo se pueden compilar en Windows. Si estás en Linux (como Arch), la forma más fácil es dejar que **GitHub lo compile por ti gratis**, usando el workflow que ya viene incluido en `.github/workflows/build-exe.yml`.

### Pasos (todo desde el navegador, sin usar git en la terminal):

1. Crea una cuenta gratis en [github.com](https://github.com) si no tienes una.
2. Crea un repositorio nuevo (botón verde "New"), puede ser privado o público.
3. Dentro del repo, usa el botón **"Add file" → "Upload files"** y arrastra TODOS los archivos de esta carpeta (`main.py`, `inventario.json`, `requirements.txt`, y la carpeta `.github` completa). Haz commit.
4. Ve a la pestaña **"Actions"** del repositorio. Debería aparecer un workflow llamado "Generar .exe" corriendo automáticamente (tarda 1-2 minutos). Si no arrancó solo, dale clic y luego "Run workflow".
5. Cuando termine (ícono verde ✅), entra a esa ejecución y baja hasta **"Artifacts"**. Ahí vas a poder descargar `Inventario-SAONA-exe.zip`, que contiene tu `Inventario SAONA.exe` ya compilado para Windows.
6. Copia ese `.exe` junto con `inventario.json` a la misma carpeta cuando lo vayas a usar (los demás archivos de datos se crean solos).

### Alternativa: compilarlo tú mismo en Windows
Si en algún momento tienes acceso a una máquina con Windows:

```
pip install pyinstaller customtkinter
pyinstaller --noconfirm --onefile --windowed --name "Inventario SAONA" main.py
```

El .exe quedará en la carpeta `dist/`.
