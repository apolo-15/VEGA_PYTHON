# PABLO BOTELLA JIMÉNEZ
# Vega AI Assistant Application

# Main window for the Vega AI assistant application.
# Provides the primary user interface for interacting with the assistant,
# including text input/output and voice interaction.


# LIBRARY IMPORTS
from pathlib import Path

from PySide6.QtWidgets import (
    QApplication,
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
    QStyleOptionButton,
    QStyle,
)
from PySide6.QtGui import (
    QColor,
    QFont,
    QIcon,
    QPainter,
    QPixmap,
)
from PySide6.QtCore import (
    Qt,
    QSize,
    QPoint,
    QPropertyAnimation,
    QEasingCurve,
    Property,
)

# PROJECT IMPORTS
from views.add_contact_dialog import AddContactDialog


# HOVER TITLE CLASS
class HoverTitle(QWidget):
    def __init__(self, text: str, parent=None):
        super().__init__(parent)

        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_NoSystemBackground)
        self.setStyleSheet("background: transparent; border: none;")
        self.setMouseTracking(True)

        font = QFont("Segoe UI", 64, QFont.Bold)

        # ---- TITLE SHADOW ----
        self.shadow = QLabel(text, self)
        self.shadow.setFont(font)
        self.shadow.setStyleSheet("""
            color: rgba(235, 211, 211, 200);
            background: transparent;
            border: none;
            letter-spacing: 2px;
        """)
        self.shadow.adjustSize()

        # ---- MAIN TEXT ----
        self.main = QLabel(text, self)
        self.main.setFont(font)
        self.main.setStyleSheet("""
            color: #F62436;
            background: transparent;
            border: none;
            letter-spacing: 2px;
        """)
        self.main.adjustSize()

        # INTERPOL COLOURS
        self.base_color = QColor("#F62436")
        self.hover_color = QColor("#A7142D")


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

        # MAIN TEXT COLOR INTERPOLATION
        r = int(self.base_color.red() +
                (self.hover_color.red() - self.base_color.red()) * value)
        g = int(self.base_color.green() +
                (self.hover_color.green() - self.base_color.green()) * value)
        b = int(self.base_color.blue() +
                (self.hover_color.blue() - self.base_color.blue()) * value)

        self.main.setStyleSheet(f"""
            color: rgb({r}, {g}, {b});
            background: transparent;
            border: none;
            letter-spacing: 2px;
        """)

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
        pen.setColor(QColor(167, 20, 45, alpha))
        painter.setPen(pen)

        # SIZE OF THE CORNER LINES
        length = int(14 + 6 * self._hover_progress)

        # DIAGONAL OFFSET
        diag = int(18 * self._hover_progress)

        # TOP LEFT CORNER (referenced to main text)
        x_tl = self.base_main_pos.x() - diag
        y_tl = self.base_main_pos.y() - diag

        painter.drawLine(x_tl, y_tl, x_tl + length, y_tl)
        painter.drawLine(x_tl, y_tl, x_tl, y_tl + length)

        # BOTTOM LEFT CORNER (referenced to shadow)
        x_br = self.base_shadow_pos.x() + self.main.width() + diag
        y_br = self.base_shadow_pos.y() + self.main.height() + diag

        painter.drawLine(x_br, y_br, x_br - length, y_br)
        painter.drawLine(x_br, y_br, x_br, y_br - length)



# ANIMATED CORNER WRAPPER  CLASS
class CornerWrapper(QWidget):
    def __init__(self, button: QPushButton, margin: int = 8, parent=None):
        super().__init__(parent)

        self.button = button
        self.margin = margin

        self._opacity = 0.0

        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setMouseTracking(True)

        # WRAPPER SIZE CALCULATION
        self.setFixedSize(
            button.width() + margin * 2,
            button.height() + margin * 2
        )

        button.setParent(self)
        button.move(margin, margin)

        # OPACITY ANIMATION
        self.anim_opacity = QPropertyAnimation(self, b"cornerOpacity", self)
        self.anim_opacity.setDuration(140)
        self.anim_opacity.setEasingCurve(QEasingCurve.OutCubic)

    # ---- animated property ----
    def getCornerOpacity(self):
        return self._opacity

    def setCornerOpacity(self, value):
        self._opacity = value
        self.update()

    cornerOpacity = Property(float, getCornerOpacity, setCornerOpacity)

    # ---- hover ----
    def enterEvent(self, event):
        self.anim_opacity.stop()
        self.anim_opacity.setStartValue(self._opacity)
        self.anim_opacity.setEndValue(1.0)
        self.anim_opacity.start()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.anim_opacity.stop()
        self.anim_opacity.setStartValue(self._opacity)
        self.anim_opacity.setEndValue(0.0)
        self.anim_opacity.start()
        super().leaveEvent(event)

    # ---- paint corners ----
    def paintEvent(self, event):
        if self._opacity <= 0.0:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        alpha = int(200 * self._opacity)
        pen = painter.pen()
        pen.setWidth(3)
        pen.setColor(QColor(158, 16, 40, alpha))
        painter.setPen(pen)

        length = 14
        m = 4
        w, h = self.width(), self.height()

        # ┌
        painter.drawLine(m, m, m + length, m)
        painter.drawLine(m, m, m, m + length)

        # ┐
        painter.drawLine(w - m, m, w - m - length, m)
        painter.drawLine(w - m, m, w - m, m + length)

        # └
        painter.drawLine(m, h - m, m + length, h - m)
        painter.drawLine(m, h - m, m, h - m - length)

        # ┘
        painter.drawLine(w - m, h - m, w - m - length, h - m)
        painter.drawLine(w - m, h - m, w - m, h - m - length)



# ANIMATED HOVER BUTTON CLASS
class AnimatedHoverButton(QPushButton):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self._scale = 1.0
        self._icon_base: QIcon | None = None
        self._icon_hover: QIcon | None = None

        # SCALE ANIMATION
        self.anim_scale = QPropertyAnimation(self, b"scale", self)
        self.anim_scale.setDuration(100)
        self.anim_scale.setEasingCurve(QEasingCurve.OutBack)

        self._apply_base_style()

        # PRESS FLASH ANIMATION
        self._flash_opacity = 1.0
        self.anim_flash = QPropertyAnimation(self, b"flashOpacity", self)
        self.anim_flash.setDuration(180)
        self.anim_flash.setEasingCurve(QEasingCurve.OutQuad)


    # ---------- SCALE ----------
    def getScale(self):
        return self._scale

    def setScale(self, value):
        self._scale = value
        self.update()

    scale = Property(float, getScale, setScale)

    # ---------- FLASH ----------
    def getFlashOpacity(self):
        return self._flash_opacity

    def setFlashOpacity(self, value):
        self._flash_opacity = value
        self.update()

    flashOpacity = Property(float, getFlashOpacity, setFlashOpacity)


    # ---------- PUBLIC API ----------
    def setHoverIcons(self, base_icon: QIcon, hover_icon: QIcon):
        self._icon_base = base_icon
        self._icon_hover = hover_icon
        self.setIcon(base_icon)

    # ---------- EVENTS ----------
    def enterEvent(self, event):
        self.anim_scale.stop()
        self.anim_scale.setStartValue(self._scale)
        self.anim_scale.setEndValue(1.15)
        self.anim_scale.start()

        if self._icon_hover:
            self.setIcon(self._icon_hover)

        self._apply_hover_style()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.anim_scale.stop()
        self.anim_scale.setStartValue(self._scale)
        self.anim_scale.setEndValue(1.0)
        self.anim_scale.start()

        if self._icon_base:
            self.setIcon(self._icon_base)

        self._apply_base_style()
        super().leaveEvent(event)

    # ---------- PAINT ----------
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setOpacity(self._flash_opacity)

        w = self.width()
        h = self.height()

        painter.translate(w / 2, h / 2)
        painter.scale(self._scale, self._scale)
        painter.translate(-w / 2, -h / 2)

        option = QStyleOptionButton()
        self.initStyleOption(option)
        self.style().drawControl(QStyle.CE_PushButton, option, painter, self)

    # ---------- STYLES ----------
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
    
    def mousePressEvent(self, event):
        self.anim_flash.stop()
        self.anim_flash.setKeyValueAt(0.0, 1.0)
        self.anim_flash.setKeyValueAt(0.5, 0.1)
        self.anim_flash.setKeyValueAt(1.0, 1.0)
        self.anim_flash.start()
        super().mousePressEvent(event)



# ANIMATED VOICE BUTTON CLASS
class AnimatedVoiceButton(QPushButton):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self._scale = 1.0
        self._rotation = 0.0

        self.anim_scale = QPropertyAnimation(self, b"scale", self)
        self.anim_scale.setDuration(220)
        self.anim_scale.setEasingCurve(QEasingCurve.OutCubic)

        self.anim_rotation = QPropertyAnimation(self, b"rotation", self)
        self.anim_rotation.setDuration(440)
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
        self.anim_rotation.setEndValue(360)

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

        # Background light animation state
        self._background_light = 0.0
        self._init_background_light_animation()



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
        # --- COPY BUTTON ---

        copy_btn = AnimatedHoverButton()
        copy_btn.setIconSize(QSize(36, 36))
        copy_btn.setFixedSize(40, 40)
        copy_btn.setHoverIcons(
        QIcon(str(self.assets_images / "copy_red.png")),
        QIcon(str(self.assets_images / "copy_white.png"))
        )
        copy_btn.clicked.connect(self._copy_text)

        self.copy_button = CornerWrapper(copy_btn)

        #--- CLEAR BUTTON ---

        clear_btn = AnimatedHoverButton()
        clear_btn.setIconSize(QSize(36, 36))
        clear_btn.setFixedSize(40, 40)
        clear_btn.setHoverIcons(
        QIcon(str(self.assets_images / "delete_red.png")),
        QIcon(str(self.assets_images / "delete_white.png"))
        )
        clear_btn.clicked.connect(self._clear_text)

        self.clear_button = CornerWrapper(clear_btn)

        #--- ADD CONTACT BUTTON ---

        add_contact_btn = AnimatedHoverButton()
        add_contact_btn.setIconSize(QSize(36, 36))
        add_contact_btn.setFixedSize(40, 40)
        add_contact_btn.setHoverIcons(
        QIcon(str(self.assets_images / "add_contact_red.png")),
        QIcon(str(self.assets_images / "add_contact_white.png"))
        )
        add_contact_btn.clicked.connect(self._open_add_contact_dialog)

        self.add_contact_button = CornerWrapper(add_contact_btn)

        # --- STYLES ---

        for btn in (copy_btn, clear_btn):
            btn.setStyleSheet("""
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

        add_contact_btn.setStyleSheet("""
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

        # --- layout ---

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
        self._update_background_pixmap()
        super().resizeEvent(event)


    # ---------- BACKGROUND LIGHT ANIMATION ----------
    def _init_background_light_animation(self):
        base_pixmap = QPixmap(str(self.assets_images / "vega_background.png"))

        self.background_base = base_pixmap
        self.background_light = self._create_light_variant(base_pixmap)

        self.anim_background_light = QPropertyAnimation(
            self, b"backgroundLight", self
        )
        self.anim_background_light.setDuration(20000)
        self.anim_background_light.setStartValue(0.0)
        self.anim_background_light.setEndValue(1.0)
        self.anim_background_light.setEasingCurve(QEasingCurve.InOutSine)

        self.anim_background_light.finished.connect(
            self._reverse_background_light
        )
        self.anim_background_light.start()


    def _create_light_variant(self, pixmap: QPixmap) -> QPixmap:
        image = pixmap.toImage()

        for y in range(image.height()):
            for x in range(image.width()):
                color = QColor(image.pixel(x, y))
                h, s, v, a = color.getHsv()

                # Affect only red hues
                if h != -1 and (h < 20 or h > 340):
                    # Strong lightening toward white
                    s = max(0, int(s * 0.6))      # reduce saturation
                    v = min(255, int(v * 1.15))   # increase brightness

                    color.setHsv(h, s, v, a)
                    image.setPixelColor(x, y, color)

        return QPixmap.fromImage(image)





    def _reverse_background_light(self):
        start = self.anim_background_light.startValue()
        end = self.anim_background_light.endValue()

        self.anim_background_light.setStartValue(end)
        self.anim_background_light.setEndValue(start)
        self.anim_background_light.start()


    def getBackgroundLight(self):
        return self._background_light


    def setBackgroundLight(self, value):
        self._background_light = value
        self._update_background_pixmap()


    backgroundLight = Property(float, getBackgroundLight, setBackgroundLight)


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


    def _update_background_pixmap(self):
        self.background.setGeometry(self.rect())

        base = self.background_base.scaled(
            self.size(),
            Qt.KeepAspectRatioByExpanding,
            Qt.SmoothTransformation
        )

        light = self.background_light.scaled(
            self.size(),
            Qt.KeepAspectRatioByExpanding,
            Qt.SmoothTransformation
        )

        result = QPixmap(base.size())
        result.fill(Qt.transparent)

        painter = QPainter(result)
        painter.drawPixmap(0, 0, base)
        painter.setOpacity(self._background_light)
        painter.drawPixmap(0, 0, light)
        painter.end()

        self.background.setPixmap(result)





