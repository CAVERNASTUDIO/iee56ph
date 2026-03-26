import sys
import os
import ctypes
import numpy as np
import sympy as sp
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel, QPushButton, QLineEdit, QTextEdit,
    QHBoxLayout, QFileDialog, QMessageBox
)
from PyQt5.QtGui import QIcon
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

def _set_windows_app_id():
    if sys.platform.startswith("win"):
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("iee56ph.app")
        except Exception:
            pass

def _apply_window_icon(app, window):
    icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "IEE56PH.ico")
    if os.path.isfile(icon_path):
        icon = QIcon(icon_path)
        app.setWindowIcon(icon)
        window.setWindowIcon(icon)


class Ventana(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Calculadora Graficadora/Tabuladora")
        self.resize(800, 650)

        layout = QVBoxLayout()

        # Entrada de ecuación
        self.label = QLabel("Ingrese una función o igualdad (ejemplo: sin(x), x**2, x+y=5, 7)")
        layout.addWidget(self.label)

        self.entrada = QLineEdit()
        layout.addWidget(self.entrada)

        # Entradas para rango
        rango_layout = QHBoxLayout()
        self.label_min = QLabel("Valor mínimo:")
        self.min_input = QLineEdit()
        self.min_input.setPlaceholderText("-5")

        self.label_max = QLabel("Valor máximo:")
        self.max_input = QLineEdit()
        self.max_input.setPlaceholderText("5")

        rango_layout.addWidget(self.label_min)
        rango_layout.addWidget(self.min_input)
        rango_layout.addWidget(self.label_max)
        rango_layout.addWidget(self.max_input)

        layout.addLayout(rango_layout)

        # Botones: graficar y exportar
        botones_layout = QHBoxLayout()
        self.boton = QPushButton("Graficar y Tabular")
        self.boton.clicked.connect(self.graficar)
        botones_layout.addWidget(self.boton)

        self.boton_export_txt = QPushButton("Exportar tabla (.txt)")
        self.boton_export_txt.clicked.connect(self.exportar_tabla)
        self.boton_export_txt.setEnabled(False)
        botones_layout.addWidget(self.boton_export_txt)

        self.boton_export_png = QPushButton("Exportar gráfica (.png)")
        self.boton_export_png.clicked.connect(self.exportar_grafica)
        self.boton_export_png.setEnabled(False)
        botones_layout.addWidget(self.boton_export_png)

        layout.addLayout(botones_layout)

        # Área de texto para tabla
        self.tabla = QTextEdit()
        self.tabla.setReadOnly(True)
        layout.addWidget(self.tabla)

        # Canvas de Matplotlib
        self.figure = Figure()
        self.canvas = FigureCanvas(self.figure)
        layout.addWidget(self.canvas)

        self.setLayout(layout)

        # Estado para exportación
        self.last_table_text = ""
        self.last_plot_drawn = False

    def graficar(self):
        ecuacion_texto = self.entrada.text().strip()
        if not ecuacion_texto:
            self.tabla.setText("❌ Ingrese una ecuación o igualdad válida.")
            return

        try:
            # Rango
            try:
                xmin = float(self.min_input.text()) if self.min_input.text() else -5.0
                xmax = float(self.max_input.text()) if self.max_input.text() else 5.0
            except ValueError:
                xmin, xmax = -5.0, 5.0

            # Preparar xs
            xs = np.linspace(xmin, xmax, 200)

            # Detectar igualdad
            if "=" in ecuacion_texto:
                izquierda, derecha = ecuacion_texto.split("=")
                expr1 = sp.sympify(izquierda)
                expr2 = sp.sympify(derecha)
                igualdad = sp.Eq(expr1, expr2)

                # Detectar variables
                variables = list(igualdad.free_symbols)

                if len(variables) == 2:
                    x, y = variables
                    # Resolver para y en términos de x
                    solucion = sp.solve(igualdad, y)
                    if solucion:
                        sol_expr = sp.simplify(solucion[0])
                        # Si la solución no depende de x -> constante
                        if len(list(sol_expr.free_symbols)) == 0:
                            valor_constante = float(sol_expr)
                            ys = np.full_like(xs, valor_constante)
                            titulo = f"Igualdad: {str(igualdad)} (Constante)"
                            etiqueta = f"{y} = {valor_constante}"
                        else:
                            f = sp.lambdify(x, sol_expr, "numpy")
                            ys = f(xs)
                            titulo = f"Igualdad: {str(igualdad)}"
                            etiqueta = str(igualdad)

                        # Graficar
                        self.figure.clear()
                        ax = self.figure.add_subplot(111)
                        if np.allclose(ys, ys[0]):
                            ax.plot(xs, ys, 'r--', label=etiqueta)  # constante
                        else:
                            ax.plot(xs, ys, 'b-', label=etiqueta)
                        ax.set_title(titulo)
                        ax.set_xlabel(str(x))
                        ax.set_ylabel(str(y))
                        ax.legend()
                        self.canvas.draw()

                        # Tabla
                        tabla_texto = f"{x}\t{y}\n"
                        tabla_texto += "-"*40 + "\n"
                        for val in np.linspace(xmin, xmax, 11):
                            if np.allclose(ys, ys[0]):
                                resultado = valor_constante
                            else:
                                resultado = float(f(val))
                            tabla_texto += f"{val:.2f}\t{resultado:.4f}\n"

                        if np.allclose(ys, ys[0]):
                            tabla_texto += "\n�
 Resultado constante en y."
                        self.tabla.setText(tabla_texto)
                        self.last_table_text = tabla_texto
                        self.last_plot_drawn = True
                        self.boton_export_txt.setEnabled(True)
                        self.boton_export_png.setEnabled(True)
                    else:
                        self.tabla.setText("❌ No se pudo resolver la igualdad para graficar.")
                        self.last_plot_drawn = False
                else:
                    self.tabla.setText("⚠️ Igualdades con más de dos variables requieren fijar valores adicionales.")
                    self.last_plot_drawn = False
            else:
                # Caso función normal
                # Intentar detectar variable; asumimos 'x' por simplicidad
                expr = sp.sympify(ecuacion_texto)
                vars_expr = list(expr.free_symbols)

                if len(vars_expr) == 0:
                    # Expresión constante
                    valor_constante = float(expr)
                    ys = np.full_like(xs, valor_constante)

                    self.figure.clear()
                    ax = self.figure.add_subplot(111)
                    ax.plot(xs, ys, 'r--', label=f"Constante = {valor_constante}")
                    ax.set_title("Valor constante")
                    ax.set_xlabel("x")
                    ax.set_ylabel("Constante")
                    ax.legend()
                    self.canvas.draw()

                    tabla_texto = "x\tConstante\n"
                    tabla_texto += "-"*40 + "\n"
                    for val in np.linspace(xmin, xmax, 11):
                        tabla_texto += f"{val:.2f}\t{valor_constante:.4f}\n"
                    tabla_texto += "\n�
 Este es un valor CONSTANTE."
                    self.tabla.setText(tabla_texto)
                    self.last_table_text = tabla_texto
                    self.last_plot_drawn = True
                    self.boton_export_txt.setEnabled(True)
                    self.boton_export_png.setEnabled(True)
                else:
                    # Función con variable(s). Usamos 'x' si está presente, si no tomamos la primera variable.
                    if sp.Symbol('x') in vars_expr:
                        x = sp.Symbol('x')
                    else:
                        x = vars_expr[0]
                    f = sp.lambdify(x, expr, "numpy")
                    ys = f(xs)

                    # Graficar
                    self.figure.clear()
                    ax = self.figure.add_subplot(111)
                    # Detectar si es lineal (grado 1)
                    try:
                        es_lineal = sp.degree(sp.simplify(expr), x) == 1
                    except Exception:
                        es_lineal = False
                    color = 'b' if es_lineal else 'g'
                    ax.plot(xs, ys, color+'-', label=str(expr))
                    titulo = "Gráfica de la función"
                    if es_lineal:
                        titulo += " (Lineal)"
                    ax.set_title(titulo)
                    ax.set_xlabel(str(x))
                    ax.set_ylabel("f(x)")
                    ax.legend()
                    self.canvas.draw()

                    tabla_texto = f"{x}\tf(x)\n"
                    tabla_texto += "-"*40 + "\n"
                    for val in np.linspace(xmin, xmax, 11):
                        resultado = float(f(val))
                        tabla_texto += f"{val:.2f}\t{resultado:.4f}\n"
                    if es_lineal:
                        tabla_texto += "\n�
 La función es LINEAL."
                    self.tabla.setText(tabla_texto)
                    self.last_table_text = tabla_texto
                    self.last_plot_drawn = True
                    self.boton_export_txt.setEnabled(True)
                    self.boton_export_png.setEnabled(True)

        except Exception as e:
            self.tabla.setText(f"❌ Error al procesar la ecuación:\n{e}")
            self.last_plot_drawn = False
            self.boton_export_txt.setEnabled(False)
            self.boton_export_png.setEnabled(False)

    def exportar_tabla(self):
        if not self.last_table_text:
            QMessageBox.warning(self, "Exportar tabla", "No hay tabla para exportar. Genere una primero.")
            return

        options = QFileDialog.Options()
        filename, _ = QFileDialog.getSaveFileName(
            self, "Guardar tabla como", "tabla.txt", "Text Files (*.txt);;All Files (*)", options=options
        )
        if filename:
            # Asegurar extensión .txt
            if not filename.lower().endswith(".txt"):
                filename += ".txt"
            try:
                with open(filename, "w", encoding="utf-8") as f:
                    f.write(self.last_table_text)
                self.tabla.append(f"\n�
 Tabla exportada a: {filename}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"No se pudo guardar la tabla:\n{e}")

    def exportar_grafica(self):
        if not self.last_plot_drawn:
            QMessageBox.warning(self, "Exportar gráfica", "No hay gráfica para exportar. Genere una primero.")
            return

        options = QFileDialog.Options()
        filename, _ = QFileDialog.getSaveFileName(
            self, "Guardar gráfica como", "grafica.png", "PNG Files (*.png);;All Files (*)", options=options
        )
        if filename:
            # Asegurar extensión .png
            if not filename.lower().endswith(".png"):
                filename += ".png"
            try:
                # Guardar con tamaño exacto 3508 x 2790 px
                # Usamos figsize en pulgadas y dpi para obtener los píxeles deseados.
                target_w_px = 3508
                target_h_px = 2790
                # Elegimos dpi = 100 para que figsize = pixels / dpi sea razonable
                dpi = 100
                figsize = (target_w_px / dpi, target_h_px / dpi)
                # Crear una figura temporal con el mismo contenido para asegurar tamaño
                tmp_fig = Figure(figsize=figsize, dpi=dpi)
                tmp_ax = tmp_fig.add_subplot(111)

                # Copiar líneas y labels desde la figura actual
                src_ax = self.figure.axes[0] if self.figure.axes else None
                if src_ax is not None:
                    for line in src_ax.get_lines():
                        xdata = line.get_xdata()
                        ydata = line.get_ydata()
                        style = line.get_linestyle()
                        color = line.get_color()
                        label = line.get_label()
                        tmp_ax.plot(xdata, ydata, linestyle=style, color=color, label=label)
                    tmp_ax.set_title(src_ax.get_title())
                    tmp_ax.set_xlabel(src_ax.get_xlabel())
                    tmp_ax.set_ylabel(src_ax.get_ylabel())
                    tmp_ax.legend()
                else:
                    # Si no hay ejes, dibujamos la figura actual directamente
                    tmp_ax.text(0.5, 0.5, "No hay gráfica", ha='center')

                tmp_fig.savefig(filename, dpi=dpi, bbox_inches='tight')
                tmp_fig.clf()
                self.tabla.append(f"\n�
 Gráfica exportada a: {filename}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"No se pudo guardar la gráfica:\n{e}")

def main():
    _set_windows_app_id()
    app = QApplication(sys.argv)
    ventana = Ventana()
    _apply_window_icon(app, ventana)
    ventana.show()
    sys.exit(app.exec_())
if __name__ == "__main__":
    main()
