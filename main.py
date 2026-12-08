
import ast
import operator
from datetime import datetime

from kivy.app import App
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.utils import get_color_from_hex

OPERADORES = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
    ast.Mod: operator.mod,
}


def calcular_seguro(expresion):
    expresion = expresion.replace("×", "*")
    expresion = expresion.replace("÷", "/")
    expresion = expresion.replace("−", "-")
    expresion = expresion.replace(",", ".")

    arbol = ast.parse(expresion, mode="eval")

    def evaluar(nodo):
        if isinstance(nodo, ast.Expression):
            return evaluar(nodo.body)

        if isinstance(nodo, ast.Constant):
            if isinstance(nodo.value, (int, float)):
                return nodo.value

        if isinstance(nodo, ast.BinOp):
            if type(nodo.op) in OPERADORES:
                izquierda = evaluar(nodo.left)
                derecha = evaluar(nodo.right)

                if isinstance(nodo.op, ast.Pow) and abs(derecha) > 10:
                    raise ValueError("Exponente demasiado grande")

                resultado = OPERADORES[type(nodo.op)](
                    izquierda, derecha
                )

                if abs(resultado) > 1e100:
                    raise ValueError("Resultado demasiado grande")

                return resultado

        if isinstance(nodo, ast.UnaryOp):
            if type(nodo.op) in OPERADORES:
                return OPERADORES[type(nodo.op)](
                    evaluar(nodo.operand)
                )

        raise ValueError("Operación no permitida")

    return evaluar(arbol)


class CalculadoraApp(App):

    def build(self):

        self.title = "Mi Calculadora"
        Window.size = (420, 720)
        Window.clearcolor = get_color_from_hex("#101827")

        self.historial = []
        self.calculado = False

        principal = BoxLayout(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(10)
        )

        encabezado = BoxLayout(
            size_hint_y=None,
            height=dp(42)
        )

        titulo = Label(
            text="[b]CALCULADORA[/b]",
            markup=True,
            font_size="21sp",
            color="white"
        )

        encabezado.add_widget(titulo)

        borrar_historial = self.crear_boton(
            "Borrar historial", "#334155", 12
        )

        borrar_historial.size_hint_x = None
        borrar_historial.width = dp(125)

        borrar_historial.bind(
            on_release=self.limpiar_historial
        )

        encabezado.add_widget(borrar_historial)
        principal.add_widget(encabezado)

        self.pantalla = TextInput(
            text="",
            hint_text="0",
            multiline=False,
            halign="right",
            font_size="34sp",
            size_hint_y=None,
            height=dp(82),
            background_color=get_color_from_hex("#1E293B"),
            foreground_color=(1, 1, 1, 1),
            cursor_color=(0.2, 0.7, 1, 1)
        )

        principal.add_widget(self.pantalla)

        self.estado = Label(
            text="Ingresa una operación",
            size_hint_y=None,
            height=dp(25),
            font_size="12sp",
            color=(0.7, 0.7, 0.7, 1)
        )

        principal.add_widget(self.estado)

        teclas = [
            ["C", "⌫", "(", ")"],
            ["7", "8", "9", "÷"],
            ["4", "5", "6", "×"],
            ["1", "2", "3", "−"],
            ["0", ".", "%", "+"]
        ]

        cuadrilla = GridLayout(
            cols=4,
            spacing=dp(8),
            size_hint_y=0.48
        )

        for fila in teclas:
            for tecla in fila:

                color = "#334155"

                if tecla in ["÷", "×", "−", "+", "%"]:
                    color = "#0F766E"

                elif tecla in ["C", "⌫"]:
                    color = "#7C2D12"

                boton = self.crear_boton(tecla, color)

                boton.bind(
                    on_release=lambda instancia, valor=tecla:
                    self.presionar(valor)
                )

                cuadrilla.add_widget(boton)

        principal.add_widget(cuadrilla)

        igual = self.crear_boton("=", "#2563EB", 25)

        igual.size_hint_y = None
        igual.height = dp(58)

        igual.bind(on_release=self.calcular)

        principal.add_widget(igual)

        titulo_historial = Label(
            text="[b]HISTORIAL[/b]",
            markup=True,
            size_hint_y=None,
            height=dp(28),
            color=(1, 1, 1, 1)
        )

        principal.add_widget(titulo_historial)

        scroll = ScrollView(size_hint_y=0.25)

        self.lista_historial = GridLayout(
            cols=1,
            spacing=dp(4),
            size_hint_y=None
        )

        self.lista_historial.bind(
            minimum_height=self.lista_historial.setter("height")
        )

        scroll.add_widget(self.lista_historial)

        principal.add_widget(scroll)

        Window.bind(on_key_down=self.teclado)

        return principal

    def crear_boton(self, texto, color, tamano=20):

        return Button(
            text=texto,
            font_size=f"{tamano}sp",
            bold=True,
            background_normal="",
            background_color=get_color_from_hex(color),
            color=(1, 1, 1, 1)
        )

    def presionar(self, valor):

        actual = self.pantalla.text

        if valor == "C":

            self.pantalla.text = ""
            self.estado.text = "Pantalla limpiada"
            self.calculado = False

        elif valor == "⌫":

            self.pantalla.text = actual[:-1]
            self.calculado = False

        else:

            if self.calculado and valor not in [
                "+", "−", "×", "÷", "%"
            ]:
                actual = ""

            self.pantalla.text = actual + valor
            self.calculado = False
            self.estado.text = ""

    def calcular(self, *args):

        expresion = self.pantalla.text.strip()

        if not expresion:
            self.estado.text = "Ingresa una operación"
            return

        try:

            resultado = calcular_seguro(expresion)

            if isinstance(resultado, float) and resultado.is_integer():
                resultado = int(resultado)

            resultado = str(
                f"{resultado:.12g}"
                if isinstance(resultado, float)
                else resultado
            )

            self.agregar_historial(expresion, resultado)

            self.pantalla.text = resultado
            self.estado.text = "Resultado calculado"

            self.calculado = True

        except ZeroDivisionError:

            self.estado.text = "Error: división para cero"

        except (SyntaxError, ValueError, TypeError, OverflowError):

            self.estado.text = "Operación inválida"

    def agregar_historial(self, expresion, resultado):

        hora = datetime.now().strftime("%H:%M:%S")

        self.historial.insert(0, {
            "expresion": expresion,
            "resultado": resultado,
            "hora": hora
        })

        fila = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(48),
            padding=dp(8),
            spacing=dp(6)
        )

        texto = Label(
            text=f"{expresion} = [b]{resultado}[/b]  {hora}",
            markup=True,
            color=(0.8, 0.8, 0.8, 1)
        )

        fila.add_widget(texto)

        usar = self.crear_boton("Usar", "#475569", 12)

        usar.size_hint_x = None
        usar.width = dp(58)

        usar.bind(
            on_release=lambda instancia:
            self.recuperar(expresion)
        )

        fila.add_widget(usar)

        self.lista_historial.add_widget(fila, index=0)

    def recuperar(self, expresion):

        self.pantalla.text = expresion
        self.calculado = False
        self.estado.text = "Operación recuperada"

    def limpiar_historial(self, *args):

        self.historial.clear()
        self.lista_historial.clear_widgets()

        self.estado.text = "Historial borrado"

    def teclado(self, window, key, scancode, codepoint, modifiers):

        if key in (13, 271):
            self.calcular()
            return True

        if key == 27:
            self.pantalla.text = ""
            return True

        if key == 8:
            self.presionar("⌫")
            return True

        return False


if __name__ == "__main__":
    CalculadoraApp().run()
