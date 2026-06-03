from PySide6.QtWidgets import QApplication,QLabel,QPushButton,QToolButton,QWidget,QLineEdit,QMainWindow,QListWidget,QDialog,QVBoxLayout,QHBoxLayout,QGridLayout,QSpinBox,QListWidgetItem,QCheckBox,QFileDialog
import random
from PySide6.QtGui import QAction, QPixmap, QFont,QPalette, QKeySequence,QIntValidator
from PySide6.QtCore import Qt, QSize
import sys
import os.path

class VentanaPrincipal(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Master's battle helpper")
        self.resize(750,600)

        self.lista_enemigos = Disposicion()
        columna = QVBoxLayout(self)
        columna.addWidget(self.lista_enemigos)
        fila = QHBoxLayout()


        duplicar = QAction("DUPLICAR",self)
        destruir = QAction("BORRAR",self)
        global accion_iniciativa
        accion_iniciativa = QAction("INICIATIVA",self)
        iniciativa_boton = QToolButton()
        iniciativa_boton.setDefaultAction(accion_iniciativa)
        accion_iniciativa.setShortcut(QKeySequence("Ctrl+i"))
        destruir.setShortcut(QKeySequence("Ctrl+x"))
        duplicar_boton = QToolButton()
        duplicar_boton.setDefaultAction(duplicar)
        duplicar.setShortcut(QKeySequence("Ctrl+d"))
        duplicar.triggered.connect(self.duplicar)

        destruir.triggered.connect(self.eliminar)
        boton_borrar = QToolButton()
        boton_borrar.setDefaultAction(destruir)
        crear_boton = QToolButton()
        accion_crear = QAction("CREAR",self)
        accion_crear.triggered.connect(self.mostrar_ventana_enemigo)
        crear_boton.setDefaultAction(accion_crear)

        columna2 = QVBoxLayout()
        columna2.addWidget(iniciativa_boton, alignment=(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignVCenter))
        fila.addWidget(crear_boton)
        fila.addWidget(boton_borrar, alignment=(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignVCenter))
        fila.addWidget(duplicar_boton)

        columna2.addLayout(fila)

        columna.addLayout(columna2)

        widget= QWidget()
        widget.setLayout(columna)
        self.setCentralWidget(widget)

    def iniciativa(self):
        ii=0
        while ii != self.lista_enemigos.count:
            self.lista_enemigos.item(ii).marco.iniciativa
            ii+=1

    def mostrar_ventana_enemigo(self):
        ventana = VentanaEnemigo()
        resultado = ventana.exec()
        if resultado == QDialog.DialogCode.Accepted:
            tupla = ventana.enviar()
            self.lista_enemigos.crear_enemigo(tupla[0],tupla[1],tupla[2],tupla[3])

    def eliminar(self):
        objeto = self.lista_enemigos.item(self.lista_enemigos.currentRow())
        marco = self.lista_enemigos.itemWidget(objeto)
        tupla = marco.info()
        dialogo = EliminarDialogo(tupla[0])
        resultado = dialogo.exec()
        if resultado == QDialog.DialogCode.Accepted:
            self.lista_enemigos.takeItem(self.lista_enemigos.currentRow())

    def duplicar(self):
        objeto = self.lista_enemigos.item(self.lista_enemigos.currentRow())
        marco = self.lista_enemigos.itemWidget(objeto)
        tupla = marco.info()
        self.lista_enemigos.crear_enemigo(tupla[0],tupla[1],tupla[2],tupla[3])


class MarcoEnemigo(QWidget):
    def __init__(self, nombre, pv, ca, img):
        super().__init__()

        self.vida = pv
        self.defensa = ca
        if nombre:
            self.entidad = nombre
        else:
            self.entidad = "Enemigo"

        if not os.path.exists(img):
            self.imagen_ruta = "../imagenes/default.png"
        else:
            self.imagen_ruta = img

        self.seleccion = QCheckBox()
        self.vida_marcador = QSpinBox()
        defensa_marcador = QSpinBox()
        self.restar_vida = QLineEdit()
        vida_etiqueta = QLabel("HP:")
        defensa_etiqueta = QLabel("DEF:")
        self.iniciativa_marcador = QLabel("0")
        iniciativa_etiqueta = QLabel("INI:")
        imagen= QLabel()
        entidad_etiqueta = QLabel(self.entidad)
        cuadricula_superior = QGridLayout()
        cuadricula_inferior = QGridLayout()
        columna = QVBoxLayout(self)

        imagen.setPixmap(QPixmap(self.imagen_ruta).scaled(100,100, Qt.KeepAspectRatio))
        cuadricula_superior.addWidget(imagen, 1,1,3,2)

        self.seleccion.setCheckState(Qt.CheckState.Checked)
        cuadricula_superior.addWidget(self.seleccion, 1,0)

        font = entidad_etiqueta.font()
        font.setPointSize(20)
        entidad_etiqueta.setFont(font)
        entidad_etiqueta.setAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignVCenter)
        cuadricula_superior.addWidget(entidad_etiqueta, 0,0,1,4)

        columna.addLayout(cuadricula_superior)

        cuadricula_inferior.addWidget(vida_etiqueta,0,0)

        cuadricula_inferior.addWidget(defensa_etiqueta,1,0)

        cuadricula_inferior.addWidget(iniciativa_etiqueta,2,0)

        self.vida_marcador.setValue(int(self.vida))
        self.vida_marcador.setSuffix("/"+str(self.vida))

        cuadricula_inferior.addWidget(self.vida_marcador,0,1)

        defensa_marcador.setValue(int(self.defensa))

        cuadricula_inferior.addWidget(defensa_marcador,1,1)

        cuadricula_inferior.addWidget(self.iniciativa_marcador,2,1)

        self.restar_vida.setFixedSize(30,25)
        self.restar_vida.setValidator(QIntValidator())
        self.restar_vida.returnPressed.connect(self.restar)
        cuadricula_inferior.addWidget(self.restar_vida,0,2)

        columna.addLayout(cuadricula_inferior)
        self.setFixedSize(columna.sizeHint())

        accion_iniciativa.triggered.connect(self.iniciativa)

    def iniciativa(self):
        if self.seleccion.checkState() == Qt.Checked:
            numero = random.randint(1,20)
            self.iniciativa_marcador.setText(str(numero))

    def restar(self):
        self.vida_marcador.setValue(self.vida_marcador.value()-(abs(int(self.restar_vida.text()))))
        self.restar_vida.setText("")

    def info(self):
        return (self.entidad,self.vida,self.defensa,self.imagen_ruta)


class Disposicion(QListWidget):
    def __init__(self):
        super().__init__()
        self.viewport().setBackgroundRole(QPalette.Window)
        self.setFlow(self.Flow.LeftToRight)
        self.setWrapping(True)
        self.setMovement(self.Movement.Static)
        self.setResizeMode(self.ResizeMode.Adjust)

        self.setVerticalScrollMode(self.ScrollMode.ScrollPerPixel)
        self.setSpacing(4)

    def crear_enemigo(self, nombre, pv, ca, img):
        objeto = QListWidgetItem()
        self.addItem(objeto)
        self.setStyleSheet("QListWidget::item { border: 2px solid black; border-radius: 10px; selection-background-color: purple;}")
        marco = MarcoEnemigo(nombre, pv, ca, img)
        objeto.setSizeHint(marco.sizeHint())
        self.setItemWidget(objeto, marco)


class VentanaEnemigo(QDialog):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("El invocador")

        cuadricula = QGridLayout(self)

        nombre_etiqueta = QLabel("Nombre:")
        self.nombre_entrada = QLineEdit()
        self.vida_entrada = QSpinBox()
        self.defensa_entrada = QSpinBox()
        vida_etiqueta = QLabel("HP:")
        defensa_etiqueta = QLabel("DEF:")
        self.img_entrada = QLineEdit()
        img_botton_dialogo = QPushButton("Buscar")
        img_etiqueta = QLabel("Imagen:")
        img_botton_dialogo.clicked.connect(self.img_seleccion)

        boton_aceptar = QPushButton("Invocar")
        boton_cancelar = QPushButton("Cancelar")

        boton_aceptar.clicked.connect(self.accept)
        boton_cancelar.clicked.connect(self.reject)

        cuadricula.addWidget(boton_aceptar,4,3)
        cuadricula.addWidget(boton_cancelar,4,2)

        cuadricula.addWidget(nombre_etiqueta,0,0)
        cuadricula.addWidget(self.nombre_entrada,0,1)

        cuadricula.addWidget(img_botton_dialogo,1,2)
        cuadricula.addWidget(img_etiqueta,1,0)
        cuadricula.addWidget(self.img_entrada,1,1)

        cuadricula.addWidget(vida_etiqueta,2,0)
        cuadricula.addWidget(self.vida_entrada,2,1)

        cuadricula.addWidget(defensa_etiqueta,3,0)
        cuadricula.addWidget(self.defensa_entrada,3,1)

    def img_seleccion(self):

        img=QFileDialog.getOpenFileName(self,"Selecciona la imagen","","images (*.png *.jpeg *.jpg)")

        if img:
            self.img_entrada.setText(str(img[0]))

    def enviar(self):
        return (self.nombre_entrada.text(),self.vida_entrada.value(), self.defensa_entrada.value(), self.img_entrada.text())

class EliminarDialogo(QDialog):
    def __init__(self,nombre):
        super().__init__()

        self.setWindowTitle("El exterminador")

        cuadricula = QGridLayout(self)

        mensage = QLabel("¿Seguro que quieres borrar \""+str(nombre)+"\"?")

        boton_aceptar = QPushButton("Borrar")
        boton_cancelar = QPushButton("Cancelar")

        boton_aceptar.clicked.connect(self.accept)
        boton_cancelar.clicked.connect(self.reject)

        cuadricula.addWidget(mensage,0,0,1,3)
        cuadricula.addWidget(boton_aceptar,1,2)
        cuadricula.addWidget(boton_cancelar,1,1)

if __name__=="__main__":
    app = QApplication(sys.argv)

    window = VentanaPrincipal()
    window.show()

    app.exec()
