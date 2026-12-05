import uuid
import html

from datetime import datetime, date
from decimal import Decimal

from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QGridLayout, QStackedWidget, QFrame, QLabel,
    QPushButton, QTableWidget, QTableWidgetItem,
    QMessageBox, QDialog, QFormLayout, QLineEdit,
    QFileDialog, QComboBox, QCompleter, QDoubleSpinBox,
    QInputDialog, QSpinBox, QTextBrowser, QListView,
    QHeaderView, QAbstractItemView, QScrollArea
)

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QPalette
from PyQt6.QtPrintSupport import QPrinter, QPrintDialog

from app.services.database import DatabaseConnection
from app.services.auth import AuthService


class PharmacyWindow(QMainWindow):

    DISPENSING_CATEGORIES = [
        ("POM - Prescription Only", "POM"),
        ("P - Pharmacy Medicine", "PHARMACY"),
        ("OTC - Over the Counter", "OTC"),
        ("Unclassified - Review Required", "UNCLASSIFIED")
    ]

    def __init__(self, current_user):

        super().__init__()

        self.current_user = current_user
        self.role = current_user["role"]

        self.database = DatabaseConnection()
        self.connection = self.database.connect()

        if self.connection is None:
            raise RuntimeError("Database connection failed.")

        self.auth = AuthService(self.connection)

        self.setWindowTitle("pharmacy_pos_system")
        self.setMinimumSize(1300, 800)

        self.build_interface()
        self.refresh_all()

    # ==================================================
    # DATABASE OPERATIONS
    # ==================================================

    def fetch_data(self, query, parameters=None):

        try:

            with self.connection.cursor() as cursor:

                if parameters is None:
                    cursor.execute(query)
                else:
                    cursor.execute(query, parameters)

                return cursor.fetchall()

        except Exception:
            self.connection.rollback()
            raise

    def save_data(self, query, parameters=None):

        try:

            with self.connection.cursor() as cursor:

                if parameters is None:
                    cursor.execute(query)
                else:
                    cursor.execute(query, parameters)

            self.connection.commit()
            return True

        except Exception as error:

            self.connection.rollback()

            QMessageBox.critical(
                self,
                "Database Error",
                str(error)
            )

            return False

    # ==================================================
    # MAIN INTERFACE
    # ==================================================

    def build_interface(self):

        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(250)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(15, 25, 15, 20)

        brand = QLabel("PHARMACY")
        brand.setObjectName("brand")

        subtitle = QLabel("POS MANAGEMENT SYSTEM")
        subtitle.setObjectName("brandSubtitle")

        sidebar_layout.addWidget(brand)
        sidebar_layout.addWidget(subtitle)
        sidebar_layout.addSpacing(30)

        self.pages = QStackedWidget()
        self.nav_buttons = []

        all_roles = {"ADMIN", "PHARMACIST", "CASHIER"}
        pharmacy_roles = {"ADMIN", "PHARMACIST"}

        page_definitions = [
            ("Dashboard", self.dashboard_page, all_roles),
            ("Patients", self.patient_page, all_roles),
            ("Medicines", self.medicine_page, pharmacy_roles),
            ("Suppliers", self.supplier_page, pharmacy_roles),
            ("Inventory", self.inventory_page, pharmacy_roles),
            ("Prescriptions", self.prescription_page, pharmacy_roles),
            ("Point of Sale", self.sales_page, all_roles),
            ("Reports", self.reports_page, pharmacy_roles),
            ("Staff Accounts", self.staff_page, {"ADMIN"})
        ]

        for name, page_function, allowed_roles in page_definitions:

            if self.role not in allowed_roles:
                continue

            page = page_function()
            page_index = self.pages.count()

            self.pages.addWidget(page)

            button = QPushButton(name)
            button.setObjectName("navButton")
            button.setCheckable(True)

            button.clicked.connect(
                lambda checked=False, i=page_index, title=name:
                self.navigate(i, title)
            )

            sidebar_layout.addWidget(button)
            self.nav_buttons.append(button)

        sidebar_layout.addStretch()

        footer = QLabel(
            "pharmacy_pos_system\nVersion 1.0"
        )

        footer.setObjectName("sidebarFooter")
        sidebar_layout.addWidget(footer)

        content = QWidget()
        content.setObjectName("contentArea")

        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(25, 20, 25, 20)

        header = QFrame()
        header.setObjectName("topHeader")

        header_layout = QHBoxLayout(header)

        self.header_title = QLabel("Dashboard")
        self.header_title.setObjectName("headerTitle")

        user_label = QLabel(
            f"{self.current_user['full_name']} | {self.role}"
        )

        user_label.setObjectName("headerUser")

        header_layout.addWidget(self.header_title)
        header_layout.addStretch()
        header_layout.addWidget(user_label)

        logout_button = QPushButton("Logout")
        logout_button.clicked.connect(self.logout)

        header_layout.addWidget(logout_button)

        content_layout.addWidget(header)
        content_layout.addSpacing(20)
        content_layout.addWidget(self.pages)

        main_layout.addWidget(sidebar)
        main_layout.addWidget(content)

        # APPLICATION STYLE

        self.setStyleSheet("""

            QMainWindow {
                background-color: #F3F6FA;
            }

            QWidget {
                font-family: "Segoe UI";
            }

            QFrame#sidebar {
                background-color: #142B45;
            }

            QLabel#brand {
                color: #FFFFFF;
                font-size: 25px;
                font-weight: bold;
            }

            QLabel#brandSubtitle {
                color: #A9C4D8;
                font-size: 9px;
            }

            QPushButton#navButton {
                background-color: transparent;
                color: #CAD5E0;
                text-align: left;
                padding: 13px;
                border-radius: 6px;
                font-size: 13px;
            }

            QPushButton#navButton:hover {
                background-color: #244665;
                color: #FFFFFF;
            }

            QPushButton#navButton:checked {
                background-color: #087F8C;
                color: #FFFFFF;
                font-weight: bold;
            }

            QLabel#sidebarFooter {
                color: #A9C4D8;
                font-size: 10px;
            }

            QFrame#topHeader {
                background-color: #FFFFFF;
                border-radius: 8px;
            }

            QLabel#headerTitle {
                color: #142B45;
                font-size: 21px;
                font-weight: bold;
            }

            QLabel#headerUser {
                color: #087F8C;
                font-weight: bold;
            }

            QFrame#statCard {
                background-color: #FFFFFF;
                border: 1px solid #E1E8F0;
                border-radius: 10px;
            }

            QLabel#cardTitle {
                color: #718096;
                font-size: 12px;
            }

            QLabel#statValue {
                color: #142B45;
                font-size: 23px;
                font-weight: bold;
            }

            QLabel {
                color: #263B53;
            }

            QPushButton {
                background-color: #087F8C;
                color: #FFFFFF;
                padding: 10px 14px;
                border-radius: 5px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #066570;
            }

            QLineEdit,
            QComboBox,
            QDoubleSpinBox,
            QSpinBox {
                background-color: #FFFFFF;
                color: #142B45;
                padding: 9px;
                border: 1px solid #CCD6E0;
                border-radius: 5px;
            }

            QTableWidget {
                background-color: #FFFFFF;
                color: #263B53;
                gridline-color: #E5EAF0;
                selection-background-color: #DCEFF0;
                selection-color: #142B45;
                alternate-background-color: #F5F8FB;
            }

            QHeaderView::section {
                background-color: #142B45;
                color: #FFFFFF;
                padding: 9px;
                font-weight: bold;
            }

            QDialog {
                background-color: #172B3A;
            }

            QDialog QLabel {
                color: #FFFFFF;
                font-size: 13px;
                font-weight: 500;
            }

            QDialog QLineEdit,
            QDialog QComboBox,
            QDialog QDoubleSpinBox,
            QDialog QSpinBox {
                background-color: #FFFFFF;
                color: #142B45;
                border: 1px solid #CBD5E1;
                border-radius: 6px;
                padding: 8px;
            }

            QDialog QPushButton {
                background-color: #087F8C;
                color: #FFFFFF;
                border: none;
                border-radius: 6px;
                padding: 10px;
                font-weight: bold;
            }

            QDialog QPushButton:hover {
                background-color: #066570;
            }

            QMessageBox {
                background-color: #172B3A;
            }

            QMessageBox QLabel {
                color: #FFFFFF;
                font-size: 14px;
                font-weight: bold;
            }

            QMessageBox QPushButton {
                background-color: #087F8C;
                color: #FFFFFF;
                min-width: 85px;
                padding: 8px;
                border: none;
                border-radius: 5px;
                font-weight: bold;
            }

        """)

        if self.nav_buttons:
            self.nav_buttons[0].setChecked(True)

    def navigate(self, index, title):

        self.pages.setCurrentIndex(index)
        self.header_title.setText(title)

        for button in self.nav_buttons:
            button.setChecked(button.text() == title)

    def logout(self):

        answer = QMessageBox.question(
            self,
            "Logout",
            "Are you sure you want to log out?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        if answer == QMessageBox.StandardButton.Yes:
            QApplication.quit()

    # ==================================================
    # REUSABLE TABLE METHODS
    # ==================================================

    def create_table(self, headers):

        table = QTableWidget()

        table.setColumnCount(len(headers))
        table.setHorizontalHeaderLabels(headers)

        table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        table.setAlternatingRowColors(True)
        table.setSortingEnabled(True)
        table.horizontalHeader().setStretchLastSection(True)

        return table

    def populate_table(self, table, records):

        table.setSortingEnabled(False)
        table.setRowCount(len(records))

        for row, record in enumerate(records):

            for column, value in enumerate(record):

                if hasattr(value, "strftime"):
                    display_value = value.strftime("%Y-%m-%d")

                elif value is None:
                    display_value = ""

                else:
                    display_value = str(value)

                item = QTableWidgetItem(display_value)
                table.setItem(row, column, item)

        table.resizeColumnsToContents()
        table.setSortingEnabled(True)

    def selected_id(self, table):

        row = table.currentRow()

        if row < 0:

            QMessageBox.warning(
                self,
                "Selection Required",
                "Select a record from the table first."
            )

            return None

        item = table.item(row, 0)

        if item is None:
            return None

        return int(item.text())

    # ==================================================
    # DISPENSING CATEGORY HELPERS
    # ==================================================

    def create_category_dropdown(self, selected="UNCLASSIFIED"):

        combo = self.create_dropdown()

        for label, code in self.DISPENSING_CATEGORIES:
            combo.addItem(label, code)

        index = combo.findData(selected)

        if index >= 0:
            combo.setCurrentIndex(index)

        return combo

    def category_label(self, category):

        labels = {
            "POM": "POM - Prescription Only",
            "PHARMACY": "P - Pharmacy Medicine",
            "OTC": "OTC - Over the Counter",
            "UNCLASSIFIED": "Unclassified - Review Required"
        }

        return labels.get(category, "Unclassified - Review Required")

    def sync_prescription_flag(self, category):

        # Keep the old Boolean field compatible with existing code.
        return category == "POM"

    # ==================================================
    # DASHBOARD
    # ==================================================

    def dashboard_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)

        heading = QLabel("Dashboard Overview")
        heading.setStyleSheet(
            "font-size: 24px; font-weight: bold; color: #142B45;"
        )

        layout.addWidget(heading)

        self.patient_count = QLabel("0")
        self.medicine_count = QLabel("0")
        self.stock_count = QLabel("0")
        self.revenue_count = QLabel("0")
        self.low_stock_count = QLabel("0")
        self.expired_count = QLabel("0")

        statistics = [
            ("Registered Patients", self.patient_count),
            ("Registered Medicines", self.medicine_count),
            ("Available Stock", self.stock_count),
            ("Today's Revenue", self.revenue_count),
            ("Low Stock Medicines", self.low_stock_count),
            ("Expired Batches", self.expired_count)
        ]

        grid = QGridLayout()

        for index, (title, value) in enumerate(statistics):

            card = QFrame()
            card.setObjectName("statCard")

            card_layout = QVBoxLayout(card)

            title_label = QLabel(title)
            title_label.setObjectName("cardTitle")

            value.setObjectName("statValue")

            card_layout.addWidget(title_label)
            card_layout.addWidget(value)

            grid.addWidget(card, index // 3, index % 3)

        layout.addLayout(grid)

        refresh = QPushButton("Refresh Dashboard")
        refresh.clicked.connect(self.refresh_all)

        layout.addWidget(refresh)
        layout.addStretch()

        return page

    def refresh_dashboard(self):

        queries = {

            "patients": """
                SELECT COUNT(*) FROM patients
            """,

            "medicines": """
                SELECT COUNT(*) FROM medicines
                WHERE is_active = TRUE
            """,

            "stock": """
                SELECT COALESCE(SUM(quantity_available), 0)
                FROM medicine_batches
                WHERE expiry_date >= CURRENT_DATE
            """,

            "revenue": """
                SELECT COALESCE(SUM(total_amount), 0)
                FROM sales
                WHERE status = 'COMPLETED'
                  AND sale_date::DATE = CURRENT_DATE
            """,

            "low_stock": """
                SELECT COUNT(*)
                FROM (
                    SELECT m.medicine_id
                    FROM medicines m
                    LEFT JOIN medicine_batches b
                        ON b.medicine_id = m.medicine_id
                       AND b.expiry_date >= CURRENT_DATE
                    WHERE m.is_active = TRUE
                    GROUP BY m.medicine_id, m.reorder_level
                    HAVING COALESCE(
                        SUM(b.quantity_available), 0
                    ) <= m.reorder_level
                ) AS low_items
            """,

            "expired": """
                SELECT COUNT(*)
                FROM medicine_batches
                WHERE expiry_date < CURRENT_DATE
                  AND quantity_available > 0
            """
        }

        values = {}

        for key, query in queries.items():
            values[key] = self.fetch_data(query)[0][0]

        self.patient_count.setText(str(values["patients"]))
        self.medicine_count.setText(str(values["medicines"]))
        self.stock_count.setText(f"{values['stock']:,}")

        self.revenue_count.setText(
            f"NLe {values['revenue']:,.2f}"
        )

        self.low_stock_count.setText(str(values["low_stock"]))
        self.expired_count.setText(str(values["expired"]))

    # ==================================================
    # PATIENT MANAGEMENT
    # ==================================================

    def patient_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)

        heading = QLabel("Patient Management")

        self.patient_search = QLineEdit()
        self.patient_search.setPlaceholderText(
            "Search patient name, number or telephone..."
        )

        self.patient_search.textChanged.connect(
            self.search_patients
        )

        self.patient_table = self.create_table([
            "Patient ID",
            "Patient Number",
            "First Name",
            "Last Name",
            "Gender",
            "Phone"
        ])

        buttons = QHBoxLayout()

        add = QPushButton("Register Patient")
        edit = QPushButton("Edit Patient")
        delete = QPushButton("Delete Patient")
        refresh = QPushButton("Refresh")

        add.clicked.connect(self.add_patient)
        edit.clicked.connect(self.edit_patient)
        delete.clicked.connect(self.delete_patient)
        refresh.clicked.connect(self.refresh_patients)

        if self.role == "CASHIER":
            add.hide()
            edit.hide()
            delete.hide()

        buttons.addWidget(add)
        buttons.addWidget(edit)
        buttons.addWidget(delete)
        buttons.addWidget(refresh)

        layout.addWidget(heading)
        layout.addWidget(self.patient_search)
        layout.addLayout(buttons)
        layout.addWidget(self.patient_table)

        return page

    def search_patients(self, text=None):

        if text is None:
            text = self.patient_search.text()

        text = text.strip()
        pattern = f"%{text}%"

        records = self.fetch_data("""
            SELECT
                patient_id,
                patient_number,
                first_name,
                last_name,
                gender,
                phone
            FROM patients
            WHERE
                %s = ''
                OR patient_number ILIKE %s
                OR first_name ILIKE %s
                OR last_name ILIKE %s
                OR (first_name || ' ' || last_name) ILIKE %s
                OR COALESCE(phone, '') ILIKE %s
            ORDER BY patient_id DESC
        """, (text, pattern, pattern, pattern, pattern, pattern))

        self.populate_table(self.patient_table, records)

    def refresh_patients(self):
        self.search_patients(self.patient_search.text())

    def add_patient(self):

        dialog = QDialog(self)
        dialog.setWindowTitle("Register Patient")

        form = QFormLayout(dialog)

        first = QLineEdit()
        last = QLineEdit()
        phone = QLineEdit()

        gender = self.create_dropdown()
        gender.addItems(["Male", "Female", "Other"])

        form.addRow("First Name:", first)
        form.addRow("Last Name:", last)
        form.addRow("Phone:", phone)
        form.addRow("Gender:", gender)

        save = QPushButton("Save Patient")
        form.addRow(save)

        def submit():

            if not first.text().strip() or not last.text().strip():

                QMessageBox.warning(
                    dialog,
                    "Validation",
                    "First name and last name are required."
                )

                return

            patient_number = "PAT-" + uuid.uuid4().hex[:8].upper()

            if self.save_data("""
                INSERT INTO patients (
                    patient_number,
                    first_name,
                    last_name,
                    phone,
                    gender
                )
                VALUES (%s, %s, %s, %s, %s)
            """, (
                patient_number,
                first.text().strip(),
                last.text().strip(),
                phone.text().strip(),
                gender.currentText()
            )):

                QMessageBox.information(
                    dialog,
                    "Saved",
                    f"Patient registered: {patient_number}"
                )

                dialog.accept()
                self.refresh_all()

        save.clicked.connect(submit)
        dialog.exec()

    def edit_patient(self):

        patient_id = self.selected_id(self.patient_table)

        if patient_id is None:
            return

        record = self.fetch_data("""
            SELECT first_name, last_name, gender, phone
            FROM patients
            WHERE patient_id = %s
        """, (patient_id,))

        if not record:
            return

        r = record[0]

        dialog = QDialog(self)
        dialog.setWindowTitle("Update Patient")

        form = QFormLayout(dialog)

        first = QLineEdit(r[0])
        last = QLineEdit(r[1])
        phone = QLineEdit(r[3] or "")

        gender = self.create_dropdown()
        gender.addItems(["Male", "Female", "Other"])

        if r[2] in ["Male", "Female", "Other"]:
            gender.setCurrentText(r[2])

        form.addRow("First Name:", first)
        form.addRow("Last Name:", last)
        form.addRow("Phone:", phone)
        form.addRow("Gender:", gender)

        save = QPushButton("Update Patient")
        form.addRow(save)

        def submit():

            if self.save_data("""
                UPDATE patients
                SET first_name = %s,
                    last_name = %s,
                    phone = %s,
                    gender = %s
                WHERE patient_id = %s
            """, (
                first.text().strip(),
                last.text().strip(),
                phone.text().strip(),
                gender.currentText(),
                patient_id
            )):

                dialog.accept()
                self.refresh_all()

        save.clicked.connect(submit)
        dialog.exec()

    def delete_patient(self):

        patient_id = self.selected_id(self.patient_table)

        if patient_id is None:
            return

        answer = QMessageBox.question(
            self,
            "Delete Patient",
            "Delete this patient? Patients connected to sales "
            "or prescriptions cannot be deleted."
        )

        if answer == QMessageBox.StandardButton.Yes:

            self.save_data("""
                DELETE FROM patients
                WHERE patient_id = %s
            """, (patient_id,))

            self.refresh_all()

    # ==================================================
    # MEDICINE MANAGEMENT
    # ==================================================

    def medicine_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)

        heading = QLabel("Medicine Management")

        self.medicine_search = QLineEdit()
        self.medicine_search.setPlaceholderText(
            "Search by generic name or brand..."
        )

        self.medicine_search.textChanged.connect(
            self.search_medicines
        )

        self.medicine_table = self.create_table([
            "Medicine ID",
            "Generic Name",
            "Brand Name",
            "Strength",
            "Price",
            "Quantity Left",
            "Nearest Expiry",
            "Dispensing Category"
        ])

        buttons = QHBoxLayout()

        add = QPushButton("Add Medicine")
        edit = QPushButton("Edit Medicine")
        deactivate = QPushButton("Deactivate")
        refresh = QPushButton("Refresh")

        add.clicked.connect(self.add_medicine)
        edit.clicked.connect(self.edit_medicine)
        deactivate.clicked.connect(self.deactivate_medicine)
        refresh.clicked.connect(self.refresh_medicines)

        buttons.addWidget(add)
        buttons.addWidget(edit)
        buttons.addWidget(deactivate)
        buttons.addWidget(refresh)

        layout.addWidget(heading)
        layout.addWidget(self.medicine_search)
        layout.addLayout(buttons)
        layout.addWidget(self.medicine_table)

        return page

    def search_medicines(self, text=None):

        if text is None:
            text = self.medicine_search.text()

        pattern = f"%{text.strip()}%"

        records = self.fetch_data("""
            SELECT
                m.medicine_id,
                m.generic_name,
                COALESCE(m.brand_name, 'Generic'),
                m.strength,
                m.selling_price,

                COALESCE(
                    SUM(
                        CASE
                            WHEN b.expiry_date >= CURRENT_DATE
                            THEN b.quantity_available
                            ELSE 0
                        END
                    ), 0
                ),

                MIN(b.expiry_date) FILTER (
                    WHERE b.expiry_date >= CURRENT_DATE
                      AND b.quantity_available > 0
                ),

                COALESCE(
                    m.dispensing_category,
                    'UNCLASSIFIED'
                )

            FROM medicines m

            LEFT JOIN medicine_batches b
                ON b.medicine_id = m.medicine_id

            WHERE m.is_active = TRUE
              AND (
                  %s = ''
                  OR m.generic_name ILIKE %s
                  OR COALESCE(m.brand_name, '') ILIKE %s
              )

            GROUP BY
                m.medicine_id,
                m.generic_name,
                m.brand_name,
                m.strength,
                m.selling_price,
                m.dispensing_category

            ORDER BY m.generic_name
        """, (text.strip(), pattern, pattern))

        self.populate_table(self.medicine_table, records)

    def refresh_medicines(self):
        self.search_medicines(self.medicine_search.text())

    def add_medicine(self):

        dialog = QDialog(self)
        dialog.setWindowTitle("Register Medicine")

        form = QFormLayout(dialog)

        generic = QLineEdit()
        brand = QLineEdit()
        strength = QLineEdit()
        dosage = QLineEdit()

        price = QDoubleSpinBox()
        price.setRange(0.01, 1000000)
        price.setDecimals(2)

        reorder = QSpinBox()
        reorder.setRange(0, 100000)

        category = self.create_category_dropdown()

        form.addRow("Generic Name:", generic)
        form.addRow("Brand Name:", brand)
        form.addRow("Strength:", strength)
        form.addRow("Dosage Form:", dosage)
        form.addRow("Selling Price:", price)
        form.addRow("Reorder Level:", reorder)
        form.addRow("Dispensing Category:", category)

        save = QPushButton("Save Medicine")
        form.addRow(save)

        def submit():

            if not generic.text().strip():

                QMessageBox.warning(
                    dialog,
                    "Validation",
                    "Generic medicine name is required."
                )

                return

            selected_category = category.currentData()

            if not selected_category:
                QMessageBox.warning(
                    dialog,
                    "Classification Required",
                    "Select a dispensing category."
                )
                return

            if self.save_data("""
                INSERT INTO medicines (
                    generic_name,
                    brand_name,
                    strength,
                    dosage_form,
                    selling_price,
                    reorder_level,
                    requires_prescription,
                    dispensing_category
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                generic.text().strip(),
                brand.text().strip() or None,
                strength.text().strip() or None,
                dosage.text().strip() or None,
                price.value(),
                reorder.value(),
                self.sync_prescription_flag(selected_category),
                selected_category
            )):

                dialog.accept()
                self.refresh_all()

        save.clicked.connect(submit)
        dialog.exec()

    def edit_medicine(self):

        medicine_id = self.selected_id(self.medicine_table)

        if medicine_id is None:
            return

        record = self.fetch_data("""
            SELECT
                generic_name,
                brand_name,
                strength,
                dosage_form,
                selling_price,
                reorder_level,
                requires_prescription,
                dispensing_category
            FROM medicines
            WHERE medicine_id = %s
        """, (medicine_id,))

        if not record:
            return

        r = record[0]

        dialog = QDialog(self)
        dialog.setWindowTitle("Update Medicine")

        form = QFormLayout(dialog)

        generic = QLineEdit(r[0])
        brand = QLineEdit(r[1] or "")
        strength = QLineEdit(r[2] or "")
        dosage = QLineEdit(r[3] or "")

        price = QDoubleSpinBox()
        price.setRange(0.01, 1000000)
        price.setDecimals(2)
        price.setValue(float(r[4]))

        reorder = QSpinBox()
        reorder.setRange(0, 100000)
        reorder.setValue(r[5])

        current_category = r[7] or "UNCLASSIFIED"
        category = self.create_category_dropdown(current_category)

        form.addRow("Generic Name:", generic)
        form.addRow("Brand Name:", brand)
        form.addRow("Strength:", strength)
        form.addRow("Dosage Form:", dosage)
        form.addRow("Selling Price:", price)
        form.addRow("Reorder Level:", reorder)
        form.addRow("Dispensing Category:", category)

        save = QPushButton("Update Medicine")
        form.addRow(save)

        def submit():

            selected_category = category.currentData()

            if not selected_category:
                QMessageBox.warning(
                    dialog,
                    "Classification Required",
                    "Select a dispensing category."
                )
                return

            if self.save_data("""
                UPDATE medicines
                SET
                    generic_name = %s,
                    brand_name = %s,
                    strength = %s,
                    dosage_form = %s,
                    selling_price = %s,
                    reorder_level = %s,
                    requires_prescription = %s,
                    dispensing_category = %s
                WHERE medicine_id = %s
            """, (
                generic.text().strip(),
                brand.text().strip() or None,
                strength.text().strip() or None,
                dosage.text().strip() or None,
                price.value(),
                reorder.value(),
                self.sync_prescription_flag(selected_category),
                selected_category,
                medicine_id
            )):

                dialog.accept()
                self.refresh_all()

        save.clicked.connect(submit)
        dialog.exec()

    def deactivate_medicine(self):

        medicine_id = self.selected_id(self.medicine_table)

        if medicine_id is None:
            return

        answer = QMessageBox.question(
            self,
            "Deactivate Medicine",
            "Deactivate this medicine?"
        )

        if answer == QMessageBox.StandardButton.Yes:

            self.save_data("""
                UPDATE medicines
                SET is_active = FALSE
                WHERE medicine_id = %s
            """, (medicine_id,))

            self.refresh_all()

    # ==================================================
    # SUPPLIER MANAGEMENT
    # ==================================================

    def supplier_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)

        heading = QLabel("Supplier Management")

        self.supplier_search = QLineEdit()
        self.supplier_search.setPlaceholderText(
            "Search supplier name or telephone..."
        )

        self.supplier_search.textChanged.connect(
            self.search_suppliers
        )

        self.supplier_table = self.create_table([
            "Supplier ID",
            "Supplier Name",
            "Phone",
            "Email",
            "Address"
        ])

        buttons = QHBoxLayout()

        add = QPushButton("Add Supplier")
        edit = QPushButton("Edit Supplier")
        delete = QPushButton("Delete Supplier")
        refresh = QPushButton("Refresh")

        add.clicked.connect(self.add_supplier)
        edit.clicked.connect(self.edit_supplier)
        delete.clicked.connect(self.delete_supplier)
        refresh.clicked.connect(self.refresh_suppliers)

        if self.role != "ADMIN":
            add.hide()
            edit.hide()
            delete.hide()

        buttons.addWidget(add)
        buttons.addWidget(edit)
        buttons.addWidget(delete)
        buttons.addWidget(refresh)

        layout.addWidget(heading)
        layout.addWidget(self.supplier_search)
        layout.addLayout(buttons)
        layout.addWidget(self.supplier_table)

        return page

    def search_suppliers(self, text=None):

        if text is None:
            text = self.supplier_search.text()

        pattern = f"%{text.strip()}%"

        records = self.fetch_data("""
            SELECT
                supplier_id,
                supplier_name,
                phone,
                email,
                address
            FROM suppliers
            WHERE %s = ''
               OR supplier_name ILIKE %s
               OR COALESCE(phone, '') ILIKE %s
            ORDER BY supplier_name
        """, (text.strip(), pattern, pattern))

        self.populate_table(self.supplier_table, records)

    def refresh_suppliers(self):
        self.search_suppliers(self.supplier_search.text())

    def add_supplier(self):

        if self.role != "ADMIN":
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("Register Supplier")

        form = QFormLayout(dialog)

        name = QLineEdit()
        phone = QLineEdit()
        email = QLineEdit()
        address = QLineEdit()

        form.addRow("Supplier Name:", name)
        form.addRow("Telephone:", phone)
        form.addRow("Email:", email)
        form.addRow("Address:", address)

        save = QPushButton("Save Supplier")
        form.addRow(save)

        def submit():

            if not name.text().strip():

                QMessageBox.warning(
                    dialog,
                    "Validation",
                    "Supplier name is required."
                )

                return

            if self.save_data("""
                INSERT INTO suppliers (
                    supplier_name,
                    phone,
                    email,
                    address
                )
                VALUES (%s, %s, %s, %s)
            """, (
                name.text().strip(),
                phone.text().strip(),
                email.text().strip(),
                address.text().strip()
            )):

                dialog.accept()
                self.refresh_all()

        save.clicked.connect(submit)
        dialog.exec()

    def edit_supplier(self):

        if self.role != "ADMIN":
            return

        supplier_id = self.selected_id(self.supplier_table)

        if supplier_id is None:
            return

        record = self.fetch_data("""
            SELECT supplier_name, phone, email, address
            FROM suppliers
            WHERE supplier_id = %s
        """, (supplier_id,))

        if not record:
            return

        r = record[0]

        dialog = QDialog(self)
        dialog.setWindowTitle("Update Supplier")

        form = QFormLayout(dialog)

        name = QLineEdit(r[0])
        phone = QLineEdit(r[1] or "")
        email = QLineEdit(r[2] or "")
        address = QLineEdit(r[3] or "")

        form.addRow("Supplier Name:", name)
        form.addRow("Telephone:", phone)
        form.addRow("Email:", email)
        form.addRow("Address:", address)

        save = QPushButton("Update Supplier")
        form.addRow(save)

        def submit():

            if self.save_data("""
                UPDATE suppliers
                SET supplier_name = %s,
                    phone = %s,
                    email = %s,
                    address = %s
                WHERE supplier_id = %s
            """, (
                name.text().strip(),
                phone.text().strip(),
                email.text().strip(),
                address.text().strip(),
                supplier_id
            )):

                dialog.accept()
                self.refresh_all()

        save.clicked.connect(submit)
        dialog.exec()

    def delete_supplier(self):

        if self.role != "ADMIN":
            return

        supplier_id = self.selected_id(self.supplier_table)

        if supplier_id is None:
            return

        answer = QMessageBox.question(
            self,
            "Delete Supplier",
            "Delete this supplier? Suppliers linked to existing "
            "medicine batches cannot be deleted."
        )

        if answer == QMessageBox.StandardButton.Yes:

            self.save_data("""
                DELETE FROM suppliers
                WHERE supplier_id = %s
            """, (supplier_id,))

            self.refresh_all()

    # ==================================================
    # INVENTORY MANAGEMENT
    # ==================================================

    def inventory_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)

        heading = QLabel("Inventory and Stock Control")

        self.inventory_search = QLineEdit()
        self.inventory_search.setPlaceholderText(
            "Search medicine, batch number or supplier..."
        )

        self.inventory_search.textChanged.connect(
            self.search_inventory
        )

        self.inventory_table = self.create_table([
            "Batch ID",
            "Medicine",
            "Supplier",
            "Batch Number",
            "Expiry Date",
            "Quantity Left",
            "Cost Price"
        ])

        buttons = QHBoxLayout()

        receive = QPushButton("Receive Stock")
        adjust = QPushButton("Adjust Stock")
        refresh = QPushButton("Refresh")

        receive.clicked.connect(self.receive_stock)
        adjust.clicked.connect(self.adjust_stock)
        refresh.clicked.connect(self.refresh_inventory)

        buttons.addWidget(receive)
        buttons.addWidget(adjust)
        buttons.addWidget(refresh)

        layout.addWidget(heading)
        layout.addWidget(self.inventory_search)
        layout.addLayout(buttons)
        layout.addWidget(self.inventory_table)

        return page

    def search_inventory(self, text=None):

        if text is None:
            text = self.inventory_search.text()

        pattern = f"%{text.strip()}%"

        records = self.fetch_data("""
            SELECT
                b.batch_id,
                m.generic_name,
                COALESCE(s.supplier_name, 'Unknown'),
                b.batch_number,
                b.expiry_date,
                b.quantity_available,
                b.cost_price
            FROM medicine_batches b
            JOIN medicines m
                ON m.medicine_id = b.medicine_id
            LEFT JOIN suppliers s
                ON s.supplier_id = b.supplier_id
            WHERE %s = ''
               OR m.generic_name ILIKE %s
               OR b.batch_number ILIKE %s
               OR COALESCE(s.supplier_name, '') ILIKE %s
            ORDER BY b.expiry_date
        """, (text.strip(), pattern, pattern, pattern))

        self.populate_table(self.inventory_table, records)

    def refresh_inventory(self):
        self.search_inventory(self.inventory_search.text())

    def receive_stock(self):

        medicines = self.fetch_data("""
            SELECT medicine_id, generic_name
            FROM medicines
            WHERE is_active = TRUE
            ORDER BY generic_name
        """)

        suppliers = self.fetch_data("""
            SELECT supplier_id, supplier_name
            FROM suppliers
            ORDER BY supplier_name
        """)

        if not medicines or not suppliers:

            QMessageBox.warning(
                self,
                "Missing Information",
                "Register medicines and suppliers first."
            )

            return

        dialog = QDialog(self)
        dialog.setWindowTitle("Receive Stock")
        dialog.setMinimumWidth(680)

        form = QFormLayout(dialog)
        form.setContentsMargins(20, 20, 20, 20)
        form.setSpacing(14)

        medicine = self.create_dropdown()
        self.configure_dropdown(medicine, 400, searchable=True)

        medicine.lineEdit().setPlaceholderText(
            "Type medicine name..."
        )

        for item in medicines:
            medicine.addItem(item[1], item[0])

        supplier = self.create_dropdown()
        self.configure_dropdown(supplier, 350, searchable=True)

        supplier.lineEdit().setPlaceholderText(
            "Type supplier name..."
        )

        for item in suppliers:
            supplier.addItem(item[1], item[0])

        batch = QLineEdit()
        batch.setPlaceholderText("Enter batch number")

        expiry = QLineEdit()
        expiry.setPlaceholderText("YYYY-MM-DD or YYYY/MM/DD")

        quantity = QSpinBox()
        quantity.setRange(1, 100000)
        quantity.setValue(50)

        cost = QDoubleSpinBox()
        cost.setRange(0, 1000000)
        cost.setDecimals(2)

        form.addRow("Medicine:", medicine)
        form.addRow("Supplier:", supplier)
        form.addRow("Batch Number:", batch)
        form.addRow("Expiry Date:", expiry)
        form.addRow("Quantity:", quantity)
        form.addRow("Purchase Cost:", cost)

        save = QPushButton("Receive Stock")
        form.addRow(save)

        def save_stock():

            try:

                medicine_id = medicine.currentData()
                supplier_id = supplier.currentData()

                batch_number = batch.text().strip()
                expiry_text = expiry.text().strip()

                stock_quantity = quantity.value()
                purchase_cost = cost.value()

                if medicine_id is None:
                    raise ValueError("Please select a medicine.")

                if supplier_id is None:
                    raise ValueError("Please select a supplier.")

                if not batch_number:
                    raise ValueError("Batch number is required.")

                if not expiry_text:
                    raise ValueError("Expiry date is required.")

                expiry_date = None

                for date_format in ("%Y-%m-%d", "%Y/%m/%d"):

                    try:

                        expiry_date = datetime.strptime(
                            expiry_text,
                            date_format
                        ).date()

                        break

                    except ValueError:
                        continue

                if expiry_date is None:
                    raise ValueError(
                        "Invalid expiry date. Use YYYY-MM-DD "
                        "or YYYY/MM/DD."
                    )

                if expiry_date < date.today():
                    raise ValueError(
                        "This medicine has already expired."
                    )

                user_id = self.current_user["user_id"]

                with self.connection.cursor() as cursor:

                    cursor.execute("""
                        INSERT INTO medicine_batches (
                            medicine_id,
                            supplier_id,
                            batch_number,
                            expiry_date,
                            quantity_received,
                            quantity_available,
                            cost_price
                        )
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                        RETURNING batch_id
                    """, (
                        medicine_id,
                        supplier_id,
                        batch_number,
                        expiry_date,
                        stock_quantity,
                        stock_quantity,
                        purchase_cost
                    ))

                    batch_id = cursor.fetchone()[0]

                    cursor.execute("""
                        INSERT INTO stock_movements (
                            batch_id,
                            user_id,
                            movement_type,
                            quantity,
                            reference
                        )
                        VALUES (%s, %s, %s, %s, %s)
                    """, (
                        batch_id,
                        user_id,
                        "PURCHASE",
                        stock_quantity,
                        f"Stock received: {batch_number}"
                    ))

                self.connection.commit()

                QMessageBox.information(
                    dialog,
                    "Stock Received",
                    "Medicine stock has been received successfully."
                )

                dialog.accept()
                self.refresh_all()

            except Exception as error:

                self.connection.rollback()

                QMessageBox.critical(
                    dialog,
                    "Stock Error",
                    str(error)
                )

        save.clicked.connect(save_stock)
        dialog.exec()

    def adjust_stock(self):

        batch_id = self.selected_id(self.inventory_table)

        if batch_id is None:
            return

        delta, accepted = QInputDialog.getInt(
            self,
            "Stock Adjustment",
            "Enter adjustment (+ to add, - to remove):",
            1,
            -100000,
            100000
        )

        if not accepted or delta == 0:
            return

        reason, accepted = QInputDialog.getText(
            self,
            "Adjustment Reason",
            "Enter reason for adjustment:"
        )

        if not accepted or not reason.strip():
            return

        try:

            with self.connection.cursor() as cursor:

                cursor.execute("""
                    SELECT quantity_available
                    FROM medicine_batches
                    WHERE batch_id = %s
                    FOR UPDATE
                """, (batch_id,))

                current = cursor.fetchone()

                if current is None:
                    raise ValueError(
                        "The selected batch no longer exists."
                    )

                current_quantity = current[0]
                new_quantity = current_quantity + delta

                if new_quantity < 0:
                    raise ValueError("Stock cannot become negative.")

                cursor.execute("""
                    UPDATE medicine_batches
                    SET quantity_available = %s,
                        quantity_received = GREATEST(
                            quantity_received, %s
                        )
                    WHERE batch_id = %s
                """, (
                    new_quantity,
                    new_quantity,
                    batch_id
                ))

                cursor.execute("""
                    INSERT INTO stock_movements (
                        batch_id,
                        user_id,
                        movement_type,
                        quantity,
                        reference
                    )
                    VALUES (%s, %s, 'ADJUSTMENT', %s, %s)
                """, (
                    batch_id,
                    self.current_user["user_id"],
                    delta,
                    reason.strip()
                ))

            self.connection.commit()

            QMessageBox.information(
                self,
                "Stock Adjusted",
                f"Previous Stock: {current_quantity}\n"
                f"Adjustment: {delta}\n"
                f"New Stock: {new_quantity}"
            )

            self.refresh_all()

        except Exception as error:

            self.connection.rollback()

            QMessageBox.critical(
                self,
                "Adjustment Error",
                str(error)
            )

    # ==================================================
    # PRESCRIPTION MANAGEMENT
    # ==================================================

    def prescription_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)

        heading = QLabel("Prescription Management")

        self.prescription_search = QLineEdit()
        self.prescription_search.setPlaceholderText(
            "Search patient or prescription..."
        )

        self.prescription_search.textChanged.connect(
            self.search_prescriptions
        )

        self.prescription_table = self.create_table([
            "Prescription ID",
            "Patient Name",
            "Patient Number",
            "Medicine",
            "Prescribed By",
            "Date",
            "Quantity",
            "Status"
        ])

        buttons = QHBoxLayout()

        add = QPushButton("Create Prescription")
        update = QPushButton("Update Status")
        refresh = QPushButton("Refresh")

        add.clicked.connect(self.add_prescription)
        update.clicked.connect(self.update_prescription_status)
        refresh.clicked.connect(self.refresh_prescriptions)

        buttons.addWidget(add)
        buttons.addWidget(update)
        buttons.addWidget(refresh)

        layout.addWidget(heading)
        layout.addWidget(self.prescription_search)
        layout.addLayout(buttons)
        layout.addWidget(self.prescription_table)

        return page

    def search_prescriptions(self, text=None):

        if text is None:
            text = self.prescription_search.text()

        pattern = f"%{text.strip()}%"

        records = self.fetch_data("""
            SELECT
                p.prescription_id,
                pat.first_name || ' ' || pat.last_name,
                pat.patient_number,
                m.generic_name,
                p.prescribed_by,
                p.prescription_date,
                pi.prescribed_quantity,
                p.status
            FROM prescriptions p
            JOIN patients pat
                ON pat.patient_id = p.patient_id
            LEFT JOIN prescription_items pi
                ON pi.prescription_id = p.prescription_id
            LEFT JOIN medicines m
                ON m.medicine_id = pi.medicine_id
            WHERE %s = ''
               OR pat.first_name ILIKE %s
               OR pat.last_name ILIKE %s
               OR pat.patient_number ILIKE %s
            ORDER BY p.prescription_id DESC
        """, (
            text.strip(),
            pattern,
            pattern,
            pattern
        ))

        self.populate_table(
            self.prescription_table,
            records
        )

    def refresh_prescriptions(self):
        self.search_prescriptions(self.prescription_search.text())

    def add_prescription(self):

        patients = self.fetch_data("""
            SELECT
                patient_id,
                patient_number,
                first_name || ' ' || last_name
            FROM patients
            ORDER BY first_name
        """)

        medicines = self.fetch_data("""
            SELECT medicine_id, generic_name
            FROM medicines
            WHERE is_active = TRUE
            ORDER BY generic_name
        """)

        if not patients or not medicines:

            QMessageBox.warning(
                self,
                "Missing Records",
                "Register patients and medicines first."
            )

            return

        dialog = QDialog(self)
        dialog.setWindowTitle("Create Prescription")

        form = QFormLayout(dialog)

        patient = self.create_dropdown()
        self.configure_dropdown(patient, 400, searchable=True)

        patient.lineEdit().setPlaceholderText(
            "Search patient name or number..."
        )

        for p in patients:
            patient.addItem(f"{p[1]} - {p[2]}", p[0])

        medicine = self.create_dropdown()
        self.configure_dropdown(medicine, 400, searchable=True)

        medicine.lineEdit().setPlaceholderText(
            "Search medicine name..."
        )

        for m in medicines:
            medicine.addItem(m[1], m[0])

        prescriber = QLineEdit()

        quantity = QSpinBox()
        quantity.setRange(1, 10000)
        quantity.setValue(1)

        dosage = QLineEdit()
        dosage.setPlaceholderText(
            "Enter authorised prescription directions"
        )

        notes = QLineEdit()

        form.addRow("Patient:", patient)
        form.addRow("Medicine:", medicine)
        form.addRow("Prescribed By:", prescriber)
        form.addRow("Quantity:", quantity)
        form.addRow("Dosage:", dosage)
        form.addRow("Notes:", notes)

        save = QPushButton("Save Prescription")
        form.addRow(save)

        def submit():

            if not prescriber.text().strip() or not dosage.text().strip():

                QMessageBox.warning(
                    dialog,
                    "Validation",
                    "Prescriber and prescription directions are required."
                )

                return

            try:

                with self.connection.cursor() as cursor:

                    cursor.execute("""
                        INSERT INTO prescriptions (
                            patient_id,
                            prescribed_by,
                            prescription_date,
                            notes,
                            status
                        )
                        VALUES (%s, %s, CURRENT_DATE, %s, 'ACTIVE')
                        RETURNING prescription_id
                    """, (
                        patient.currentData(),
                        prescriber.text().strip(),
                        notes.text().strip()
                    ))

                    prescription_id = cursor.fetchone()[0]

                    cursor.execute("""
                        INSERT INTO prescription_items (
                            prescription_id,
                            medicine_id,
                            prescribed_quantity,
                            dosage,
                            instructions
                        )
                        VALUES (%s, %s, %s, %s, %s)
                    """, (
                        prescription_id,
                        medicine.currentData(),
                        quantity.value(),
                        dosage.text().strip(),
                        notes.text().strip()
                    ))

                self.connection.commit()

                QMessageBox.information(
                    dialog,
                    "Saved",
                    f"Prescription #{prescription_id} created."
                )

                dialog.accept()
                self.refresh_all()

            except Exception as error:

                self.connection.rollback()

                QMessageBox.critical(
                    dialog,
                    "Prescription Error",
                    str(error)
                )

        save.clicked.connect(submit)
        dialog.exec()

    def update_prescription_status(self):

        prescription_id = self.selected_id(
            self.prescription_table
        )

        if prescription_id is None:
            return

        current = self.fetch_data("""
            SELECT status
            FROM prescriptions
            WHERE prescription_id = %s
        """, (prescription_id,))

        if not current:
            return

        status, accepted = QInputDialog.getItem(
            self,
            "Prescription Status",
            "Choose status:",
            ["ACTIVE", "DISPENSED", "CANCELLED"],
            0,
            False
        )

        if not accepted:
            return

        if self.save_data("""
            UPDATE prescriptions
            SET status = %s
            WHERE prescription_id = %s
        """, (status, prescription_id)):

            self.refresh_all()

    # ==================================================
    # POINT OF SALE
    # ==================================================

    def sales_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)

        heading = QLabel("Point of Sale and Sales History")

        self.sales_patient_search = QLineEdit()
        self.sales_patient_search.setPlaceholderText(
            "Search customer name or patient number"
        )

        self.sales_date_search = QLineEdit()
        self.sales_date_search.setPlaceholderText(
            "Sales date: YYYY-MM-DD"
        )

        self.sales_medicine_search = QLineEdit()
        self.sales_medicine_search.setPlaceholderText(
            "Search medicine name or brand"
        )

        filters = QGridLayout()

        filters.addWidget(QLabel("Customer:"), 0, 0)
        filters.addWidget(self.sales_patient_search, 0, 1)

        filters.addWidget(QLabel("Date:"), 0, 2)
        filters.addWidget(self.sales_date_search, 0, 3)

        filters.addWidget(QLabel("Medicine:"), 1, 0)
        filters.addWidget(self.sales_medicine_search, 1, 1, 1, 3)

        buttons = QHBoxLayout()

        search = QPushButton("Search Sales")
        clear = QPushButton("Clear Filters")
        process = QPushButton("New Sale")
        receipt = QPushButton("View Receipt")
        refresh = QPushButton("Refresh")

        search.clicked.connect(self.search_sales)
        clear.clicked.connect(self.clear_sales_filters)
        process.clicked.connect(self.process_sale)
        receipt.clicked.connect(self.view_selected_receipt)
        refresh.clicked.connect(self.refresh_sales)

        buttons.addWidget(search)
        buttons.addWidget(clear)
        buttons.addWidget(process)
        buttons.addWidget(receipt)
        buttons.addWidget(refresh)

        self.sales_table = self.create_table([
            "Sale ID",
            "Patient Number",
            "Customer Name",
            "Sales Date",
            "Medicine",
            "Quantity Sold",
            "Quantity Left",
            "Sale Amount",
            "Status"
        ])

        layout.addWidget(heading)
        layout.addLayout(filters)
        layout.addLayout(buttons)
        layout.addWidget(self.sales_table)

        return page

    def search_sales(self):

        patient = self.sales_patient_search.text().strip()
        medicine = self.sales_medicine_search.text().strip()
        date_text = self.sales_date_search.text().strip()

        sale_date = None

        if date_text:

            try:
                sale_date = datetime.strptime(
                    date_text,
                    "%Y-%m-%d"
                ).date()

            except ValueError:

                QMessageBox.warning(
                    self,
                    "Invalid Date",
                    "Enter date as YYYY-MM-DD."
                )

                return

        records = self.fetch_data("""
            SELECT
                s.sale_id,
                COALESCE(p.patient_number, 'WALK-IN'),

                COALESCE(
                    NULLIF(s.customer_name, ''),
                    p.first_name || ' ' || p.last_name,
                    'Walk-in Customer'
                ),

                s.sale_date,
                m.generic_name,
                si.quantity,
                b.quantity_available,
                si.line_total,
                s.status

            FROM sales s

            LEFT JOIN patients p
                ON p.patient_id = s.patient_id

            JOIN sale_items si
                ON si.sale_id = s.sale_id

            JOIN medicines m
                ON m.medicine_id = si.medicine_id

            JOIN medicine_batches b
                ON b.batch_id = si.batch_id

            WHERE
                (
                    %s = ''
                    OR COALESCE(
                        NULLIF(s.customer_name, ''),
                        p.first_name || ' ' || p.last_name,
                        'Walk-in Customer'
                    ) ILIKE %s
                    OR COALESCE(p.patient_number, '') ILIKE %s
                    OR COALESCE(s.customer_phone, '') ILIKE %s
                )

                AND (
                    %s::DATE IS NULL
                    OR s.sale_date::DATE = %s::DATE
                )

                AND (
                    %s = ''
                    OR m.generic_name ILIKE %s
                    OR COALESCE(m.brand_name, '') ILIKE %s
                )

            ORDER BY s.sale_date DESC, s.sale_id DESC
        """, (
            patient,
            f"%{patient}%",
            f"%{patient}%",
            f"%{patient}%",
            sale_date,
            sale_date,
            medicine,
            f"%{medicine}%",
            f"%{medicine}%"
        ))

        self.populate_table(self.sales_table, records)

    def clear_sales_filters(self):

        self.sales_patient_search.clear()
        self.sales_date_search.clear()
        self.sales_medicine_search.clear()

        self.search_sales()

    def refresh_sales(self):
        self.search_sales()

    # ==================================================
    # DROPDOWN CONFIGURATION
    # ==================================================

    def configure_dropdown(
        self,
        combo,
        minimum_width=280,
        searchable=False
    ):

        palette = QPalette()

        palette.setColor(
            QPalette.ColorRole.Base,
            QColor("#FFFFFF")
        )

        palette.setColor(
            QPalette.ColorRole.Text,
            QColor("#142B45")
        )

        palette.setColor(
            QPalette.ColorRole.Window,
            QColor("#FFFFFF")
        )

        palette.setColor(
            QPalette.ColorRole.WindowText,
            QColor("#142B45")
        )

        palette.setColor(
            QPalette.ColorRole.Highlight,
            QColor("#087F8C")
        )

        palette.setColor(
            QPalette.ColorRole.HighlightedText,
            QColor("#FFFFFF")
        )

        combo.setPalette(palette)
        combo.setMinimumWidth(minimum_width)
        combo.setMaxVisibleItems(12)
        combo.setEditable(searchable)

        view = QListView()
        view.setPalette(palette)
        view.setMinimumWidth(minimum_width)
        view.setUniformItemSizes(True)

        view.setStyleSheet("""
            QListView {
                background-color: #FFFFFF;
                color: #142B45;
                border: 1px solid #CCD6E0;
                outline: none;
                padding: 4px;
                font-size: 13px;
            }

            QListView::item {
                background-color: #FFFFFF;
                color: #142B45;
                padding: 9px;
                min-height: 30px;
            }

            QListView::item:hover {
                background-color: #DCEFF0;
                color: #142B45;
            }

            QListView::item:selected {
                background-color: #087F8C;
                color: #FFFFFF;
            }
        """)

        combo.setView(view)

        combo.setStyleSheet("""
            QComboBox {
                color: #142B45;
                background-color: #FFFFFF;
                padding: 9px;
                border: 1px solid #CCD6E0;
                border-radius: 5px;
                min-height: 25px;
            }

            QComboBox::drop-down {
                background-color: #F0F5F8;
                border-left: 1px solid #CCD6E0;
                width: 30px;
            }

            QComboBox QAbstractItemView {
                background-color: #FFFFFF;
                color: #142B45;
                selection-background-color: #087F8C;
                selection-color: #FFFFFF;
            }

            QComboBox QLineEdit {
                color: #142B45;
                background-color: #FFFFFF;
                border: none;
                padding: 4px;
            }
        """)

        if searchable:

            combo.setInsertPolicy(
                QComboBox.InsertPolicy.NoInsert
            )

            line_edit = combo.lineEdit()

            line_edit.setStyleSheet(
                "color: #142B45; background-color: #FFFFFF;"
            )

            line_edit.setPlaceholderText("Type to search...")

            completer = QCompleter(combo.model(), combo)

            completer.setCaseSensitivity(
                Qt.CaseSensitivity.CaseInsensitive
            )

            completer.setFilterMode(
                Qt.MatchFlag.MatchContains
            )

            completer.setCompletionMode(
                QCompleter.CompletionMode.PopupCompletion
            )

            completer.popup().setPalette(palette)

            completer.popup().setStyleSheet("""
                QListView {
                    background-color: #FFFFFF;
                    color: #142B45;
                    border: 1px solid #CCD6E0;
                }

                QListView::item {
                    color: #142B45;
                    background-color: #FFFFFF;
                    padding: 9px;
                }

                QListView::item:selected {
                    background-color: #087F8C;
                    color: #FFFFFF;
                }
            """)

            combo.setCompleter(completer)

    def create_dropdown(self):

        combo = QComboBox()
        self.configure_dropdown(combo)

        return combo

    # ==================================================
    # MULTI-ITEM SALES PROCESSING
    # ==================================================

    def process_sale(self):

        batches = self.fetch_data("""
            SELECT
                b.batch_id,
                m.medicine_id,
                m.generic_name,
                COALESCE(m.brand_name, ''),
                b.batch_number,
                b.quantity_available,
                m.selling_price,
                COALESCE(
                    m.dispensing_category,
                    'UNCLASSIFIED'
                )
            FROM medicine_batches b
            JOIN medicines m
                ON m.medicine_id = b.medicine_id
            WHERE b.quantity_available > 0
              AND b.expiry_date >= CURRENT_DATE
              AND m.is_active = TRUE
            ORDER BY m.generic_name, b.expiry_date
        """)

        if not batches:

            QMessageBox.warning(
                self,
                "No Stock",
                "No usable medicine batches are available."
            )

            return

        patients = self.fetch_data("""
            SELECT
                patient_id,
                patient_number,
                first_name || ' ' || last_name
            FROM patients
            ORDER BY first_name
        """)

        # RESPONSIVE SALE WINDOW

        dialog = QDialog(self)
        dialog.setWindowTitle("New Pharmacy Sale")
        dialog.setSizeGripEnabled(True)

        screen = self.screen() or QApplication.primaryScreen()
        available = screen.availableGeometry()

        max_width = max(600, available.width() - 30)
        max_height = max(500, available.height() - 30)

        dialog.setMaximumSize(max_width, max_height)

        dialog.setMinimumSize(
            min(650, max_width),
            min(500, max_height)
        )

        dialog.resize(
            min(1050, max_width),
            min(750, max_height)
        )

        dialog.setStyleSheet("""
            QDialog {
                background-color: #172B3A;
            }

            QDialog QLabel {
                color: #FFFFFF;
                font-size: 13px;
            }

            QDialog QLineEdit,
            QDialog QComboBox,
            QDialog QSpinBox {
                background-color: #FFFFFF;
                color: #142B45;
                border: 1px solid #CBD5E1;
                border-radius: 6px;
                padding: 8px;
            }

            QDialog QPushButton {
                background-color: #087F8C;
                color: #FFFFFF;
                border: none;
                border-radius: 6px;
                padding: 10px;
                font-weight: bold;
            }

            QDialog QPushButton:hover {
                background-color: #066570;
            }

            QTableWidget {
                background-color: #FFFFFF;
                color: #142B45;
                gridline-color: #E1E8F0;
                alternate-background-color: #F5F8FB;
                selection-background-color: #DCEFF0;
                selection-color: #142B45;
            }

            QHeaderView::section {
                background-color: #142B45;
                color: #FFFFFF;
                padding: 8px;
                font-weight: bold;
            }
        """)

        dialog_layout = QVBoxLayout(dialog)
        dialog_layout.setContentsMargins(12, 12, 12, 12)
        dialog_layout.setSpacing(8)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(9)

        scroll.setWidget(content)
        dialog_layout.addWidget(scroll, 1)

        # CUSTOMER SELECTION

        patient = self.create_dropdown()
        self.configure_dropdown(patient, 450, searchable=True)

        patient.lineEdit().setPlaceholderText(
            "Select a patient or Walk-in Customer..."
        )

        patient.addItem("Walk-in Customer", None)

        for p in patients:
            patient.addItem(
                f"{p[1]} - {p[2]}",
                p[0]
            )

        layout.addWidget(QLabel("Select Customer"))
        layout.addWidget(patient)

        # OPTIONAL CUSTOMER DETAILS

        customer_name = QLineEdit()
        customer_name.setPlaceholderText(
            "Customer name (optional)"
        )

        customer_phone = QLineEdit()
        customer_phone.setPlaceholderText(
            "Customer telephone (optional)"
        )

        layout.addWidget(QLabel("Customer Name (Optional)"))
        layout.addWidget(customer_name)

        layout.addWidget(QLabel("Customer Phone (Optional)"))
        layout.addWidget(customer_phone)

        def update_customer_fields():

            selected_patient_id = patient.currentData()

            if selected_patient_id is None:

                customer_name.clear()
                customer_phone.clear()

                return

            record = self.fetch_data("""
                SELECT
                    first_name || ' ' || last_name,
                    phone
                FROM patients
                WHERE patient_id = %s
            """, (selected_patient_id,))

            if record:

                customer_name.setText(record[0][0] or "")
                customer_phone.setText(record[0][1] or "")

        patient.currentIndexChanged.connect(
            update_customer_fields
        )

        # MEDICINE SEARCH

        selection = QHBoxLayout()

        medicine = self.create_dropdown()
        self.configure_dropdown(medicine, 600, searchable=True)

        medicine.setCurrentIndex(-1)
        medicine.lineEdit().clear()

        medicine.lineEdit().setPlaceholderText(
            "Start typing a medicine name..."
        )

        for b in batches:

            category_text = self.category_label(b[7])

            label = (
                f"{b[2]} {b[3]} | "
                f"Batch {b[4]} | "
                f"Stock {b[5]} | "
                f"NLe {b[6]:,.2f} | "
                f"{category_text}"
            )

            medicine.addItem(label, b)

        completer = medicine.completer()

        completer.setCaseSensitivity(
            Qt.CaseSensitivity.CaseInsensitive
        )

        completer.setFilterMode(
            Qt.MatchFlag.MatchContains
        )

        completer.setCompletionMode(
            QCompleter.CompletionMode.PopupCompletion
        )

        def show_medicine_suggestions(text):

            if text.strip():

                completer.setCompletionPrefix(text.strip())
                completer.complete()

            else:

                completer.popup().hide()

        medicine.lineEdit().textEdited.connect(
            show_medicine_suggestions
        )

        def select_medicine_suggestion(text):

            index = medicine.findText(
                text,
                Qt.MatchFlag.MatchExactly
            )

            if index >= 0:
                medicine.setCurrentIndex(index)

        completer.activated[str].connect(
            select_medicine_suggestion
        )

        quantity = QSpinBox()
        quantity.setRange(1, 100000)
        quantity.setValue(1)
        quantity.setMaximumWidth(110)

        add_item = QPushButton("Add to Cart")

        selection.addWidget(medicine, 5)
        selection.addWidget(quantity, 1)
        selection.addWidget(add_item)

        layout.addLayout(selection)

        # CART

        cart_table = QTableWidget()
        cart_table.setColumnCount(5)

        cart_table.setHorizontalHeaderLabels([
            "Medicine",
            "Batch",
            "Quantity",
            "Unit Price",
            "Subtotal"
        ])

        cart_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        cart_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        cart_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        cart_table.setAlternatingRowColors(True)
        cart_table.setMinimumHeight(140)
        cart_table.setMaximumHeight(210)

        layout.addWidget(cart_table)

        remove_item = QPushButton("Remove Selected Item")
        layout.addWidget(remove_item)

        total_label = QLabel("Total: NLe 0.00")

        total_label.setStyleSheet("""
            color: #FFFFFF;
            font-size: 22px;
            font-weight: bold;
        """)

        layout.addWidget(total_label)

        # PAYMENT METHOD

        payment = self.create_dropdown()
        self.configure_dropdown(payment, 300)

        payment.addItems([
            "CASH",
            "CARD",
            "MOBILE MONEY"
        ])

        layout.addWidget(QLabel("Payment Method"))
        layout.addWidget(payment)

        cart = []

        def calculate_total():

            total = Decimal("0.00")

            for item in cart:
                total += item["price"] * item["quantity"]

            total_label.setText(
                f"Total: NLe {total:,.2f}"
            )

            return total

        def render_cart():

            cart_table.setRowCount(len(cart))

            for row, item in enumerate(cart):

                values = [
                    item["medicine"],
                    item["batch"],
                    item["quantity"],
                    f"NLe {item['price']:,.2f}",
                    f"NLe {item['price'] * item['quantity']:,.2f}"
                ]

                for column, value in enumerate(values):

                    cart_table.setItem(
                        row,
                        column,
                        QTableWidgetItem(str(value))
                    )

            calculate_total()

        # ADD MEDICINE

        def add_to_cart():

            selected = medicine.currentData()

            if selected is None:

                QMessageBox.warning(
                    dialog,
                    "Select Medicine",
                    "Type a medicine name and select one "
                    "of the suggestions."
                )

                return

            category = selected[7]

            if category == "UNCLASSIFIED":

                QMessageBox.warning(
                    dialog,
                    "Classification Required",
                    "This medicine is currently unclassified.\n\n"
                    "Ask an administrator or pharmacist to classify "
                    "it as POM, Pharmacy Medicine or OTC before sale."
                )

                return

            if category == "PHARMACY" and self.role not in (
                "ADMIN", "PHARMACIST"
            ):

                QMessageBox.warning(
                    dialog,
                    "Pharmacist Supervision",
                    "This medicine requires pharmacist supervision. "
                    "Please ask the pharmacist to process the sale."
                )

                return

            qty = quantity.value()

            existing = next(
                (
                    item for item in cart
                    if item["batch_id"] == selected[0]
                ),
                None
            )

            current_cart_quantity = (
                existing["quantity"] if existing else 0
            )

            if current_cart_quantity + qty > selected[5]:

                QMessageBox.warning(
                    dialog,
                    "Insufficient Stock",
                    "The requested quantity exceeds available stock."
                )

                return

            if existing:

                existing["quantity"] += qty

            else:

                cart.append({
                    "batch_id": selected[0],
                    "medicine_id": selected[1],
                    "medicine": selected[2],
                    "batch": selected[4],
                    "quantity": qty,
                    "available": selected[5],
                    "price": Decimal(str(selected[6])),
                    "dispensing_category": category
                })

            render_cart()

            medicine.setCurrentIndex(-1)
            medicine.lineEdit().clear()
            quantity.setValue(1)

        # REMOVE CART ITEM

        def remove_from_cart():

            row = cart_table.currentRow()

            if row < 0:

                QMessageBox.warning(
                    dialog,
                    "Selection Required",
                    "Select an item from the cart first."
                )

                return

            cart.pop(row)
            render_cart()

        add_item.clicked.connect(add_to_cart)
        remove_item.clicked.connect(remove_from_cart)

        # PAPER PRESCRIPTION VERIFICATION

        def collect_paper_prescription(
            missing_medicines,
            registered_patient_id
        ):

            if self.role not in ("ADMIN", "PHARMACIST"):

                QMessageBox.warning(
                    dialog,
                    "Pharmacist Verification Required",
                    "An authorised pharmacist must verify "
                    "the paper prescription."
                )

                return None

            confirmation = QMessageBox.question(
                dialog,
                "Verify Paper Prescription",
                "Has the original paper prescription been "
                "checked and verified?",
                QMessageBox.StandardButton.Yes |
                QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )

            if confirmation != QMessageBox.StandardButton.Yes:
                return None

            prescription_dialog = QDialog(dialog)
            prescription_dialog.setWindowTitle(
                "Record Paper Prescription"
            )

            prescription_dialog.setMinimumWidth(550)

            form = QFormLayout(prescription_dialog)

            first_name = QLineEdit()
            last_name = QLineEdit()
            phone = QLineEdit()

            if registered_patient_id is None:

                form.addRow("Customer First Name:", first_name)
                form.addRow("Customer Last Name:", last_name)
                form.addRow("Customer Phone:", phone)

            prescriber = QLineEdit()
            prescriber.setPlaceholderText(
                "Prescribing doctor or authorised prescriber"
            )

            reference = QLineEdit()
            reference.setPlaceholderText(
                "Prescription reference (optional)"
            )

            form.addRow("Prescribed By:", prescriber)
            form.addRow("Prescription Reference:", reference)

            medicine_fields = {}

            for medicine_id, item in missing_medicines.items():

                form.addRow(
                    QLabel(f"Medicine: {item['medicine']}")
                )

                prescribed_quantity = QSpinBox()
                prescribed_quantity.setRange(
                    item["quantity"],
                    100000
                )
                prescribed_quantity.setValue(item["quantity"])

                dosage = QLineEdit()
                dosage.setPlaceholderText(
                    "Enter directions from the verified prescription"
                )

                instructions = QLineEdit()

                form.addRow(
                    "Authorised Quantity:",
                    prescribed_quantity
                )

                form.addRow("Dosage:", dosage)
                form.addRow("Instructions:", instructions)

                medicine_fields[medicine_id] = {
                    "quantity": prescribed_quantity,
                    "dosage": dosage,
                    "instructions": instructions
                }

            save_prescription = QPushButton(
                "Save Verified Prescription"
            )

            cancel_prescription = QPushButton("Cancel")

            buttons = QHBoxLayout()
            buttons.addWidget(save_prescription)
            buttons.addWidget(cancel_prescription)

            form.addRow(buttons)

            paper_data = {}

            def save_paper_details():

                try:

                    if registered_patient_id is None:

                        if not first_name.text().strip():
                            raise ValueError(
                                "Customer first name is required "
                                "for a prescription record."
                            )

                        if not last_name.text().strip():
                            raise ValueError(
                                "Customer last name is required "
                                "for a prescription record."
                            )

                    if not prescriber.text().strip():
                        raise ValueError(
                            "Prescriber name is required."
                        )

                    medicine_details = {}

                    for medicine_id, fields in medicine_fields.items():

                        dosage_text = fields["dosage"].text().strip()

                        if not dosage_text:
                            raise ValueError(
                                "Dosage directions are required for "
                                + missing_medicines[medicine_id]["medicine"]
                            )

                        medicine_details[medicine_id] = {
                            "quantity": fields["quantity"].value(),
                            "dosage": dosage_text,
                            "instructions": (
                                fields["instructions"].text().strip()
                            )
                        }

                    paper_data.update({
                        "first_name": first_name.text().strip(),
                        "last_name": last_name.text().strip(),
                        "phone": phone.text().strip(),
                        "prescriber": prescriber.text().strip(),
                        "reference": reference.text().strip(),
                        "medicines": medicine_details
                    })

                    prescription_dialog.accept()

                except ValueError as error:

                    QMessageBox.warning(
                        prescription_dialog,
                        "Prescription Information",
                        str(error)
                    )

            save_prescription.clicked.connect(save_paper_details)

            cancel_prescription.clicked.connect(
                prescription_dialog.reject
            )

            if (
                prescription_dialog.exec()
                != QDialog.DialogCode.Accepted
            ):
                return None

            return paper_data

        # COMPLETE SALE

        def complete_sale():

            if not cart:

                QMessageBox.warning(
                    dialog,
                    "Empty Cart",
                    "Add at least one medicine to the cart."
                )

                return

            selected_patient_id = patient.currentData()

            entered_customer_name = customer_name.text().strip()
            entered_customer_phone = customer_phone.text().strip()

            # Collect only POM medicines for prescription checking.

            required_medicines = {}

            for item in cart:

                if item["dispensing_category"] != "POM":
                    continue

                medicine_id = item["medicine_id"]

                if medicine_id not in required_medicines:

                    required_medicines[medicine_id] = {
                        "medicine": item["medicine"],
                        "quantity": 0
                    }

                required_medicines[medicine_id]["quantity"] += (
                    item["quantity"]
                )

            missing_medicines = {}

            if selected_patient_id is not None:

                for medicine_id, item in required_medicines.items():

                    valid = self.fetch_data("""
                        SELECT EXISTS (
                            SELECT 1
                            FROM prescriptions p
                            JOIN prescription_items pi
                                ON pi.prescription_id =
                                   p.prescription_id
                            WHERE p.patient_id = %s
                              AND pi.medicine_id = %s
                              AND pi.prescribed_quantity >= %s
                              AND p.status = 'ACTIVE'
                        )
                    """, (
                        selected_patient_id,
                        medicine_id,
                        item["quantity"]
                    ))[0][0]

                    if not valid:
                        missing_medicines[medicine_id] = item

            else:

                missing_medicines = required_medicines.copy()

            paper_data = None

            if missing_medicines:

                paper_data = collect_paper_prescription(
                    missing_medicines,
                    selected_patient_id
                )

                if paper_data is None:
                    return

            # SAVE TRANSACTION

            try:

                with self.connection.cursor() as cursor:

                    final_patient_id = selected_patient_id
                    new_prescription_id = None

                    # Create patient record only for a walk-in
                    # who requires a verified prescription record.

                    if (
                        final_patient_id is None
                        and paper_data is not None
                    ):

                        patient_number = (
                            "PAT-" + uuid.uuid4().hex[:8].upper()
                        )

                        cursor.execute("""
                            INSERT INTO patients (
                                patient_number,
                                first_name,
                                last_name,
                                phone
                            )
                            VALUES (%s, %s, %s, %s)
                            RETURNING patient_id
                        """, (
                            patient_number,
                            paper_data["first_name"],
                            paper_data["last_name"],
                            paper_data["phone"] or entered_customer_phone or None
                        ))

                        final_patient_id = cursor.fetchone()[0]

                        if not entered_customer_name:
                            entered_customer_name = (
                                paper_data["first_name"] + " " +
                                paper_data["last_name"]
                            )

                    # Record paper prescription.

                    if paper_data is not None:

                        prescription_notes = (
                            "Verified paper prescription. Reference: "
                            + (
                                paper_data["reference"]
                                or "Not provided"
                            )
                            + ". Verified by: "
                            + self.current_user["full_name"]
                        )

                        cursor.execute("""
                            INSERT INTO prescriptions (
                                patient_id,
                                prescribed_by,
                                prescription_date,
                                notes,
                                status
                            )
                            VALUES (%s, %s, CURRENT_DATE, %s, 'ACTIVE')
                            RETURNING prescription_id
                        """, (
                            final_patient_id,
                            paper_data["prescriber"],
                            prescription_notes
                        ))

                        new_prescription_id = cursor.fetchone()[0]

                        for medicine_id, details in (
                            paper_data["medicines"].items()
                        ):

                            cursor.execute("""
                                INSERT INTO prescription_items (
                                    prescription_id,
                                    medicine_id,
                                    prescribed_quantity,
                                    dosage,
                                    instructions
                                )
                                VALUES (%s, %s, %s, %s, %s)
                            """, (
                                new_prescription_id,
                                medicine_id,
                                details["quantity"],
                                details["dosage"],
                                details["instructions"]
                            ))

                    # Create sale with optional customer details.

                    cursor.execute("""
                        INSERT INTO sales (
                            patient_id,
                            user_id,
                            customer_name,
                            customer_phone
                        )
                        VALUES (%s, %s, %s, %s)
                        RETURNING sale_id
                    """, (
                        final_patient_id,
                        self.current_user["user_id"],
                        entered_customer_name or None,
                        entered_customer_phone or None
                    ))

                    sale_id = cursor.fetchone()[0]

                    # Insert sale items.
                    # PostgreSQL triggers deduct inventory.

                    for item in cart:

                        cursor.execute("""
                            INSERT INTO sale_items (
                                sale_id,
                                medicine_id,
                                batch_id,
                                quantity,
                                unit_price
                            )
                            VALUES (%s, %s, %s, %s, %s)
                        """, (
                            sale_id,
                            item["medicine_id"],
                            item["batch_id"],
                            item["quantity"],
                            item["price"]
                        ))

                    cursor.execute("""
                        SELECT total_amount
                        FROM sales
                        WHERE sale_id = %s
                    """, (sale_id,))

                    total = cursor.fetchone()[0]

                    cursor.execute("""
                        INSERT INTO payments (
                            sale_id,
                            amount,
                            payment_method
                        )
                        VALUES (%s, %s, %s)
                    """, (
                        sale_id,
                        total,
                        payment.currentText()
                    ))

                    cursor.execute("""
                        UPDATE sales
                        SET status = 'COMPLETED'
                        WHERE sale_id = %s
                    """, (sale_id,))

                    if new_prescription_id is not None:

                        cursor.execute("""
                            UPDATE prescriptions
                            SET status = 'DISPENSED'
                            WHERE prescription_id = %s
                        """, (new_prescription_id,))

                self.connection.commit()

                dialog.accept()
                self.refresh_all()

                QMessageBox.information(
                    self,
                    "Sale Completed",
                    f"Transaction #{sale_id} saved successfully.\n\n"
                    f"Total: NLe {total:,.2f}"
                )

                self.show_receipt(sale_id)

            except Exception as error:

                self.connection.rollback()

                QMessageBox.critical(
                    dialog,
                    "Sale Failed",
                    str(error)
                )

        # FIXED CHECKOUT BUTTONS

        bottom = QHBoxLayout()

        complete = QPushButton("Complete Sale")
        cancel = QPushButton("Cancel")

        bottom.addWidget(complete)
        bottom.addWidget(cancel)

        dialog_layout.addLayout(bottom)

        complete.clicked.connect(complete_sale)
        cancel.clicked.connect(dialog.reject)

        dialog.exec()

    # ==================================================
    # RECEIPTS AND PRINTING
    # ==================================================

    def get_receipt_html(self, sale_id):

        header = self.fetch_data("""
            SELECT
                s.sale_id,
                s.sale_date,
                s.total_amount,
                s.status,

                COALESCE(
                    NULLIF(s.customer_name, ''),
                    p.first_name || ' ' || p.last_name,
                    'Walk-in Customer'
                ),

                COALESCE(
                    NULLIF(s.customer_phone, ''),
                    p.phone,
                    'Not provided'
                ),

                COALESCE(p.patient_number, 'WALK-IN'),
                COALESCE(u.full_name, 'System User')

            FROM sales s

            LEFT JOIN patients p
                ON p.patient_id = s.patient_id

            LEFT JOIN app_users u
                ON u.user_id = s.user_id

            WHERE s.sale_id = %s
        """, (sale_id,))

        if not header:
            return None

        items = self.fetch_data("""
            SELECT
                m.generic_name,
                si.quantity,
                si.unit_price,
                si.line_total,
                b.batch_number
            FROM sale_items si
            JOIN medicines m
                ON m.medicine_id = si.medicine_id
            JOIN medicine_batches b
                ON b.batch_id = si.batch_id
            WHERE si.sale_id = %s
            ORDER BY si.sale_item_id
        """, (sale_id,))

        payments = self.fetch_data("""
            SELECT
                amount,
                payment_method,
                payment_date
            FROM payments
            WHERE sale_id = %s
        """, (sale_id,))

        h = header[0]

        rows = ""

        for item in items:

            rows += f"""
                <tr>
                    <td>{html.escape(str(item[0]))}</td>
                    <td>{html.escape(str(item[4]))}</td>
                    <td>{item[1]}</td>
                    <td>NLe {item[2]:,.2f}</td>
                    <td>NLe {item[3]:,.2f}</td>
                </tr>
            """

        payment_html = ""

        for payment in payments:

            payment_html += f"""
                <p>
                    <b>Payment Method:</b>
                    {html.escape(str(payment[1]))}
                </p>

                <p>
                    <b>Amount Paid:</b>
                    NLe {payment[0]:,.2f}
                </p>

                <p>
                    <b>Payment Date:</b>
                    {html.escape(str(payment[2]))}
                </p>
            """

        customer_name = html.escape(str(h[4]))
        customer_phone = html.escape(str(h[5]))
        patient_number = html.escape(str(h[6]))
        processed_by = html.escape(str(h[7]))

        return f"""
        <html>

        <head>

            <style>

                html, body {{
                    background-color: #FFFFFF;
                    color: #142B45;
                    font-family: Arial, sans-serif;
                    margin: 22px;
                }}

                h1, h2 {{
                    color: #142B45;
                    text-align: center;
                }}

                h3, p, td, strong, b {{
                    color: #142B45;
                }}

                table {{
                    width: 100%;
                    border-collapse: collapse;
                }}

                th, td {{
                    border-bottom: 1px solid #D8E0E8;
                    padding: 9px;
                    text-align: left;
                }}

                th {{
                    background-color: #142B45;
                    color: #FFFFFF;
                }}

                .customer {{
                    background-color: #F1F5F9;
                    padding: 12px;
                    border-radius: 5px;
                }}

                .total {{
                    font-size: 21px;
                    font-weight: bold;
                    text-align: right;
                    color: #087F8C;
                }}

                .footer {{
                    text-align: center;
                    margin-top: 25px;
                }}

            </style>

        </head>

        <body>

            <h1>PHARMACY POS SYSTEM</h1>
            <h2>SALES RECEIPT</h2>

            <hr>

            <p><b>Receipt Number:</b> {h[0]}</p>
            <p><b>Date:</b> {html.escape(str(h[1]))}</p>
            <p><b>Status:</b> {html.escape(str(h[3]))}</p>

            <div class="customer">

                <h3>Customer Information</h3>

                <p><b>Customer Name:</b> {customer_name}</p>
                <p><b>Telephone:</b> {customer_phone}</p>
                <p><b>Patient Number:</b> {patient_number}</p>

            </div>

            <p><b>Processed By:</b> {processed_by}</p>

            <br>

            <table>

                <tr>
                    <th>Medicine</th>
                    <th>Batch</th>
                    <th>Qty</th>
                    <th>Unit Price</th>
                    <th>Subtotal</th>
                </tr>

                {rows}

            </table>

            <p class="total">
                TOTAL: NLe {h[2]:,.2f}
            </p>

            {payment_html}

            <hr>

            <p class="footer">
                Thank you for your patronage.
            </p>

        </body>

        </html>
        """

    def show_receipt(self, sale_id):

        receipt_html = self.get_receipt_html(sale_id)

        if not receipt_html:

            QMessageBox.warning(
                self,
                "Receipt Not Found",
                "No receipt was found for this sale."
            )

            return

        dialog = QDialog(self)
        dialog.setWindowTitle(f"Sales Receipt #{sale_id}")

        screen = self.screen() or QApplication.primaryScreen()
        available = screen.availableGeometry()

        max_width = max(500, available.width() - 40)
        max_height = max(450, available.height() - 40)

        dialog.setMaximumSize(max_width, max_height)

        dialog.resize(
            min(800, max_width),
            min(750, max_height)
        )

        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(12, 12, 12, 12)

        browser = QTextBrowser()

        browser.setStyleSheet("""
            QTextBrowser {
                background-color: #FFFFFF;
                color: #142B45;
                border: 1px solid #D8E0E8;
                padding: 12px;
            }
        """)

        browser.document().setDefaultStyleSheet("""
            html, body {
                background-color: #FFFFFF;
                color: #142B45;
                font-family: Arial, sans-serif;
            }

            p, td {
                color: #142B45;
            }
        """)

        browser.setHtml(receipt_html)
        layout.addWidget(browser, 1)

        buttons = QHBoxLayout()

        pdf_button = QPushButton("Save as PDF")
        print_button = QPushButton("Print Receipt")
        close_button = QPushButton("Close")

        buttons.addWidget(pdf_button)
        buttons.addWidget(print_button)
        buttons.addWidget(close_button)

        layout.addLayout(buttons)

        def save_pdf():

            default_name = f"pharmacy_receipt_{sale_id}.pdf"

            file_path, _ = QFileDialog.getSaveFileName(
                dialog,
                "Save Pharmacy Receipt",
                default_name,
                "PDF Files (*.pdf)"
            )

            if not file_path:
                return

            if not file_path.lower().endswith(".pdf"):
                file_path += ".pdf"

            try:

                printer = QPrinter(
                    QPrinter.PrinterMode.HighResolution
                )

                printer.setOutputFormat(
                    QPrinter.OutputFormat.PdfFormat
                )

                printer.setOutputFileName(file_path)

                browser.document().print(printer)

                QMessageBox.information(
                    dialog,
                    "Receipt Saved",
                    f"Receipt successfully saved to:\n{file_path}"
                )

            except Exception as error:

                QMessageBox.critical(
                    dialog,
                    "PDF Generation Error",
                    str(error)
                )

        def print_receipt():

            printer = QPrinter(
                QPrinter.PrinterMode.HighResolution
            )

            print_dialog = QPrintDialog(printer, dialog)

            if print_dialog.exec() == QDialog.DialogCode.Accepted:
                browser.document().print(printer)

        pdf_button.clicked.connect(save_pdf)
        print_button.clicked.connect(print_receipt)
        close_button.clicked.connect(dialog.accept)

        dialog.exec()

    def view_selected_receipt(self):

        sale_id = self.selected_id(self.sales_table)

        if sale_id is not None:
            self.show_receipt(sale_id)

    # ==================================================
    # REPORTS
    # ==================================================

    def reports_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)

        heading = QLabel("Pharmacy Reports and Analytics")

        buttons = QHBoxLayout()

        daily = QPushButton("Daily Sales")
        monthly = QPushButton("Monthly Sales")
        low_stock = QPushButton("Low Stock")
        expiry = QPushButton("Expiry Report")

        daily.clicked.connect(self.daily_sales_report)
        monthly.clicked.connect(self.monthly_sales_report)
        low_stock.clicked.connect(self.low_stock_report)
        expiry.clicked.connect(self.expiry_report)

        buttons.addWidget(daily)
        buttons.addWidget(monthly)
        buttons.addWidget(low_stock)
        buttons.addWidget(expiry)

        self.report_table = self.create_table([
            "Report Information"
        ])

        self.report_title = QLabel("Select a report")

        layout.addWidget(heading)
        layout.addWidget(self.report_title)
        layout.addLayout(buttons)
        layout.addWidget(self.report_table)

        return page

    def display_report(self, title, headers, records):

        self.report_title.setText(title)

        self.report_table.setColumnCount(len(headers))
        self.report_table.setHorizontalHeaderLabels(headers)

        self.populate_table(
            self.report_table,
            records
        )

    def daily_sales_report(self):

        records = self.fetch_data("""
            SELECT
                sale_date::DATE,
                COUNT(*),
                COALESCE(SUM(total_amount), 0)
            FROM sales
            WHERE status = 'COMPLETED'
              AND sale_date::DATE = CURRENT_DATE
            GROUP BY sale_date::DATE
        """)

        self.display_report(
            "Today's Sales Report",
            ["Sales Date", "Transactions", "Revenue"],
            records
        )

    def monthly_sales_report(self):

        records = self.fetch_data("""
            SELECT
                DATE_TRUNC('month', sale_date)::DATE,
                COUNT(*),
                COALESCE(SUM(total_amount), 0)
            FROM sales
            WHERE status = 'COMPLETED'
              AND sale_date >= DATE_TRUNC('month', CURRENT_DATE)
            GROUP BY DATE_TRUNC('month', sale_date)
            ORDER BY 1 DESC
        """)

        self.display_report(
            "Monthly Sales Report",
            ["Month", "Transactions", "Revenue"],
            records
        )

    def low_stock_report(self):

        records = self.fetch_data("""
            SELECT
                m.generic_name,
                m.reorder_level,
                COALESCE(SUM(
                    CASE
                        WHEN b.expiry_date >= CURRENT_DATE
                        THEN b.quantity_available
                        ELSE 0
                    END
                ), 0)
            FROM medicines m
            LEFT JOIN medicine_batches b
                ON b.medicine_id = m.medicine_id
            WHERE m.is_active = TRUE
            GROUP BY
                m.medicine_id,
                m.generic_name,
                m.reorder_level
            HAVING COALESCE(SUM(
                CASE
                    WHEN b.expiry_date >= CURRENT_DATE
                    THEN b.quantity_available
                    ELSE 0
                END
            ), 0) <= m.reorder_level
            ORDER BY 3
        """)

        self.display_report(
            "Low Stock Report",
            ["Medicine", "Reorder Level", "Available Quantity"],
            records
        )

    def expiry_report(self):

        records = self.fetch_data("""
            SELECT
                m.generic_name,
                b.batch_number,
                b.expiry_date,
                b.quantity_available,
                CASE
                    WHEN b.expiry_date < CURRENT_DATE
                    THEN 'EXPIRED'
                    ELSE 'EXPIRING SOON'
                END
            FROM medicine_batches b
            JOIN medicines m
                ON m.medicine_id = b.medicine_id
            WHERE b.expiry_date <= CURRENT_DATE + 90
              AND b.quantity_available > 0
            ORDER BY b.expiry_date
        """)

        self.display_report(
            "Medicine Expiry Report",
            ["Medicine", "Batch", "Expiry Date", "Quantity", "Status"],
            records
        )

    # ==================================================
    # STAFF ACCOUNTS
    # ==================================================

    def staff_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)

        heading = QLabel("Staff Account Management")

        self.staff_table = self.create_table([
            "User ID",
            "Full Name",
            "Username",
            "Role",
            "Active",
            "Last Login"
        ])

        buttons = QHBoxLayout()

        add = QPushButton("Create Staff Account")
        deactivate = QPushButton("Deactivate Account")
        refresh = QPushButton("Refresh")

        add.clicked.connect(self.add_staff)
        deactivate.clicked.connect(self.deactivate_staff)
        refresh.clicked.connect(self.refresh_staff)

        buttons.addWidget(add)
        buttons.addWidget(deactivate)
        buttons.addWidget(refresh)

        layout.addWidget(heading)
        layout.addLayout(buttons)
        layout.addWidget(self.staff_table)

        return page

    def refresh_staff(self):

        records = self.fetch_data("""
            SELECT
                user_id,
                full_name,
                username,
                role,
                is_active,
                last_login
            FROM app_users
            WHERE password_hash LIKE 'pbkdf2_sha256$%'
            ORDER BY full_name
        """)

        self.populate_table(self.staff_table, records)

    def add_staff(self):

        dialog = QDialog(self)
        dialog.setWindowTitle("Create Staff Account")

        form = QFormLayout(dialog)

        name = QLineEdit()
        username = QLineEdit()

        password = QLineEdit()
        password.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        role = self.create_dropdown()
        role.addItems([
            "ADMIN",
            "PHARMACIST",
            "CASHIER"
        ])

        form.addRow("Full Name:", name)
        form.addRow("Username:", username)
        form.addRow("Password:", password)
        form.addRow("Role:", role)

        save = QPushButton("Create Account")
        form.addRow(save)

        def submit():

            try:

                if len(password.text()) < 10:
                    raise ValueError(
                        "Password must contain at least 10 characters."
                    )

                if not name.text().strip():
                    raise ValueError("Full name is required.")

                if not username.text().strip():
                    raise ValueError("Username is required.")

                password_hash = self.auth.hash_password(
                    password.text()
                )

                success = self.save_data("""
                    INSERT INTO app_users (
                        full_name,
                        username,
                        password_hash,
                        role,
                        is_active
                    )
                    VALUES (%s, %s, %s, %s, TRUE)
                """, (
                    name.text().strip(),
                    username.text().strip().lower(),
                    password_hash,
                    role.currentText()
                ))

                if success:

                    QMessageBox.information(
                        dialog,
                        "Success",
                        "Staff account created."
                    )

                    dialog.accept()
                    self.refresh_staff()

            except ValueError as error:

                QMessageBox.warning(
                    dialog,
                    "Validation",
                    str(error)
                )

        save.clicked.connect(submit)
        dialog.exec()

    def deactivate_staff(self):

        user_id = self.selected_id(self.staff_table)

        if user_id is None:
            return

        if user_id == self.current_user["user_id"]:

            QMessageBox.warning(
                self,
                "Not Allowed",
                "You cannot deactivate your own account."
            )

            return

        answer = QMessageBox.question(
            self,
            "Deactivate Account",
            "Deactivate selected staff account?"
        )

        if answer == QMessageBox.StandardButton.Yes:

            self.save_data("""
                UPDATE app_users
                SET is_active = FALSE
                WHERE user_id = %s
            """, (user_id,))

            self.refresh_staff()

    # ==================================================
    # REFRESH ALL MODULES
    # ==================================================

    def refresh_all(self):

        try:

            self.refresh_dashboard()

            if hasattr(self, "patient_table"):
                self.refresh_patients()

            if hasattr(self, "medicine_table"):
                self.refresh_medicines()

            if hasattr(self, "supplier_table"):
                self.refresh_suppliers()

            if hasattr(self, "inventory_table"):
                self.refresh_inventory()

            if hasattr(self, "prescription_table"):
                self.refresh_prescriptions()

            if hasattr(self, "sales_table"):
                self.refresh_sales()

            if hasattr(self, "staff_table"):
                self.refresh_staff()

        except Exception as error:

            QMessageBox.critical(
                self,
                "Refresh Error",
                str(error)
            )

    # ==================================================
    # CLOSE DATABASE CONNECTION
    # ==================================================

    def closeEvent(self, event):

        if self.database:
            self.database.disconnect()

        event.accept()