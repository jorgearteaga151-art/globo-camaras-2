import curses
import math
import random
import time
import webbrowser
import html
import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import Request, urlopen

# Continentes simplificados: (longitud, latitud)
TIERRA = [
    # Norteamérica
    [(-168,66),(-140,70),(-95,72),(-80,70),(-55,52),(-70,43),(-81,31),(-80,25),
     (-90,30),(-97,26),(-97,18),(-87,21),(-83,9),(-78,8),(-105,20),(-124,40),
     (-130,55),(-165,55)],
    # Sudamérica
    [(-78,8),(-60,10),(-35,-6),(-40,-22),(-58,-38),(-68,-55),(-75,-48),(-71,-18),(-81,-5)],
    # África
    [(-17,21),(-6,36),(10,37),(32,31),(43,12),(51,12),(40,-5),(35,-24),(20,-35),
     (12,-17),(9,4),(-8,4),(-17,15)],
    # Europa y Asia
    [(-9,37),(-9,44),(-2,48),(8,58),(20,70),(70,73),(105,77),(170,70),(180,65),
     (142,54),(130,42),(122,31),(108,20),(105,9),(98,8),(92,22),(80,8),(72,20),
     (57,25),(60,22),(43,12),(32,31),(27,37),(23,37),(13,45),(3,43),(-5,36)],
    # Australia
    [(114,-22),(130,-12),(142,-11),(153,-27),(146,-39),(130,-32),(115,-34)],
    # Groenlandia
    [(-55,60),(-20,70),(-18,82),(-60,82),(-68,76)],
]

INCLINACION = math.radians(20)
COS_T, SEN_T = math.cos(INCLINACION), math.sin(INCLINACION)


def es_tierra(lon, lat):
    if lat < -70:  # Antártida
        return True
    for poligono in TIERRA:
        dentro = False
        j = len(poligono) - 1
        for i in range(len(poligono)):
            xi, yi = poligono[i]
            xj, yj = poligono[j]
            if (yi > lat) != (yj > lat):
                if lon < (xj - xi) * (lat - yi) / (yj - yi) + xi:
                    dentro = not dentro
            j = i
        if dentro:
            return True
    return False


def escribir(pantalla, y, x, texto, estilo=0):
    try:
        pantalla.addstr(y, x, texto, estilo)
    except curses.error:
        pass  # la ventana es muy pequeña


ARCHIVO_CLAVE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "windy_clave.txt")
CLAVE = ""


def leer_clave():
    if os.path.exists(ARCHIVO_CLAVE):
        with open(ARCHIVO_CLAVE, encoding="utf-8") as f:
            return f.read().strip()
    print("Necesitas una clave gratis de camaras (Webcams API): https://api.windy.com/keys")
    clave = input("Pega tu clave y presiona Enter: ").strip()
    with open(ARCHIVO_CLAVE, "w", encoding="utf-8") as f:
        f.write(clave)
    return clave


def pedir(parametros):
    url = "https://api.windy.com/webcams/api/v3/webcams?" + parametros
    with urlopen(Request(url, headers={"x-windy-api-key": CLAVE}), timeout=15) as r:
        return json.load(r)


TIPOS = {"": "", "bosque": "forest", "ciudad": "city,square"}


def camara_al_azar(tipo=""):
    orden = (f"sortKey={random.choice(['popularity', 'createdOn'])}"
             f"&sortDirection={random.choice(['asc', 'desc'])}")
    if TIPOS.get(tipo):
        orden += f"&categories={TIPOS[tipo]}&categoryOperation=or"
    total = min(pedir(f"limit=1&{orden}").get("total", 0), 1001)
    for _ in range(5):
        if not total:
            break
        datos = pedir(f"limit=1&offset={random.randrange(total)}&include=player,location&{orden}")
        for camara in datos.get("webcams", []):
            reproductor = camara.get("player") or {}
            video = reproductor.get("live") or reproductor.get("day")
            if isinstance(video, str) and video.startswith("https://"):
                lugar = camara.get("location") or {}
                nombre = f"{camara.get('title', '')} - {lugar.get('country', '')}"
                return nombre, video
    raise ValueError("No se encontro una camara, intenta otra vez")


PAGINA = """<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Mi Globo de Camaras</title>
<style>
body{margin:0;height:100vh;display:flex;flex-direction:column;background:#000;color:#d8ffe0;font-family:Consolas,monospace}
header{display:flex;gap:12px;justify-content:space-between;align-items:center;padding:8px 12px}
a{color:#3ddc84}iframe{flex:1;border:0;width:100%}
</style></head><body>
<header><span>__NOMBRE__</span><a href="/">Cualquiera</a><a href="/?tipo=bosque">Bosque</a>
<a href="/?tipo=ciudad">Centro de ciudad</a>
<a href="https://www.windy.com/webcams" target="_blank">Camaras: windy.com</a></header>
<div style="background:#5a4300;color:#ffe9a8;padding:6px 12px">ADVERTENCIA: solo camaras publicas. No las uses para vigilar, seguir o grabar personas.</div>
__VIDEO__</body></html>"""


class Pagina(BaseHTTPRequestHandler):
    def do_GET(self):
        ruta, _, tipo = self.path.partition("?tipo=")
        if ruta != "/" or tipo not in TIPOS:
            self.send_error(404)
            return
        try:
            nombre, video = camara_al_azar(tipo)
            marco = f'<iframe src="{html.escape(video)}" allow="autoplay; fullscreen" allowfullscreen></iframe>'
        except Exception as error:
            nombre = f"No se pudo cargar la camara: {error}"
            marco = "<p>Revisa tu internet y tu clave (archivo windy_clave.txt).</p>"
        pagina = PAGINA.replace("__NOMBRE__", html.escape(nombre)).replace("__VIDEO__", marco)
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(pagina.encode("utf-8"))

    def log_message(self, *args):
        pass  # no ensuciar la pantalla de CMD


def iniciar_servidor():
    servidor = ThreadingHTTPServer(("127.0.0.1", 8765), Pagina)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()


def animacion(pantalla):
    alto, ancho = pantalla.getmaxyx()
    cx, cy = ancho // 2, alto // 2
    # mira que se cierra sobre el objetivo
    for r in range(min(alto // 2 - 2, 12), 0, -1):
        pantalla.erase()
        for g in range(0, 360, 6):
            a = math.radians(g)
            escribir(pantalla, cy + round(r * math.sin(a)), cx + round(r * 2 * math.cos(a)),
                     "*", curses.color_pair(1))
        escribir(pantalla, cy, cx, "+", curses.color_pair(3))
        escribir(pantalla, 1, 2, "BUSCANDO CAMARA PUBLICA AL AZAR...", curses.A_BOLD)
        pantalla.refresh()
        time.sleep(0.1)
    for p in range(0, 101, 4):
        barra = "#" * (p // 4) + "-" * (25 - p // 4)
        escribir(pantalla, cy + 2, max(0, cx - 16), f"[{barra}] {p}%", curses.color_pair(1))
        pantalla.refresh()
        time.sleep(0.05)
    time.sleep(0.5)


def abrir(pantalla, tipo=""):
    animacion(pantalla)
    curses.flushinp()
    webbrowser.open("http://localhost:8765/" + (f"?tipo={tipo}" if tipo else ""))
    return "Camara al azar abierta en tu navegador"


def dibujar(pantalla, giro, mensaje):
    pantalla.erase()
    alto, ancho = pantalla.getmaxyx()
    radio = max(5, min((alto - 6) // 2, (ancho - 4) // 4))
    cx, cy = radio * 2 + 2, radio + 1

    for fila in range(-radio, radio + 1):
        for col in range(-radio * 2, radio * 2 + 1):
            nx, ny = col / (radio * 2), -fila / radio
            d = nx * nx + ny * ny
            if d > 1:
                continue
            z = math.sqrt(1 - d)
            y = ny * COS_T + z * SEN_T
            z2 = -ny * SEN_T + z * COS_T
            lat = math.degrees(math.asin(max(-1, min(1, y))))
            lon = (math.degrees(math.atan2(nx, z2)) + giro + 180) % 360 - 180
            if es_tierra(lon, lat):
                escribir(pantalla, cy + fila, cx + col, "#", curses.color_pair(1))
            else:
                escribir(pantalla, cy + fila, cx + col, ".", curses.color_pair(2))

    escribir(pantalla, alto - 3, 1, "Clic en el mundo o Enter: azar | B: bosque | C: ciudad | Flechas | Espacio: pausa | Q: salir")
    escribir(pantalla, alto - 2, 1, mensaje, curses.color_pair(3))
    pantalla.refresh()
    return cx, cy, radio


def advertencia(pantalla):
    lineas = [
        "!!!  ADVERTENCIA  !!!",
        "",
        "Este programa solo muestra camaras PUBLICAS.",
        "Entrar a camaras privadas sin permiso es un delito.",
        "No lo uses para vigilar, seguir o grabar personas.",
        "",
        "Presiona S para aceptar o cualquier otra tecla para salir.",
    ]
    pantalla.erase()
    for i, linea in enumerate(lineas):
        escribir(pantalla, 2 + i, 2, linea, curses.color_pair(3) | curses.A_BOLD)
    pantalla.refresh()
    curses.flushinp()
    return pantalla.getch() in (ord("s"), ord("S"))


def main(pantalla):
    try:
        curses.curs_set(0)
    except curses.error:
        pass
    curses.start_color()
    curses.init_pair(1, curses.COLOR_GREEN, curses.COLOR_BLACK)
    curses.init_pair(2, curses.COLOR_BLUE, curses.COLOR_BLACK)
    curses.init_pair(3, curses.COLOR_YELLOW, curses.COLOR_BLACK)
    curses.mousemask(curses.ALL_MOUSE_EVENTS)
    curses.mouseinterval(0)
    if not advertencia(pantalla):
        return
    pantalla.nodelay(True)
    pantalla.keypad(True)

    giro, pausa, mensaje = -80.0, False, ""
    ultimo = time.time()

    while True:
        ahora = time.time()
        if not pausa:
            giro = (giro + (ahora - ultimo) * 12) % 360
        ultimo = ahora
        cx, cy, radio = dibujar(pantalla, giro, mensaje)

        tecla = pantalla.getch()
        while tecla != -1:
            if tecla in (ord("q"), ord("Q")):
                return
            elif tecla == ord(" "):
                pausa = not pausa
            elif tecla == curses.KEY_LEFT:
                giro -= 10
            elif tecla == curses.KEY_RIGHT:
                giro += 10
            elif tecla in (ord("b"), ord("B")):
                mensaje = abrir(pantalla, "bosque")
            elif tecla in (ord("c"), ord("C")):
                mensaje = abrir(pantalla, "ciudad")
            elif tecla in (10, 13, curses.KEY_ENTER):
                mensaje = abrir(pantalla)
            elif tecla == curses.KEY_MOUSE:
                try:
                    _, mx, my, _, boton = curses.getmouse()
                except curses.error:
                    boton = 0
                if boton & (curses.BUTTON1_PRESSED | curses.BUTTON1_CLICKED):
                    if ((mx - cx) / (radio * 2)) ** 2 + ((my - cy) / radio) ** 2 <= 1:
                        mensaje = abrir(pantalla)
            tecla = pantalla.getch()
        time.sleep(0.08)


CLAVE = leer_clave()
iniciar_servidor()
curses.wrapper(main)
