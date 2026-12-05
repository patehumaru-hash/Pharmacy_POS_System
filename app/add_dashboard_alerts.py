import ast
import shutil
from pathlib import Path


PROJECT_FILE = Path("app/ui/main_window.py")
BACKUP_FILE = Path("app/ui/main_window.py.before_dashboard_alerts.bak")


if not PROJECT_FILE.exists():
    raise SystemExit(
        "ERROR: app/ui/main_window.py was not found. "
        "Run this script from your Pharmacy_POS_System project folder."
    )

source = PROJECT_FILE.read_text(encoding="utf-8-sig")

if "def install_dashboard_alerts(self):" in source:
    raise SystemExit(
        "Dashboard alert tables have already been added. "
        "No changes were made."
    )

# Locate the PharmacyWindow class.
tree = ast.parse(source)

pharmacy_class = next(
    (
        node for node in tree.body
        if isinstance(node, ast.ClassDef)
        and node.name == "PharmacyWindow"
    ),
    None
)

if pharmacy_class is None:
    raise SystemExit("ERROR: PharmacyWindow class was not found.")

# Locate the constructor.
constructor = next(
    (
        node for node in pharmacy_class.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and node.name == "__init__"
    ),
    None
)

if constructor is None:
    raise SystemExit("ERROR: PharmacyWindow constructor was not found.")

# Find the interface-building call inside the constructor.
build_call = next(
    (
        node for node in ast.walk(constructor)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "self"
        and node.func.attr == "build_interface"
    ),
    None
)

if build_call is None:
    raise SystemExit(
        "ERROR: self.build_interface() was not found inside __init__. "
        "No changes were made."
    )

lines = source.splitlines(keepends=True)

# Call the new dashboard setup immediately after the interface is built.
lines.insert(
    build_call.end_lineno,
    "        self.install_dashboard_alerts()\n"
)

source = "".join(lines)

# Re-parse after inserting the constructor call.
tree = ast.parse(source)

pharmacy_class = next(
    node for node in tree.body
    if isinstance(node, ast.ClassDef)
    and node.name == "PharmacyWindow"
)

method_code = r'''
    def install_dashboard_alerts(self):
        from PyQt6.QtCore import QTimer
        from PyQt6.QtWidgets import (
            QStackedWidget,
            QWidget,
            QVBoxLayout,
            QHBoxLayout,
            QBoxLayout,
            QGridLayout,
            QLabel,
            QGroupBox,
            QTableWidget,
            QTableWidgetItem,
            QHeaderView,
            QAbstractItemView,
        )

        # The Dashboard is the first page in the main stacked widget.
        dashboard_widget = None

        for stack in self.findChildren(QStackedWidget):
            if stack.count() > 0:
                candidate = stack.widget(0)

                if candidate is not None and candidate.layout() is not None:
                    dashboard_widget = candidate
                    break

        if dashboard_widget is None:
            print(
                "[Dashboard alerts] Could not locate the Dashboard page."
            )
            return

        dashboard_layout = dashboard_widget.layout()

        # Create the main alerts panel.
        alerts_panel = QWidget(dashboard_widget)
        alerts_panel.setObjectName("dashboardAlertsPanel")
        alerts_panel.setMinimumHeight(250)

        panel_layout = QVBoxLayout(alerts_panel)
        panel_layout.setContentsMargins(5, 10, 5, 5)
        panel_layout.setSpacing(10)

        heading = QLabel("Inventory Alerts")
        heading.setObjectName("sectionTitle")
        panel_layout.addWidget(heading)

        tables_layout = QHBoxLayout()
        tables_layout.setSpacing(15)

        # --------------------------------------------------
        # LOW STOCK TABLE
        # --------------------------------------------------
        low_stock_group = QGroupBox("Low Stock Medicines")
        low_stock_layout = QVBoxLayout(low_stock_group)

        self.dashboard_low_stock_table = QTableWidget(
            0, 4, low_stock_group
        )

        self.dashboard_low_stock_table.setHorizontalHeaderLabels([
            "Medicine",
            "Brand",
            "Available Stock",
            "Reorder Level",
        ])

        # --------------------------------------------------
        # EXPIRY TABLE
        # --------------------------------------------------
        expiry_group = QGroupBox("Expired / Expiring Medicines")
        expiry_layout = QVBoxLayout(expiry_group)

        self.dashboard_expiry_table = QTableWidget(
            0, 5, expiry_group
        )

        self.dashboard_expiry_table.setHorizontalHeaderLabels([
            "Medicine",
            "Batch Number",
            "Expiry Date",
            "Quantity",
            "Status",
        ])

        # Apply consistent table settings.
        for table in (
            self.dashboard_low_stock_table,
            self.dashboard_expiry_table,
        ):
            table.horizontalHeader().setSectionResizeMode(
                QHeaderView.ResizeMode.Stretch
            )

            table.setEditTriggers(
                QAbstractItemView.EditTrigger.NoEditTriggers
            )

            table.setSelectionBehavior(
                QAbstractItemView.SelectionBehavior.SelectRows
            )

            table.setAlternatingRowColors(True)
            table.verticalHeader().setVisible(False)
            table.setMinimumHeight(175)
            table.setMaximumHeight(220)

            table.setStyleSheet("""
                QTableWidget {
                    background-color: #FFFFFF;
                    color: #1F2937;
                    gridline-color: #E5E7EB;
                    selection-background-color: #DCEFEA;
                    selection-color: #172B3A;
                }

                QHeaderView::section {
                    background-color: #EAF1F5;
                    color: #172B3A;
                    font-weight: 600;
                    padding: 7px;
                    border: none;
                }
            """)

        low_stock_layout.addWidget(self.dashboard_low_stock_table)
        expiry_layout.addWidget(self.dashboard_expiry_table)

        # Status messages below each table.
        self.dashboard_low_stock_note = QLabel(
            "Loading low-stock information..."
        )
        self.dashboard_expiry_note = QLabel(
            "Loading expiry information..."
        )

        for note in (
            self.dashboard_low_stock_note,
            self.dashboard_expiry_note,
        ):
            note.setWordWrap(True)
            note.setStyleSheet(
                "color: #52606D; font-size: 11px; padding: 4px;"
            )

        low_stock_layout.addWidget(self.dashboard_low_stock_note)
        expiry_layout.addWidget(self.dashboard_expiry_note)

        tables_layout.addWidget(low_stock_group, 1)
        tables_layout.addWidget(expiry_group, 1)

        panel_layout.addLayout(tables_layout)

        # Insert the panel before a trailing stretch, where possible.
        if isinstance(dashboard_layout, QBoxLayout):
            position = dashboard_layout.count()

            if position > 0:
                last_item = dashboard_layout.itemAt(position - 1)

                if last_item is not None and last_item.spacerItem() is not None:
                    position -= 1

            dashboard_layout.insertWidget(position, alerts_panel)

        elif isinstance(dashboard_layout, QGridLayout):
            dashboard_layout.addWidget(
                alerts_panel,
                dashboard_layout.rowCount(),
                0,
                1,
                max(dashboard_layout.columnCount(), 1),
            )

        else:
            dashboard_layout.addWidget(alerts_panel)

        # Load the data immediately.
        self.refresh_dashboard_alerts()

        # Refresh the two tables every 30 seconds.
        self._dashboard_alert_timer = QTimer(self)
        self._dashboard_alert_timer.timeout.connect(
            self.refresh_dashboard_alerts
        )
        self._dashboard_alert_timer.start(30000)


    def refresh_dashboard_alerts(self):
        if not hasattr(self, "dashboard_low_stock_table"):
            return

        low_stock_query = """
            SELECT
                m.generic_name,
                COALESCE(m.brand_name, '—') AS brand_name,
                COALESCE(
                    SUM(b.quantity_available) FILTER (
                        WHERE b.expiry_date >= CURRENT_DATE
                    ),
                    0
                )::INTEGER AS available_stock,
                m.reorder_level
            FROM medicines AS m
            LEFT JOIN medicine_batches AS b
                ON b.medicine_id = m.medicine_id
            WHERE m.is_active = TRUE
            GROUP BY
                m.medicine_id,
                m.generic_name,
                m.brand_name,
                m.reorder_level
            HAVING COALESCE(
                SUM(b.quantity_available) FILTER (
                    WHERE b.expiry_date >= CURRENT_DATE
                ),
                0
            ) <= m.reorder_level
            ORDER BY available_stock ASC, m.generic_name
            LIMIT 8;
        """

        expiry_query = """
            SELECT
                m.generic_name,
                b.batch_number,
                b.expiry_date,
                b.quantity_available,
                CASE
                    WHEN b.expiry_date < CURRENT_DATE
                        THEN 'EXPIRED'
                    ELSE 'EXPIRING SOON'
                END AS expiry_status
            FROM medicine_batches AS b
            INNER JOIN medicines AS m
                ON m.medicine_id = b.medicine_id
            WHERE b.expiry_date <= CURRENT_DATE + 90
              AND b.quantity_available > 0
            ORDER BY b.expiry_date ASC
            LIMIT 8;
        """

        try:
            low_stock_rows = self.fetch_data(low_stock_query)
            expiry_rows = self.fetch_data(expiry_query)

            # Populate low-stock table.
            low_table = self.dashboard_low_stock_table
            low_table.setRowCount(len(low_stock_rows))

            for row_index, record in enumerate(low_stock_rows):
                for column_index, value in enumerate(record):
                    display_value = (
                        "—" if value is None else str(value)
                    )

                    low_table.setItem(
                        row_index,
                        column_index,
                        QTableWidgetItem(display_value),
                    )

            # Populate expired/expiring table.
            expiry_table = self.dashboard_expiry_table
            expiry_table.setRowCount(len(expiry_rows))

            for row_index, record in enumerate(expiry_rows):
                for column_index, value in enumerate(record):
                    if value is None:
                        display_value = "—"
                    elif hasattr(value, "strftime"):
                        display_value = value.strftime("%d %b %Y")
                    else:
                        display_value = str(value)

                    expiry_table.setItem(
                        row_index,
                        column_index,
                        QTableWidgetItem(display_value),
                    )

            # Display helpful empty-state messages.
            if low_stock_rows:
                self.dashboard_low_stock_note.setText(
                    f"{len(low_stock_rows)} low-stock medicine(s) found. "
                    "Showing up to 8 records."
                )
            else:
                self.dashboard_low_stock_note.setText(
                    "No medicines are currently at or below their "
                    "reorder levels."
                )

            if expiry_rows:
                self.dashboard_expiry_note.setText(
                    f"{len(expiry_rows)} expired or expiring batch(es) found. "
                    "Showing up to 8 records."
                )
            else:
                self.dashboard_expiry_note.setText(
                    "No expired or expiring batches with available stock "
                    "were found within the next 90 days."
                )

        except Exception as error:
            try:
                self.connection.rollback()
            except Exception:
                pass

            self.dashboard_low_stock_note.setText(
                "Unable to refresh low-stock information. "
                "Check the database connection."
            )

            self.dashboard_expiry_note.setText(
                "Unable to refresh expiry information. "
                "Check the database connection."
            )

            print(f"[Dashboard alerts] {error}")
'''

# Add the new methods at the end of PharmacyWindow.
lines = source.splitlines(keepends=True)
lines.insert(
    pharmacy_class.end_lineno,
    "\n\n" + method_code.strip("\n") + "\n"
)

updated_source = "".join(lines)

# Validate syntax before changing the original file.
try:
    compile(updated_source, str(PROJECT_FILE), "exec")
except SyntaxError as error:
    raise SystemExit(
        f"ERROR: The updated Python code did not pass syntax validation: {error}"
    )

# Keep a backup of the current file.
shutil.copy2(PROJECT_FILE, BACKUP_FILE)

# Save the updated application code.
PROJECT_FILE.write_text(updated_source, encoding="utf-8")

print("SUCCESS: Dashboard alert tables have been installed.")
print(f"Updated file: {PROJECT_FILE}")
print(f"Backup file:  {BACKUP_FILE}")
print("Python syntax validation: PASSED")