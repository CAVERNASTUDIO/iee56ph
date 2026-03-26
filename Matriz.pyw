import sys
import os
import ctypes
import numpy as np
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel, QPushButton,
    QTextEdit, QHBoxLayout, QMessageBox
)
from PyQt5.QtGui import QIcon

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


class CalculadoraMatriz(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Calculadora Matricial")
        self.resize(700, 500)

        layout = QVBoxLayout()

        # Instrucciones
        self.label = QLabel("Ingrese matrices en formato [[1,2],[3,4]]")
        layout.addWidget(self.label)

        # Entradas de matrices
        hbox = QHBoxLayout()
        self.matrizA = QTextEdit()
        self.matrizA.setPlaceholderText("Matriz A")
        self.matrizB = QTextEdit()
        self.matrizB.setPlaceholderText("Matriz B")
        hbox.addWidget(self.matrizA)
        hbox.addWidget(self.matrizB)
        layout.addLayout(hbox)

        # Botones de operaciones
        botones_layout = QHBoxLayout()

        self.btn_suma = QPushButton("A + B")
        self.btn_suma.clicked.connect(self.sumar)
        botones_layout.addWidget(self.btn_suma)

        self.btn_resta = QPushButton("A - B")
        self.btn_resta.clicked.connect(self.restar)
        botones_layout.addWidget(self.btn_resta)

        self.btn_mult = QPushButton("A × B")
        self.btn_mult.clicked.connect(self.multiplicar)
        botones_layout.addWidget(self.btn_mult)

        self.btn_transA = QPushButton("Transpuesta(A)")
        self.btn_transA.clicked.connect(lambda: self.transpuesta("A"))
        botones_layout.addWidget(self.btn_transA)

        self.btn_transB = QPushButton("Transpuesta(B)")
        self.btn_transB.clicked.connect(lambda: self.transpuesta("B"))
        botones_layout.addWidget(self.btn_transB)

        self.btn_detA = QPushButton("Determinante(A)")
        self.btn_detA.clicked.connect(lambda: self.determinante("A"))
        botones_layout.addWidget(self.btn_detA)

        self.btn_detB = QPushButton("Determinante(B)")
        self.btn_detB.clicked.connect(lambda: self.determinante("B"))
        botones_layout.addWidget(self.btn_detB)

        self.btn_invA = QPushButton("Inversa(A)")
        self.btn_invA.clicked.connect(lambda: self.inversa("A"))
        botones_layout.addWidget(self.btn_invA)

        self.btn_invB = QPushButton("Inversa(B)")
        self.btn_invB.clicked.connect(lambda: self.inversa("B"))
        botones_layout.addWidget(self.btn_invB)

        layout.addLayout(botones_layout)

        # Resultado
        self.resultado = QTextEdit()
        self.resultado.setReadOnly(True)
        layout.addWidget(self.resultado)

        self.setLayout(layout)

    def obtener_matriz(self, cual):
        try:
            texto = self.matrizA.toPlainText() if cual == "A" else self.matrizB.toPlainText()
            return np.array(eval(texto))
        except Exception:
            QMessageBox.warning(self, "Error", f"⚠️ Matriz {cual} inválida.")
            return None

    def mostrar_resultado(self, res):
        self.resultado.setText(str(res))

    def sumar(self):
        A, B = self.obtener_matriz("A"), self.obtener_matriz("B")
        if A is not None and B is not None:
            try:
                self.mostrar_resultado(A + B)
            except Exception as e:
                QMessageBox.warning(self, "Error", str(e))

    def restar(self):
        A, B = self.obtener_matriz("A"), self.obtener_matriz("B")
        if A is not None and B is not None:
            try:
                self.mostrar_resultado(A - B)
            except Exception as e:
                QMessageBox.warning(self, "Error", str(e))

    def multiplicar(self):
        A, B = self.obtener_matriz("A"), self.obtener_matriz("B")
        if A is not None and B is not None:
            try:
                self.mostrar_resultado(np.dot(A, B))
            except Exception as e:
                QMessageBox.warning(self, "Error", str(e))

    def transpuesta(self, cual):
        M = self.obtener_matriz(cual)
        if M is not None:
            self.mostrar_resultado(M.T)

    def determinante(self, cual):
        M = self.obtener_matriz(cual)
        if M is not None:
            try:
                self.mostrar_resultado(np.linalg.det(M))
            except Exception as e:
                QMessageBox.warning(self, "Error", str(e))

    def inversa(self, cual):
        M = self.obtener_matriz(cual)
        if M is not None:
            try:
                self.mostrar_resultado(np.linalg.inv(M))
            except Exception as e:
                QMessageBox.warning(self, "Error", str(e))

def main():
    _set_windows_app_id()
    app = QApplication(sys.argv)
    ventana = CalculadoraMatriz()
    _apply_window_icon(app, ventana)
    ventana.show()
    sys.exit(app.exec_())
if __name__ == "__main__":
    main()
