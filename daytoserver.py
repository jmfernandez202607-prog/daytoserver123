"""
Asistente de portapapeles para tareas y estudio (version rapida).
Copia una pregunta (Ctrl+C) y la respuesta aparece en streaming.
Al copiar otra cosa, la pregunta y respuesta anteriores se borran.

Instalacion:
    py -m pip install requests pyperclip anthropic

Para compilar con el logo tambien en el Administrador de tareas:
    pyinstaller --onefile --windowed --icon=logo.ico daytoserver.py
"""

import json
import os
import sys
import threading
import tkinter as tk
from tkinter import ttk

import pyperclip
import requests

# ---------------- LOGO (incrustado, no necesita archivos) ----------------
ICONO_64 = (
    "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"
    "vf4H43pQkNFpQacAAAAASUVORK5CYII="
)
ICONO_32 = (
    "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"
    "iiqdFgWf7wAAAABJRU5ErkJggg=="
)


def poner_icono(root):
    """Pone el logo en la ventana y en la barra de tareas."""
    try:
        grande = tk.PhotoImage(data=ICONO_64)
        chico = tk.PhotoImage(data=ICONO_32)
        root.iconphoto(True, grande, chico)
        root._iconos = (grande, chico)   # evita que Python los borre de memoria
    except Exception:
        pass


def id_de_aplicacion():
    """Hace que Windows use el logo propio en la barra de tareas."""
    if sys.platform != "win32":
        return
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
            "daytoserver.app")
    except Exception:
        pass
# -------------------------------------------------------------------------


# ---------------- CONFIGURACION ----------------
PROVEEDOR = "groq"              # "ollama", "groq" o "anthropic"
MODELO_OLLAMA = "llama3.2"      # prueba "llama3.2:1b" para ir aun mas rapido
MODELO_ANTHROPIC = "claude-haiku-5-5"   # el mas rapido de Claude
URL_OLLAMA = "http://localhost:11434/api/chat"

# Groq (gratis, sin instalar nada). Pega tu clave aqui o ponla en la variable GROQ_API_KEY
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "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")
MODELO_GROQ = "openai/gpt-oss-120b"   # grande. Mas rapido: "openai/gpt-oss-20b" (los Llama ya los retiro Groq)
URL_GROQ = "https://api.groq.com/openai/v1/chat/completions"
INTERVALO_MS = 500
MIN_CARACTERES = 8
COPIAR_RESPUESTA = True   # copia la respuesta al portapapeles al terminar

# La ventana arranca oculta. En Windows, Ctrl+Alt+D la muestra / la oculta.

# Tema: "auto" = se adapta al modo claro/oscuro de Windows (y cambia solo si
# tu cambias el modo). Tambien puedes forzar "oscuro" o "claro".
TEMA = "auto"

PALETAS = {
    "oscuro": dict(fondo="#000000", texto="#ffffff", pregunta="#9e9e9e",
                   respuesta="#ffffff", estado="#757575",
                   scroll="#2a2a2a", scroll_activo="#444444"),
    "claro": dict(fondo="#ffffff", texto="#1a1a1a", pregunta="#5f6368",
                  respuesta="#1a1a1a", estado="#707070",
                  scroll="#c8c8c8", scroll_activo="#a0a0a0"),
}


def tema_sistema():
    """Devuelve 'claro' u 'oscuro' segun la configuracion de Windows."""
    try:
        import winreg
        with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize") as k:
            claro = winreg.QueryValueEx(k, "AppsUseLightTheme")[0]
        return "claro" if claro else "oscuro"
    except Exception:
        return "oscuro"
# -----------------------------------------------

SISTEMA_COMPLETO = (
    "Eres un tutor. El usuario te envia una pregunta de una tarea o de estudio. "
    "Responde en el idioma de la pregunta. Da SOLO la respuesta, sin explicacion, "
    "sin pasos y sin comentarios extra."
)
SISTEMA_CORTO = (
    "Responde en el idioma de la pregunta, SOLO la respuesta final en una frase. "
    "Sin explicacion."
)


class App:
    def __init__(self, root):
        self.root = root
        root.title("Daytoserver")
        poner_icono(root)
        root.geometry("560x440")

        self.barra = tk.Frame(root)
        self.barra.pack(fill="x", padx=8, pady=(8, 0))
        self.estado = tk.Label(self.barra, text="Copia una pregunta para empezar...",
                               anchor="w")
        self.estado.pack(side="left", fill="x", expand=True)

        self.corto = tk.BooleanVar(value=True)
        self.check = tk.Checkbutton(self.barra, text="Respuesta corta",
                                    variable=self.corto)
        self.check.pack(side="right")

        self.estilo = ttk.Style()
        self.estilo.theme_use("clam")

        self.marco = tk.Frame(root)
        self.marco.pack(fill="both", expand=True, padx=8, pady=8)
        scroll = ttk.Scrollbar(self.marco, style="Tema.Vertical.TScrollbar")
        scroll.pack(side="right", fill="y")
        self.caja = tk.Text(
            self.marco, wrap="word", font=("Segoe UI", 11),
            relief="flat", borderwidth=0, highlightthickness=0,
            padx=10, pady=10, yscrollcommand=scroll.set)
        self.caja.pack(side="left", fill="both", expand=True)
        scroll.config(command=self.caja.yview)

        self.cliente_anthropic = None
        if PROVEEDOR == "anthropic":
            import anthropic
            self.cliente_anthropic = anthropic.Anthropic()

        self.peticion_actual = 0
        self.respuesta = ""
        self.ultimo = pyperclip.paste()
        self.root.update()
        self.aplicar_tema()
        self.root.withdraw()   # oculta del todo: ni ventana ni icono en la barra de tareas
        if sys.platform == "win32":
            threading.Thread(target=self.hotkey_global, daemon=True).start()
        self.root.after(INTERVALO_MS, self.revisar)

    # ---------- ventana oculta / atajo ----------
    def alternar_ventana(self):
        """Muestra u oculta la ventana sin detener la lectura del portapapeles."""
        if self.root.state() == "withdrawn":
            self.root.deiconify()
            self.root.lift()
            self.root.focus_force()
        else:
            self.root.withdraw()

    def hotkey_global(self):
        """Ctrl+Alt+D recupera la ventana en Windows (sin librerias extra)."""
        import ctypes
        from ctypes import wintypes

        user32 = ctypes.windll.user32
        WM_HOTKEY = 0x0312
        MOD_ALT = 0x0001
        MOD_CONTROL = 0x0002
        VK_D = 0x44
        if not user32.RegisterHotKey(None, 1, MOD_CONTROL | MOD_ALT, VK_D):
            return
        mensaje = wintypes.MSG()
        while user32.GetMessageW(ctypes.byref(mensaje), None, 0, 0) > 0:
            if mensaje.message == WM_HOTKEY and mensaje.wParam == 1:
                self.root.after(0, self.alternar_ventana)
            user32.TranslateMessage(ctypes.byref(mensaje))
            user32.DispatchMessageW(ctypes.byref(mensaje))

    # ---------- tema (se adapta a Windows) ----------
    def detectar_tema(self):
        return TEMA if TEMA in PALETAS else tema_sistema()

    def aplicar_tema(self):
        self.tema_actual = self.detectar_tema()
        p = PALETAS[self.tema_actual]
        f = p["fondo"]
        self.root.configure(bg=f)
        self.barra.configure(bg=f)
        self.marco.configure(bg=f)
        self.estado.configure(bg=f, fg=p["estado"])
        self.check.configure(bg=f, fg=p["texto"], selectcolor=f,
                             activebackground=f, activeforeground=p["texto"])
        self.estilo.configure("Tema.Vertical.TScrollbar",
                              background=p["scroll"], troughcolor=f,
                              bordercolor=f, arrowcolor=p["texto"],
                              lightcolor=p["scroll"], darkcolor=p["scroll"])
        self.estilo.map("Tema.Vertical.TScrollbar",
                        background=[("active", p["scroll_activo"])])
        self.caja.configure(bg=f, fg=p["texto"], insertbackground=p["texto"])
        self.caja.tag_configure("pregunta", foreground=p["pregunta"],
                                font=("Segoe UI", 11, "bold"))
        self.caja.tag_configure("respuesta", foreground=p["respuesta"])
        self.barra_titulo(self.tema_actual == "oscuro")

    def barra_titulo(self, oscuro):
        """Ajusta la barra de titulo de la ventana al tema (Windows 10/11)."""
        if sys.platform != "win32":
            return
        try:
            import ctypes
            self.root.update_idletasks()
            hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id())
            dwm = ctypes.windll.dwmapi

            def poner(atributo, valor):
                v = ctypes.c_int(valor)
                dwm.DwmSetWindowAttribute(hwnd, atributo, ctypes.byref(v),
                                          ctypes.sizeof(v))

            poner(20, int(oscuro))                  # modo oscuro de la barra
            poner(19, int(oscuro))                  # Windows 10 antiguo
            poner(35, 0x000000 if oscuro else -1)   # color de la barra (-1 = el de Windows)
            poner(34, 0x000000 if oscuro else -1)   # borde
            poner(36, 0xFFFFFF if oscuro else -1)   # texto del titulo
            ctypes.windll.user32.SetWindowPos(hwnd, 0, 0, 0, 0, 0, 0x37)  # redibujar
        except Exception:
            pass

    # ---------- deteccion del portapapeles ----------
    def revisar(self):
        self.ciclos = getattr(self, "ciclos", 0) + 1
        if self.ciclos % 4 == 0 and self.detectar_tema() != self.tema_actual:
            self.aplicar_tema()      # el usuario cambio el modo claro/oscuro de Windows
        try:
            actual = pyperclip.paste()
        except Exception:
            actual = self.ultimo

        if actual != self.ultimo:
            self.ultimo = actual
            # Al copiar algo nuevo, se borra lo anterior y se cancela la respuesta en curso
            self.limpiar()
            if len(actual.strip()) >= MIN_CARACTERES:
                self.consultar(actual.strip())

        self.root.after(INTERVALO_MS, self.revisar)

    def limpiar(self):
        self.peticion_actual += 1   # invalida cualquier respuesta en curso
        self.caja.delete("1.0", "end")
        self.estado.config(text="Copia una pregunta para empezar...")

    def consultar(self, pregunta):
        self.peticion_actual += 1
        id_peticion = self.peticion_actual
        self.estado.config(text="Pensando...")
        self.escribir(f"{pregunta}\n\n", id_peticion, "pregunta")
        sistema = SISTEMA_CORTO if self.corto.get() else SISTEMA_COMPLETO
        self.respuesta = ""
        threading.Thread(target=self.generar,
                         args=(pregunta, sistema, id_peticion),
                         daemon=True).start()

    # ---------- generacion en streaming ----------
    def generar(self, pregunta, sistema, id_peticion):
        try:
            if PROVEEDOR == "anthropic":
                self.stream_anthropic(pregunta, sistema, id_peticion)
            elif PROVEEDOR == "groq":
                self.stream_groq(pregunta, sistema, id_peticion)
            else:
                self.stream_ollama(pregunta, sistema, id_peticion)
        except requests.exceptions.ConnectionError:
            self.enviar("\n[No pude conectar. Revisa tu internet o que Ollama este corriendo.]",
                        id_peticion)
        except Exception as e:
            self.enviar(f"\n[Error: {e}]", id_peticion)
        self.root.after(0, self.fin, id_peticion)

    def stream_ollama(self, pregunta, sistema, id_peticion):
        cuerpo = {
            "model": MODELO_OLLAMA,
            "stream": True,
            "keep_alive": "30m",
            "options": {"num_predict": 200 if self.corto.get() else 700},
            "messages": [
                {"role": "system", "content": sistema},
                {"role": "user", "content": pregunta},
            ],
        }
        with requests.post(URL_OLLAMA, json=cuerpo, stream=True, timeout=300) as r:
            r.raise_for_status()
            for linea in r.iter_lines():
                if id_peticion != self.peticion_actual:
                    return  # llego algo nuevo, cortar esta
                if not linea:
                    continue
                trozo = json.loads(linea).get("message", {}).get("content", "")
                if trozo:
                    self.enviar(trozo, id_peticion)

    def stream_groq(self, pregunta, sistema, id_peticion):
        cabeceras = {"Authorization": f"Bearer {GROQ_API_KEY}"}
        cuerpo = {
            "model": MODELO_GROQ,
            "stream": True,
            "max_tokens": 1000 if self.corto.get() else 2000,
            "reasoning_effort": "low",     # piensa poco = responde rapido
            "include_reasoning": False,    # no mostrar el razonamiento
            "messages": [
                {"role": "system", "content": sistema},
                {"role": "user", "content": pregunta},
            ],
        }
        with requests.post(URL_GROQ, headers=cabeceras, json=cuerpo,
                           stream=True, timeout=60) as r:
            if r.status_code == 401:
                self.enviar("\n[Clave de Groq invalida. Revisa GROQ_API_KEY.]", id_peticion)
                return
            if r.status_code == 429:
                self.enviar("\n[Limite gratis de Groq alcanzado. Espera un momento.]",
                            id_peticion)
                return
            if r.status_code != 200:
                self.enviar(f"\n[Error {r.status_code} de Groq: {r.text[:300]}]", id_peticion)
                return
            for linea in r.iter_lines():
                if id_peticion != self.peticion_actual:
                    return
                if not linea or not linea.startswith(b"data: "):
                    continue
                datos = linea[6:]
                if datos == b"[DONE]":
                    break
                delta = json.loads(datos)["choices"][0]["delta"].get("content")
                if delta:
                    self.enviar(delta, id_peticion)

    def stream_anthropic(self, pregunta, sistema, id_peticion):
        with self.cliente_anthropic.messages.stream(
            model=MODELO_ANTHROPIC,
            max_tokens=300 if self.corto.get() else 1000,
            system=sistema,
            messages=[{"role": "user", "content": pregunta}],
        ) as stream:
            for texto in stream.text_stream:
                if id_peticion != self.peticion_actual:
                    return
                self.enviar(texto, id_peticion)

    # ---------- interfaz ----------
    def enviar(self, texto, id_peticion):
        self.root.after(0, self.escribir, texto, id_peticion, "respuesta")

    def escribir(self, texto, id_peticion, etiqueta):
        # Ignora texto de una peticion que ya fue reemplazada o borrada
        if id_peticion != self.peticion_actual:
            return
        if etiqueta == "respuesta":
            self.respuesta += texto
        self.caja.insert("end", texto, etiqueta)
        self.caja.see("end")

    def fin(self, id_peticion):
        if id_peticion != self.peticion_actual:
            return
        texto = self.respuesta.strip()
        if COPIAR_RESPUESTA and texto and not texto.startswith("["):
            try:
                pyperclip.copy(texto)
                self.ultimo = texto   # evita que se tome como una pregunta nueva
                self.estado.config(text="Listo. Respuesta copiada (Ctrl+V).")
                return
            except Exception:
                pass
        self.estado.config(text="Listo. Copia otra pregunta cuando quieras.")


if __name__ == "__main__":
    id_de_aplicacion()
    ventana = tk.Tk()
    App(ventana)
    ventana.mainloop()
