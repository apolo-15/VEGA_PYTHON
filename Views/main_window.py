# PABLO BOTELLA JIMÉNEZ
# Vega AI Assistant Application

# Main window for the Vega AI assistant application.
# Provides the primary user interface for interacting with the assistant,
# including text input/output and voice interaction.


# LIBRARY IMPORTS
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QLabel,
    QPushButton,
    QTextEdit,
    QLineEdit,
    QVBoxLayout,
    QHBoxLayout,
    QGraphicsDropShadowEffect,
    QApplication,
)
from PySide6.QtGui import QPixmap, QFont, QIcon, QColor
from PySide6.QtCore import Qt, QSize
from pathlib import Path


# PROJECT IMPORTS
from views.add_contact_dialog import AddContactDialog

from PySide6.QtWidgets import QPushButton, QStyleOptionButton, QStyle, QGraphicsDropShadowEffect, QStackedLayout
from PySide6.QtCore import QPropertyAnimation, QEasingCurve, Property
from PySide6.QtGui import QPainter, QIcon

from PySide6.QtWidgets import QWidget, QLabel
from PySide6.QtCore import QPropertyAnimation, QPoint, QEasingCurve
from PySide6.QtGui import QFont


class HoverTitle(QWidget):
    def __init__(self, text: str, parent=None):
        super().__init__(parent)

        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_NoSystemBackground)
        self.setStyleSheet("background: transparent; border: none;")
        self.setMouseTracking(True)

        font = QFont("Segoe UI", 64, QFont.Bold)

        # ---- sombra ----
        self.shadow = QLabel(text, self)
        self.shadow.setFont(font)
        self.shadow.setStyleSheet("""
            color: rgba(235, 211, 211, 200);
            background: transparent;
            border: none;
            letter-spacing: 2px;
        """)
        self.shadow.adjustSize()

        # ---- texto principal ----
        self.main = QLabel(text, self)
        self.main.setFont(font)
        self.main.setStyleSheet("""
            color: #F62436;
            background: transparent;
            border: none;
            letter-spacing: 2px;
        """)
        self.main.adjustSize()

        margin = 28
        w = self.main.width() + margin * 2
        h = self.main.height() + margin * 2
        self.setFixedSize(w, h)

        cx = (w - self.main.width()) // 2
        cy = (h - self.main.height()) // 2

        self.base_main_pos = QPoint(cx, cy)
        self.base_shadow_pos = QPoint(cx + 3, cy + 3)

        self.main.move(self.base_main_pos)
        self.shadow.move(self.base_shadow_pos)

        self.shadow.lower()
        self.main.raise_()

        self.anim_main = QPropertyAnimation(self.main, b"pos", self)
        self.anim_shadow = QPropertyAnimation(self.shadow, b"pos", self)

        for anim in (self.anim_main, self.anim_shadow):
            anim.setDuration(220)
            anim.setEasingCurve(QEasingCurve.OutCubic)

        self._hover_progress = 0.0

        self.anim_progress = QPropertyAnimation(self, b"hoverProgress", self)
        self.anim_progress.setDuration(220)
        self.anim_progress.setEasingCurve(QEasingCurve.OutCubic)

    # ---- hoverProgress property ----
    def getHoverProgress(self):
        return self._hover_progress

    def setHoverProgress(self, value):
        self._hover_progress = value
        self.update()

    hoverProgress = Property(float, getHoverProgress, setHoverProgress)

    # ---- events ----
    def enterEvent(self, event):
        self.anim_main.stop()
        self.anim_shadow.stop()
        self.anim_progress.stop()

        self.anim_main.setEndValue(self.base_main_pos + QPoint(-4, -4))
        self.anim_shadow.setEndValue(self.base_shadow_pos + QPoint(6, 6))

        self.anim_progress.setStartValue(self._hover_progress)
        self.anim_progress.setEndValue(1.0)

        self.anim_main.start()
        self.anim_shadow.start()
        self.anim_progress.start()

        super().enterEvent(event)

    def leaveEvent(self, event):
        self.anim_main.stop()
        self.anim_shadow.stop()
        self.anim_progress.stop()

        self.anim_main.setEndValue(self.base_main_pos)
        self.anim_shadow.setEndValue(self.base_shadow_pos)

        self.anim_progress.setStartValue(self._hover_progress)
        self.anim_progress.setEndValue(0.0)

        self.anim_main.start()
        self.anim_shadow.start()
        self.anim_progress.start()

        super().leaveEvent(event)

    # ---- paint ----
    def paintEvent(self, event):
        super().paintEvent(event)

        if self._hover_progress <= 0.0:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        alpha = int(220 * self._hover_progress)
        pen = painter.pen()
        pen.setWidth(5)
        pen.setColor(QColor(246, 36, 54, alpha))
        painter.setPen(pen)

        # tamaño proporcional al texto
        length = int(14 + 6 * self._hover_progress)

        # desplazamiento en la misma diagonal que el texto
        diag = int(18 * self._hover_progress)

        # 🔴 ESQUINA SUPERIOR IZQUIERDA (referenciada al texto)
        x_tl = self.base_main_pos.x() - diag
        y_tl = self.base_main_pos.y() - diag

        painter.drawLine(x_tl, y_tl, x_tl + length, y_tl)
        painter.drawLine(x_tl, y_tl, x_tl, y_tl + length)

        # 🔴 ESQUINA INFERIOR DERECHA (referenciada a la sombra)
        x_br = self.base_shadow_pos.x() + self.main.width() + diag
        y_br = self.base_shadow_pos.y() + self.main.height() + diag

        painter.drawLine(x_br, y_br, x_br - length, y_br)
        painter.drawLine(x_br, y_br, x_br, y_br - length)







# ANIMATED HOVER BUTTON CLASS
class AnimatedHoverButton(QPushButton):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self._scale = 1.0
        self._icon_base: QIcon | None = None
        self._icon_hover: QIcon | None = None

        self.anim = QPropertyAnimation(self, b"scale", self)
        self.anim.setDuration(100)
        self.anim.setEasingCurve(QEasingCurve.OutBack)

        self._apply_base_style()

    # ---------- SCALE PROPERTY ----------
    def getScale(self):
        return self._scale

    def setScale(self, value):
        self._scale = value
        self.update()

    scale = Property(float, getScale, setScale)

    # ---------- PUBLIC API ----------
    def setHoverIcons(self, base_icon: QIcon, hover_icon: QIcon):
        """
        Define the normal and hover icons for the button.
        """
        self._icon_base = base_icon
        self._icon_hover = hover_icon
        self.setIcon(base_icon)

    # ---------- EVENTS ----------
    def enterEvent(self, event):
        self.anim.stop()
        self.anim.setStartValue(self._scale)
        self.anim.setEndValue(1.15)
        self.anim.start()

        if self._icon_hover:
            self.setIcon(self._icon_hover)

        self._apply_hover_style()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.anim.stop()
        self.anim.setStartValue(self._scale)
        self.anim.setEndValue(1.0)
        self.anim.start()

        if self._icon_base:
            self.setIcon(self._icon_base)

        self._apply_base_style()
        super().leaveEvent(event)

    # ---------- PAINT ----------
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        painter.save()

        w = self.width()
        h = self.height()

        painter.translate(w / 2, h / 2)
        painter.scale(self._scale, self._scale)
        painter.translate(-w / 2, -h / 2)

        option = QStyleOptionButton()
        self.initStyleOption(option)

        self.style().drawControl(QStyle.CE_PushButton, option, painter, self)

        painter.restore()


    def _apply_base_style(self):
        self.setStyleSheet("""
            QPushButton {
                background-color: #FBFBFB;
                color: #c31432;
                border: 2px solid #c31432;
                border-radius: 6px;
            }
        """)

    def _apply_hover_style(self):
        self.setStyleSheet("""
            QPushButton {
                color: white;
                border: 2px solid #c31432;
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #d92b4a,
                    stop:1 #9e1028
                );
            }
        """)



class AnimatedVoiceButton(QPushButton):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self._scale = 1.0
        self._rotation = 0.0

        self.anim_scale = QPropertyAnimation(self, b"scale", self)
        self.anim_scale.setDuration(220)
        self.anim_scale.setEasingCurve(QEasingCurve.OutCubic)

        self.anim_rotation = QPropertyAnimation(self, b"rotation", self)
        self.anim_rotation.setDuration(220)
        self.anim_rotation.setEasingCurve(QEasingCurve.OutCubic)

        self.setStyleSheet("""
            QPushButton {
                border: none;
                background: transparent;
            }
        """)

    # ---------- SCALE ----------
    def getScale(self):
        return self._scale

    def setScale(self, value):
        self._scale = value
        self.update()

    scale = Property(float, getScale, setScale)

    # ---------- ROTATION ----------
    def getRotation(self):
        return self._rotation

    def setRotation(self, value):
        self._rotation = value
        self.update()

    rotation = Property(float, getRotation, setRotation)

    # ---------- EVENTS ----------
    def enterEvent(self, event):
        self.anim_scale.stop()
        self.anim_rotation.stop()

        self.anim_scale.setStartValue(self._scale)
        self.anim_scale.setEndValue(1.15)

        self.anim_rotation.setStartValue(self._rotation)
        self.anim_rotation.setEndValue(180)

        self.anim_scale.start()
        self.anim_rotation.start()

        super().enterEvent(event)

    def leaveEvent(self, event):
        self.anim_scale.stop()
        self.anim_rotation.stop()

        self.anim_scale.setStartValue(self._scale)
        self.anim_scale.setEndValue(1.0)

        self.anim_rotation.setStartValue(self._rotation)
        self.anim_rotation.setEndValue(0)

        self.anim_scale.start()
        self.anim_rotation.start()

        super().leaveEvent(event)

    # ---------- PAINT ----------
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w = self.width()
        h = self.height()

        painter.translate(w / 2, h / 2)
        painter.rotate(self._rotation)
        painter.scale(self._scale, self._scale)
        painter.translate(-w / 2, -h / 2)

        option = QStyleOptionButton()
        self.initStyleOption(option)
        self.style().drawControl(QStyle.CE_PushButton, option, painter, self)




# MAIN WINDOW CLASS
class VegaUI(QMainWindow):
    def __init__(self, assets_images: Path, assets_text: Path, on_text, on_voice):

        super().__init__()

        self.assets_images = assets_images
        self.assets_text = assets_text
        self.voice_icon_idle = QIcon(str(self.assets_images / "listen.png"))
        self.voice_icon_listening = QIcon(
            str(self.assets_images / "listen_active.png")
        )

        self.on_text = on_text
        self.on_voice = on_voice

        self.setWindowTitle("VEGA")
        self.setWindowIcon(QIcon(str(self.assets_images / "vega.ico")))
        self.setMinimumSize(1024, 700)

        self._create_interface()

    def _create_interface(self):
        # ===== CENTRAL CONTAINER =====
        central = QWidget()
        self.setCentralWidget(central)

        # ===== BACKGROUND =====
        self.background = QLabel(central)
        self.background.setScaledContents(True)
        self.background.setPixmap(
            QPixmap(str(self.assets_images / "vega_background.png"))
        )
        self.background.lower()

        # ===== OVERLAY =====
        overlay = QWidget(central)
        overlay.setAttribute(Qt.WA_StyledBackground, True)

        # ===== PANEL =====
        panel = QWidget()
        panel.setStyleSheet("""
            background-color: #FBFBFB;
            border: 4px solid #c31432;
            border-radius: 12px;
        """)
        panel.setFixedWidth(700)

        panel_layout = QVBoxLayout(panel)
        panel_layout.setSpacing(10)
        panel_layout.setContentsMargins(40, 40, 40, 40)

        shadow = QGraphicsDropShadowEffect(panel)
        shadow.setBlurRadius(35)
        shadow.setOffset(0, 0)
        shadow.setColor(QColor(195, 20, 50, 140))
        panel.setGraphicsEffect(shadow)

        # ===== TITLE  =====
        title = HoverTitle("VEGA")
        panel_layout.addWidget(title, alignment=Qt.AlignCenter)
        panel_layout.addSpacing(6)





        # ===== VOICE BUTTON =====
        try:
            self.voice_button = AnimatedVoiceButton()
            self.voice_button.setIcon(self.voice_icon_idle)
            self.voice_button.setFixedSize(140, 140)
            self.voice_button.setIconSize(QSize(120, 120))
            self.voice_button.setStyleSheet("""
                QPushButton {
                    border: none;
                    background-color: transparent;
                    outline: none;
                }                
                """)
            self.voice_button.clicked.connect(self.on_voice)
            panel_layout.addWidget(self.voice_button, alignment=Qt.AlignCenter)
        except Exception:
            pass

        # ===== TEXT ACTION BUTTONS =====
        self.copy_button = AnimatedHoverButton()
        self.copy_button.setIconSize(QSize(36, 36))
        self.copy_button.setFixedSize(40, 40)
        self.copy_button.setHoverIcons(
            QIcon(str(self.assets_images / "copy_red.png")),
            QIcon(str(self.assets_images / "copy_white.png"))
        )

        self.copy_button.clicked.connect(self._copy_text)

        self.clear_button = AnimatedHoverButton()
        self.clear_button.setIconSize(QSize(36, 36))
        self.clear_button.setFixedSize(40, 40)
        self.clear_button.setHoverIcons(
            QIcon(str(self.assets_images / "delete_red.png")),
            QIcon(str(self.assets_images / "delete_white.png"))
        )
        self.clear_button.clicked.connect(self._clear_text)


        # ===== ADD CONTACT BUTTON =====
        self.add_contact_button = AnimatedHoverButton()
        self.add_contact_button.setIconSize(QSize(36, 36))
        self.add_contact_button.setFixedSize(40, 40)
        self.add_contact_button.setHoverIcons(
            QIcon(str(self.assets_images / "add_contact_red.png")),
            QIcon(str(self.assets_images / "add_contact_white.png"))
        )
        self.add_contact_button.clicked.connect(self._open_add_contact_dialog)


        self.add_contact_button.setStyleSheet("""
            QPushButton {
                border: 2px solid #c31432;
                border-radius: 20px;
                background-color: #FBFBFB;
                padding: 2px;
            }
            QPushButton:hover {
                background-color: #ffe6eb;
            }
            QPushButton:pressed {
                background-color: #ffccd5;
                border-color: #ff2e55;
            }
        """)



        for button in (self.copy_button, self.clear_button):
            button.setStyleSheet("""
                QPushButton {
                    border: 2px solid #c31432;
                    border-radius: 6px;
                    background-color: #FBFBFB;
                    padding: 2px;
                }
                QPushButton:hover {
                    background-color: #ffe6eb;
                }
                QPushButton:pressed {
                    background-color: #ffccd5;
                    border-color: #ff2e55;
                }
            """)

        text_buttons_layout = QHBoxLayout()
        text_buttons_layout.addWidget(self.add_contact_button)
        text_buttons_layout.addStretch()
        text_buttons_layout.addWidget(self.copy_button)
        text_buttons_layout.addWidget(self.clear_button)
        panel_layout.addLayout(text_buttons_layout)

        # ===== OUTPUT TEXT =====
        self.output_text = QTextEdit()
        self.output_text.setReadOnly(True)
        self.output_text.setStyleSheet("""
            background-color: #c31432;
            color: white;
            font-weight: bold;
            font-size: 14px;
            border: 3px solid #8e0f25;
            border-radius: 8px;
        """)
        panel_layout.addWidget(self.output_text)

        # ===== INPUT BAR =====
        input_bar = QHBoxLayout()

        self.text_input = QLineEdit()
        self.text_input.setFont(QFont("Arial", 16))
        self.text_input.setStyleSheet("""
            border: 2px solid #c31432;
            border-radius: 6px;
            padding: 6px;
        """)
        input_bar.addWidget(self.text_input)


        # ===== SEND BUTTON =====
        send_button = AnimatedHoverButton("Send")
        send_button.setFixedHeight(40)
        send_button.setFixedWidth(100)
        send_button.setStyleSheet("""
            QPushButton {
                background-color: #c31432;
                color: white;
                font-weight: bold;
                border: 2px solid #8e0f25;
                border-radius: 6px;
                padding: 6px 16px;
            }
        """)

        send_button.clicked.connect(self._send_text)
        input_bar.addWidget(send_button)


        panel_layout.addLayout(input_bar)

        # ===== MAIN LAYOUT =====
        main_layout = QVBoxLayout(overlay)
        main_layout.addStretch()
        main_layout.addWidget(panel, alignment=Qt.AlignCenter)
        main_layout.addStretch()

        self.central_layout = QVBoxLayout(central)
        self.central_layout.setContentsMargins(0, 0, 0, 0)
        self.central_layout.addWidget(overlay)

    def resizeEvent(self, event):
        self.background.resize(self.size())
        super().resizeEvent(event)

    # ===== PUBLIC API =====
    def show_text(self, text: str):
        self.output_text.append(text)

    def set_listening(self, listening: bool):
        if not hasattr(self, "voice_button"):
            return

        if listening:
            self.voice_button.setIcon(self.voice_icon_listening)
        else:
            self.voice_button.setIcon(self.voice_icon_idle)
    
    def _open_add_contact_dialog(self):
        dialog = AddContactDialog(self.assets_text, self)
        dialog.exec()


    # ===== INTERNAL CALLBACKS =====
    def _send_text(self):
        text = self.text_input.text().strip()
        if not text:
            return

        self.show_text(f"Pablo: {text}")
        self.text_input.clear()

        if self.on_text:
            self.on_text(text)

    def _copy_text(self):
        text = self.output_text.toPlainText()
        if text.strip():
            QApplication.clipboard().setText(text)

    def _clear_text(self):
        self.output_text.clear()
