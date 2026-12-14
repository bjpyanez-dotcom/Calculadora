import ast
import operator
import re
from kivy.app import App
from kivy.core.window import Window
from kivy.graphics import Color, Line
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.utils import get_color_from_hex

# Paleta Formal Ejecutiva con Acentos Vivos
COLORES = {
    "fondo": "#F1F5F9",          # Gris claro corporativo
    "panel": "#FFFFFF",          # Blanco puro para contraste
    "borde": "#CBD5E1",          # Borde sutil profesional
    "texto_oscuro": "#0F172A",   # Azul marino muy oscuro (legibilidad)
    "texto_suave": "#64748B",    # Gris pizarra para subtítulos
    "blanco": "#FFFFFF",
    # Botones
    "btn_numero": "#FFFFFF",     # Números limpios
    "btn_operador": "#2563EB",   # Azul cobalto vivo
    "btn_igual": "#10B981",      # Verde esmeralda vibrante
    "btn_borrar": "#F43F5E",     # Coral/Carmesí vivo
    "btn_funcion": "#E2E8F0",    # Gris neutro para %, ±
}

OPERADORES_AST = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


class Calculadora(App):
    def build(self):
        self.title = "Calculadora Ejecutiva"
        Window.clearcolor = get_color_from_hex(COLORES["fondo"])
        Window.size = (420, 740)
        Window.bind(on_key_down=self.on_teclado)

        self.expresion = ""
        self.calculado_reciente = False

        principal = BoxLayout(orientation="vertical", padding=18, spacing=12)

        # 1. Encabezado formal (5%)
        header_app = BoxLayout(orientation="horizontal", size_hint=(1, 0.05))
        titulo = Label(
            text="CALCULADORA FINANCIERA",
            font_size=16,
            bold=True,
            halign="left",
            color=get_color_from_hex(COLORES["texto_oscuro"]),
        )
        titulo.bind(size=lambda inst, val: setattr(inst, "text_size", val))

        badge = Label(
            text="ESTÁNDAR",
            font_size=12,
            bold=True,
            halign="right",
            color=get_color_from_hex(COLORES["btn_operador"]),
        )
        badge.bind(size=lambda inst, val: setattr(inst, "text_size", val))

        header_app.add_widget(titulo)
        header_app.add_widget(badge)
        principal.add_widget(header_app)

        # 2. Pantalla con marco definido (15%)
        self.pantalla = TextInput(
            text="0",
            font_size=40,
            font_name="Roboto-Bold",
            foreground_color=get_color_from_hex(COLORES["texto_oscuro"]),
            background_normal="",
            background_color=get_color_from_hex(COLORES["panel"]),
            readonly=True,
            halign="right",
            multiline=False,
            padding=[18, 22, 18, 12],
            size_hint=(1, 0.15),
        )
        self.agregar_borde(self.pantalla, COLORES["borde"], grosor=1.2)
        principal.add_widget(self.pantalla)

        # 3. Cuadrícula de botones (45%)
        botones_grid = GridLayout(cols=4, spacing=8, size_hint=(1, 0.45))

        distribucion = [
            ("C", "btn_borrar", "blanco", False),
            ("⌫", "btn_borrar", "blanco", False),
            ("%", "btn_funcion", "texto_oscuro", True),
            ("/", "btn_operador", "blanco", False),

            ("7", "btn_numero", "texto_oscuro", True),
            ("8", "btn_numero", "texto_oscuro", True),
            ("9", "btn_numero", "texto_oscuro", True),
            ("*", "btn_operador", "blanco", False),

            ("4", "btn_numero", "texto_oscuro", True),
            ("5", "btn_numero", "texto_oscuro", True),
            ("6", "btn_numero", "texto_oscuro", True),
            ("-", "btn_operador", "blanco", False),

            ("1", "btn_numero", "texto_oscuro", True),
            ("2", "btn_numero", "texto_oscuro", True),
            ("3", "btn_numero", "texto_oscuro", True),
            ("+", "btn_operador", "blanco", False),

            ("±", "btn_funcion", "texto_oscuro", True),
            ("0", "btn_numero", "texto_oscuro", True),
            (".", "btn_numero", "texto_oscuro", True),
            ("=", "btn_igual", "blanco", False),
        ]

        for texto, bg_key, fg_key, con_borde in distribucion:
            boton = Button(
                text=texto,
                font_size=24,
                bold=True,
                background_normal="",
                background_color=get_color_from_hex(COLORES[bg_key]),
                color=get_color_from_hex(COLORES[fg_key]),
            )
            if con_borde:
                self.agregar_borde(boton, COLORES["borde"], grosor=1)
            boton.bind(on_press=self.presionar)
            botones_grid.add_widget(boton)

        principal.add_widget(botones_grid)

        # 4. Encabezado del historial (6%)
        encabezado = BoxLayout(orientation="horizontal", size_hint=(1, 0.06))

        titulo_historial = Label(
            text="REGISTRO DE OPERACIONES",
            font_size=14,
            bold=True,
            halign="left",
            color=get_color_from_hex(COLORES["texto_suave"]),
        )
        titulo_historial.bind(size=lambda inst, val: setattr(inst, "text_size", val))

        btn_limpiar = Button(
            text="Limpiar todo",
            font_size=14,
            bold=True,
            size_hint=(0.32, 1),
            background_normal="",
            background_color=get_color_from_hex(COLORES["btn_funcion"]),
            color=get_color_from_hex(COLORES["texto_oscuro"]),
        )
        self.agregar_borde(btn_limpiar, COLORES["borde"], grosor=1)
        btn_limpiar.bind(on_press=self.limpiar_historial)

        encabezado.add_widget(titulo_historial)
        encabezado.add_widget(btn_limpiar)
        principal.add_widget(encabezado)

        # 5. Contenedor del historial ampliado (29%)
        self.historial = GridLayout(cols=1, spacing=6, size_hint_y=None)
        self.historial.bind(minimum_height=self.historial.setter("height"))

        self.scroll = ScrollView(size_hint=(1, 0.29), bar_width=6)
        self.scroll.add_widget(self.historial)
        principal.add_widget(self.scroll)

        return principal

    # --- Helper visual para dibujar bordes finos ---
    def agregar_borde(self, widget, hex_color, grosor=1):
        def actualizar_borde(inst, _):
            inst.canvas.after.clear()
            with inst.canvas.after:
                Color(*get_color_from_hex(hex_color))
                Line(rectangle=(inst.x, inst.y, inst.width, inst.height), width=grosor)

        widget.bind(pos=actualizar_borde, size=actualizar_borde)

    # --- Evaluación matemática segura ---
    def calcular(self, expresion):
        if len(expresion) > 60:
            raise ValueError("Expresión demasiado larga")

        def evaluar(nodo):
            if isinstance(nodo, ast.Constant) and isinstance(nodo.value, (int, float)):
                return nodo.value
            if isinstance(nodo, ast.BinOp) and type(nodo.op) in OPERADORES_AST:
                return OPERADORES_AST[type(nodo.op)](
                    evaluar(nodo.left), evaluar(nodo.right)
                )
            if isinstance(nodo, ast.UnaryOp) and type(nodo.op) in OPERADORES_AST:
                return OPERADORES_AST[type(nodo.op)](evaluar(nodo.operand))
            raise ValueError("Expresión no válida")

        arbol = ast.parse(expresion, mode="eval")
        return evaluar(arbol.body)

    # --- Lógica de entrada ---
    def procesar_entrada(self, texto):
        if self.pantalla.text in ("Error", "División entre 0"):
            self.expresion = ""

        if texto == "C":
            self.expresion = ""
            self.calculado_reciente = False
        elif texto == "⌫":
            self.expresion = self.expresion[:-1]
            self.calculado_reciente = False
        elif texto == "±":
            self.cambiar_signo()
        elif texto == "=":
            self.ejecutar_calculo()
            return
        else:
            self.agregar_caracter(texto)

        self.actualizar_pantalla()

    def agregar_caracter(self, char):
        operadores = "+-*/%"
        if self.calculado_reciente and char not in operadores:
            self.expresion = ""
        self.calculado_reciente = False

        if not self.expresion and char in "+*/%":
            return

        if self.expresion and self.expresion[-1] in "+-*/" and char in "+-*/":
            self.expresion = self.expresion[:-1] + char
            return

        if char == ".":
            ultimo_numero = re.split(r"[+\-*/%]", self.expresion)[-1]
            if "." in ultimo_numero:
                return
            if not ultimo_numero:
                char = "0."

        self.expresion += char

    def cambiar_signo(self):
        if not self.expresion:
            return
        match = re.search(r"(-?\d+\.?\d*)$", self.expresion)
        if match:
            num = match.group(1)
            inicio = match.start(1)
            nuevo = num[1:] if num.startswith("-") else f"-{num}"
            self.expresion = self.expresion[:inicio] + nuevo

    def ejecutar_calculo(self):
        if not self.expresion:
            return
        try:
            exp_limpia = self.expresion.rstrip("+-*/.")
            exp_eval = exp_limpia.replace("%", "/100")
            resultado = self.calcular(exp_eval)

            if isinstance(resultado, float):
                resultado = int(resultado) if resultado.is_integer() else round(resultado, 8)

            res_formateado = f"{resultado:,}"
            exp_formateada = self.formatear_visual(exp_limpia)
            self.agregar_historial(f"{exp_formateada}  =  {res_formateado}", str(resultado))
            self.expresion = str(resultado)
            self.calculado_reciente = True
            self.actualizar_pantalla()

        except ZeroDivisionError:
            self.pantalla.text = "División entre 0"
            self.expresion = ""
        except Exception:
            self.pantalla.text = "Error"
            self.expresion = ""

    def formatear_visual(self, expr):
        def reemplazar_num(match):
            num_str = match.group(0)
            if "." in num_str:
                entero, decimal = num_str.split(".", 1)
                return f"{int(entero):,}.{decimal}" if entero else f"0.{decimal}"
            return f"{int(num_str):,}"

        return re.sub(r"\d+\.?\d*", reemplazar_num, expr)

    def actualizar_pantalla(self):
        texto_mostrar = self.formatear_visual(self.expresion) if self.expresion else "0"
        self.pantalla.font_size = 26 if len(texto_mostrar) > 14 else 40
        self.pantalla.text = texto_mostrar

    # --- Eventos ---
    def presionar(self, boton):
        self.procesar_entrada(boton.text)

    def on_teclado(self, window, key, scancode, codepoint, modifiers):
        teclas = {13: "=", 271: "=", 8: "⌫", 27: "C"}
        if key in teclas:
            self.procesar_entrada(teclas[key])
            return True
        if codepoint in "0123456789+-*/.%":
            self.procesar_entrada(codepoint)
            return True
        return False

    # --- Historial más grande y legible ---
    def agregar_historial(self, operacion, valor_resultado):
        item = Button(
            text=operacion,
            font_size=18,
            bold=True,
            color=get_color_from_hex(COLORES["texto_oscuro"]),
            background_normal="",
            background_color=get_color_from_hex(COLORES["panel"]),
            size_hint_y=None,
            height=46,
            halign="left",
            padding=[14, 0],
        )
        self.agregar_borde(item, COLORES["borde"], grosor=1)
        item.bind(size=lambda inst, val: setattr(inst, "text_size", val))
        item.bind(on_press=lambda _: self.cargar_desde_historial(valor_resultado))

        self.historial.add_widget(item, index=len(self.historial.children))
        self.scroll.scroll_y = 1

    def cargar_desde_historial(self, valor):
        self.expresion = valor
        self.calculado_reciente = False
        self.actualizar_pantalla()

    def limpiar_historial(self, _):
        self.historial.clear_widgets()


if __name__ == "__main__":
    Calculadora().run()