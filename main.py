import sys

from PyQt6.QtCore import Qt, QSize, QRectF
from PyQt6.QtGui import (
    QIcon,
    QPixmap,
    QPainter,
    QPainterPath,
    QPen,
    QColor,
)
from PyQt6.QtWidgets import (
    QApplication,
    QDialog,
    QVBoxLayout,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QMessageBox,
    QToolButton,
    QWidget,
)

from app.services.database import DatabaseConnection
from app.services.auth import AuthService
from app.ui.main_window import PharmacyWindow


def create_eye_icon(hidden=True):
    """Create an eye or eye-with-slash icon without external image files."""

    pixmap = QPixmap(24, 24)
    pixmap.fill(Qt.GlobalColor.transparent)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)

    pen = QPen(
        QColor("#526174"),
        2,
        Qt.PenStyle.SolidLine,
        Qt.PenCapStyle.RoundCap,
        Qt.PenJoinStyle.RoundJoin,
    )

    painter.setPen(pen)
    painter.setBrush(Qt.BrushStyle.NoBrush)

    eye_path = QPainterPath()
    eye_path.moveTo(2.5, 12)
    eye_path.cubicTo(7, 5, 17, 5, 21.5, 12)
    eye_path.cubicTo(17, 19, 7, 19, 2.5, 12)

    painter.drawPath(eye_path)

    painter.setBrush(QColor("#526174"))
    painter.drawEllipse(QRectF(9, 9, 6, 6))

    if hidden:
        painter.setPen(
            QPen(
                QColor("#dc3545"),
                2,
                Qt.PenStyle.SolidLine,
                Qt.PenCapStyle.RoundCap,
            )
        )
        painter.drawLine(4, 20, 20, 4)

    painter.end()

    return QIcon(pixmap)


class LoginDialog(QDialog):

    def __init__(self, auth):
        super().__init__()

        self.auth = auth
        self.current_user = None
        self.first_admin_required = not auth.has_configured_admin()

        self.setWindowTitle("pharmacy_pos_system - Staff Access")
        self.setMinimumWidth(430)

        self.setup_ui()

    def setup_ui(self):

        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        title = QLabel("PHARMACY POS SYSTEM")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("""
            font-size: 23px;
            font-weight: bold;
            color: #176b55;
            padding: 15px;
        """)

        layout.addWidget(title)

        subtitle = QLabel(
            "Create Administrator Account"
            if self.first_admin_required
            else "Staff Login"
        )

        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("""
            font-size: 16px;
            font-weight: bold;
            color: #172033;
            padding: 5px;
        """)

        layout.addWidget(subtitle)

        form = QFormLayout()
        form.setSpacing(12)

        if self.first_admin_required:

            self.full_name = QLineEdit()
            self.full_name.setPlaceholderText("Enter administrator's full name")

            form.addRow("Full Name:", self.full_name)

        self.username = QLineEdit()
        self.username.setPlaceholderText("Enter username")

        form.addRow("Username:", self.username)

        # Password field with show/hide eye icon.
        self.password = self.add_password_field(form, "Password:")

        if self.first_admin_required:
            self.confirm_password = self.add_password_field(
                form,
                "Confirm Password:"
            )

        layout.addLayout(form)

        self.submit_button = QPushButton(
            "Create Administrator"
            if self.first_admin_required
            else "Login"
        )

        self.submit_button.setMinimumHeight(42)
        self.submit_button.clicked.connect(self.authenticate_user)

        layout.addWidget(self.submit_button)

        self.setStyleSheet("""
            QDialog {
                background-color: #f4f6f9;
            }

            QLabel {
                color: #172033;
            }

            QLineEdit {
                color: #172033;
                background-color: #ffffff;
                padding: 11px;
                border: 1px solid #cbd5e1;
                border-radius: 5px;
                selection-color: #ffffff;
                selection-background-color: #176b55;
            }

            QLineEdit:focus {
                border: 1px solid #176b55;
            }

            QLineEdit::placeholder {
                color: #8492a6;
            }

            QToolButton {
                background-color: #ffffff;
                border: 1px solid #cbd5e1;
                border-radius: 5px;
                padding: 7px;
            }

            QToolButton:hover {
                background-color: #e8f2ee;
                border: 1px solid #176b55;
            }

            QPushButton {
                background-color: #176b55;
                color: #ffffff;
                padding: 12px;
                border: none;
                border-radius: 5px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #105440;
            }
        """)

    def add_password_field(self, form, label):

        password_input = QLineEdit()
        password_input.setPlaceholderText("Enter password")
        password_input.setEchoMode(QLineEdit.EchoMode.Password)

        field_container = QWidget()

        field_layout = QHBoxLayout(field_container)
        field_layout.setContentsMargins(0, 0, 0, 0)
        field_layout.setSpacing(6)

        eye_button = QToolButton()
        eye_button.setCheckable(True)
        eye_button.setChecked(False)

        eye_button.setIcon(create_eye_icon(hidden=True))
        eye_button.setIconSize(QSize(21, 21))

        eye_button.setToolTip("Show password")
        eye_button.setAccessibleName("Show password")
        eye_button.setCursor(Qt.CursorShape.PointingHandCursor)

        eye_button.clicked.connect(
            lambda checked, field=password_input, button=eye_button:
            self.toggle_password(field, button, checked)
        )

        field_layout.addWidget(password_input, 1)
        field_layout.addWidget(eye_button)

        form.addRow(label, field_container)

        return password_input

    def toggle_password(self, password_input, button, visible):

        if visible:
            password_input.setEchoMode(QLineEdit.EchoMode.Normal)
            button.setIcon(create_eye_icon(hidden=False))
            button.setToolTip("Hide password")
            button.setAccessibleName("Hide password")

        else:
            password_input.setEchoMode(QLineEdit.EchoMode.Password)
            button.setIcon(create_eye_icon(hidden=True))
            button.setToolTip("Show password")
            button.setAccessibleName("Show password")

    def authenticate_user(self):

        username = self.username.text().strip()
        password = self.password.text()

        if not username or not password:
            QMessageBox.warning(
                self,
                "Required Information",
                "Enter your username and password."
            )
            return

        if self.first_admin_required:

            full_name = self.full_name.text().strip()
            confirm = self.confirm_password.text()

            if not full_name:
                QMessageBox.warning(
                    self,
                    "Required Information",
                    "Enter the administrator's full name."
                )
                return

            if password != confirm:
                QMessageBox.warning(
                    self,
                    "Password Error",
                    "The passwords do not match."
                )
                return

            if len(password) < 8:
                QMessageBox.warning(
                    self,
                    "Password Error",
                    "Password must contain at least 8 characters."
                )
                return

            success, message = self.auth.create_first_admin(
                full_name,
                username,
                password
            )

            if not success:
                QMessageBox.warning(
                    self,
                    "Account Creation Failed",
                    message
                )
                return

            self.current_user = self.auth.authenticate(
                username,
                password
            )

            if not self.current_user:
                QMessageBox.critical(
                    self,
                    "Login Error",
                    "Administrator account was created, "
                    "but authentication failed."
                )
                return

            QMessageBox.information(
                self,
                "Success",
                "Administrator account created successfully."
            )

            self.accept()
            return

        user = self.auth.authenticate(username, password)

        if user is None:
            QMessageBox.warning(
                self,
                "Login Failed",
                "Incorrect username or password, "
                "or your account is inactive."
            )
            return

        self.current_user = user
        self.accept()


def main():

    app = QApplication(sys.argv)
    app.setApplicationName("pharmacy_pos_system")

    # =========================================
    # APPLICATION DIALOG COLOUR SETTINGS
    # =========================================
    app.setStyleSheet(app.styleSheet() + """

        /* Dialog backgrounds */
        QDialog {
            background-color: #172B3A;
            color: #FFFFFF;
        }

        /* Dialog labels */
        QDialog QLabel {
            color: #FFFFFF;
            font-size: 13px;
            font-weight: 500;
        }

        /* Input fields */
        QDialog QLineEdit,
        QDialog QComboBox,
        QDialog QDateEdit,
        QDialog QSpinBox,
        QDialog QDoubleSpinBox,
        QDialog QTextEdit {
            background-color: #FFFFFF;
            color: #172B3A;
            border: 1px solid #CBD5E1;
            border-radius: 6px;
            padding: 8px;
        }

        /* Dialog buttons */
        QDialog QPushButton {
            background-color: #0F8790;
            color: #FFFFFF;
            font-weight: bold;
            border: none;
            border-radius: 6px;
            padding: 9px;
        }

        QDialog QPushButton:hover {
            background-color: #08717A;
        }

        /* Error and warning dialogs */
        QMessageBox {
            background-color: #172B3A;
        }

        QMessageBox QLabel {
            color: #FF6B6B;
            font-size: 13px;
            font-weight: 600;
        }

        QMessageBox QPushButton {
            background-color: #0F8790;
            color: #FFFFFF;
            min-width: 75px;
            padding: 8px;
            border-radius: 5px;
        }

    """)

    database = DatabaseConnection()

    try:

        connection = database.connect()

        if connection is None:
            QMessageBox.critical(
                None,
                "Database Error",
                "Unable to connect to PostgreSQL."
            )
            return 1

        auth = AuthService(connection)

        login = LoginDialog(auth)

        if login.exec() != QDialog.DialogCode.Accepted:
            database.disconnect()
            return 0

        current_user = login.current_user

        if not current_user:
            database.disconnect()
            return 1

        database.disconnect()

        window = PharmacyWindow(current_user)
        window.show()

        return app.exec()

    except Exception as error:

        try:
            database.disconnect()
        except Exception:
            pass

        QMessageBox.critical(
            None,
            "Application Error",
            str(error)
        )

        return 1


if __name__ == "__main__":
    sys.exit(main())