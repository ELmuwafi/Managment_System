import sys
import os
import sqlite3
import csv
import webbrowser
from PyQt5 import QtWidgets, QtCore, QtGui
from PyQt5.QtCore import Qt
import matplotlib
matplotlib.use('Qt5Agg')
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "company_data.db")
ICONS_DIR = os.path.join(BASE_DIR, "icons")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    # جدول العقارات
    cursor.execute('''CREATE TABLE IF NOT EXISTS shops (
                        id INTEGER PRIMARY KEY, shop_name TEXT, tenant_name TEXT, rent_amount TEXT, 
                        contract_start TEXT, contract_end TEXT, electricity_account TEXT, status TEXT)''')
    # جدول الموارد البشرية
    cursor.execute('''CREATE TABLE IF NOT EXISTS employees (
                        id INTEGER PRIMARY KEY, name TEXT, job_title TEXT, salary TEXT, hire_date TEXT, status TEXT)''')
    # جدول الإدارة المالية
    cursor.execute('''CREATE TABLE IF NOT EXISTS finance (
                        id INTEGER PRIMARY KEY, type TEXT, amount REAL, category TEXT, date TEXT, description TEXT)''')
    # جدول الموردين
    cursor.execute('''CREATE TABLE IF NOT EXISTS suppliers (
                        id INTEGER PRIMARY KEY, name TEXT, company TEXT, phone TEXT, notes TEXT)''')
    # جدول المشتريات
    cursor.execute('''CREATE TABLE IF NOT EXISTS purchases (
                        id INTEGER PRIMARY KEY, invoice_no TEXT, supplier_name TEXT, amount REAL, date TEXT, status TEXT)''')
    # جدول الأصول والمركبات
    cursor.execute('''CREATE TABLE IF NOT EXISTS vehicles (
                        id INTEGER PRIMARY KEY, plate_number TEXT, brand_model TEXT, insurance_expiry TEXT, 
                        installment_amount TEXT, status TEXT, notes TEXT)''')
    conn.commit()
    conn.close()

init_db()

class ModernERP(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle("نظام إدارة الشركة (نسخة تجربية) - ERP")
        self.setLayoutDirection(Qt.RightToLeft) 

        main_logo_path = os.path.join(ICONS_DIR, "logo.png")
        if os.path.exists(main_logo_path):
            self.setWindowIcon(QtGui.QIcon(main_logo_path))
        # --------------------------------------------------------

        self.setStyleSheet("""
            QMainWindow { background-color: #f8fafc; }
            QWidget { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; font-size: 15px; }
            QGroupBox { font-size: 16px; font-weight: bold; border: 2px solid #cbd5e1; border-radius: 8px; margin-top: 15px; padding: 15px; background-color: #ffffff; }
            QGroupBox::title { subcontrol-origin: margin; subcontrol-position: top right; padding: 0 10px; color: #1e293b; }
            QLineEdit, QComboBox, QDateEdit { border: 1px solid #cbd5e1; border-radius: 6px; padding: 10px; background-color: #ffffff; color: #334155; font-size: 15px; min-height: 25px; }
            QLineEdit:focus, QComboBox:focus, QDateEdit:focus { border: 2px solid #3498db; background-color: #f8fafc; }
            QTableWidget { background-color: #ffffff; border: 1px solid #e2e8f0; border-radius: 8px; gridline-color: #cbd5e1; font-size: 15px; }
            QHeaderView::section { background-color: #f1f5f9; padding: 10px; font-weight: bold; font-size: 15px; border: 1px solid #cbd5e1; color: #475569; }
            QTabBar::tab { background: #e2e8f0; padding: 12px 25px; font-size: 15px; font-weight: bold; border-top-left-radius: 6px; border-top-right-radius: 6px; margin-right: 2px; }
            QTabBar::tab:selected { background: #ffffff; border-bottom: 3px solid #3498db; color: #3498db; }
        """)

        central_widget = QtWidgets.QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QtWidgets.QVBoxLayout(central_widget)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(15)

        # ------------------ الشريط العلوي ------------------
        top_bar = QtWidgets.QFrame()
        top_bar.setStyleSheet("background-color: #ffffff; border-radius: 12px; border: 2px solid #e2e8f0;")
        top_bar_layout = QtWidgets.QHBoxLayout(top_bar)
        top_bar_layout.setContentsMargins(15, 15, 15, 15)

        if os.path.exists(main_logo_path):
            logo_label = QtWidgets.QLabel()
            pixmap = QtGui.QPixmap(main_logo_path).scaled(50, 50, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            logo_label.setPixmap(pixmap)
            top_bar_layout.addWidget(logo_label)

        title_label = QtWidgets.QLabel("بوابة الإدارة الإلكترونية")
        title_label.setStyleSheet("font-size: 22px; font-weight: bold; color: #1e293b;")
        top_bar_layout.addWidget(title_label)
        top_bar_layout.addStretch()

        # أزرار  العلوية
        home_btn = QtWidgets.QPushButton("الرئيسية")
        home_btn.setProperty("class", "nav-btn")
        home_btn.setCursor(QtGui.QCursor(Qt.PointingHandCursor))
        self.set_btn_icon(home_btn, "home.png")
        home_btn.clicked.connect(lambda checked=False, i=0, b=home_btn: self.switch_page(i, b))
        top_bar_layout.addWidget(home_btn)

        modules = ["العقارات", "الموارد البشرية", "الإدارة المالية", "الموردين والمشتريات", "الأصول والمركبات", "التقارير والإحصائيات"]
        module_icons = ["real_estate.png", "hr.png", "finance.png", "suppliers.png", "assets.png", "reports.png"]

        for index, module_name in enumerate(modules):
            btn = QtWidgets.QPushButton(module_name)
            btn.setProperty("class", "nav-btn")
            btn.setCursor(QtGui.QCursor(Qt.PointingHandCursor))
            self.set_btn_icon(btn, module_icons[index])
            btn.clicked.connect(lambda checked=False, i=index+1, b=btn: self.switch_page(i, b))
            top_bar_layout.addWidget(btn)

        main_layout.addWidget(top_bar)


        self.stacked_widget = QtWidgets.QStackedWidget()
        main_layout.addWidget(self.stacked_widget)

        footer_layout = QtWidgets.QHBoxLayout()
        footer_layout.setContentsMargins(0, 5, 0, 0)
        footer_layout.addStretch() 

        signature_label = QtWidgets.QLabel("Developer Signature:")
        signature_label.setStyleSheet("color: #94a3b8; font-size: 13px; font-weight: bold;")
        footer_layout.addWidget(signature_label)

        my_logo_path = ""
        for ext in [".png", ".jpg", ".jpeg", ".PNG", ".JPG"]:
            path_main = os.path.join(BASE_DIR, f"My logo{ext}")
            path_icons = os.path.join(ICONS_DIR, f"My logo{ext}")
            if os.path.exists(path_main):
                my_logo_path = path_main
                break
            elif os.path.exists(path_icons):
                my_logo_path = path_icons
                break

        if my_logo_path:
            my_logo_label = QtWidgets.QLabel()
            my_pixmap = QtGui.QPixmap(my_logo_path).scaled(45, 45, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            my_logo_label.setPixmap(my_pixmap)
            footer_layout.addWidget(my_logo_label)

        main_layout.addLayout(footer_layout)
        # -------------------------------------------------------------------

        self.create_home_page()
        self.create_shops_page()
        self.create_hr_page()
        self.create_finance_page()
        self.create_suppliers_purchases_page()
        self.create_assets_page()
        self.create_reports_page()

        self.switch_page(0, home_btn)
        self.showMaximized()

    def set_btn_icon(self, button, icon_name):
        icon_path = os.path.join(ICONS_DIR, icon_name)
        if os.path.exists(icon_path):
            button.setIcon(QtGui.QIcon(icon_path))
            button.setIconSize(QtCore.QSize(30, 30)) # تكبير حجم الأيقونات قليلاً

    def switch_page(self, index, clicked_button):
        self.stacked_widget.setCurrentIndex(index)

        if index == 0:
            self.load_alerts()
        for btn in self.findChildren(QtWidgets.QPushButton):
            if btn.property("class") == "nav-btn":
                btn.setStyleSheet("""
                    QPushButton {
                        background-color: #ffffff; color: #2c3e50;
                        border: 2px solid #e2e8f0; border-radius: 12px;
                        /* تم تكبير الخط والارتفاع والهوامش هنا */
                        padding: 15px 25px; font-size: 20px; font-weight: bold; min-height: 60px;
                    }
                    QPushButton:hover { background-color: #3498db; color: white; border-color: #3498db; }
                """)
        
        clicked_button.setStyleSheet("""
            QPushButton {
                background-color: #2c3e50; color: white;
                border: 2px solid #2c3e50; border-radius: 12px;
                /* تم تكبير الخط والارتفاع والهوامش هنا للزر النشط */
                padding: 15px 25px; font-size: 20px; font-weight: bold; min-height: 60px;
            }
        """)
        
        clicked_button.setStyleSheet("""
            QPushButton {
                background-color: #2c3e50; color: white;
                border: 2px solid #2c3e50; border-radius: 12px;
                padding: 12px 20px; font-size: 16px; font-weight: bold; min-height: 45px;
            }
        """)

    def import_excel_to_table(self, table_name, columns, unique_cols_indices, refresh_callback):
        path, _ = QtWidgets.QFileDialog.getOpenFileName(self, "اختر ملف الإكسل", "", "Excel & CSV Files (*.xlsx *.xls *.csv)")
        if not path: return
        try:
            import pandas as pd
            df = pd.read_csv(path) if path.endswith('.csv') else pd.read_excel(path)
            df = df.fillna("")
            if len(df.columns) < len(columns):
                QtWidgets.QMessageBox.warning(self, "خطأ في الملف", f"يجب أن يحتوي الملف على الأقل {len(columns)} أعمدة مرتبة.")
                return
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            added, skipped = 0, 0
            for _, row in df.iterrows():
                row_data = [str(row.iloc[i]).strip() for i in range(len(columns))]
                if unique_cols_indices:
                    check_conditions = " AND ".join([f"{columns[i]} = ?" for i in unique_cols_indices])
                    check_values = [row_data[i] for i in unique_cols_indices]
                    cursor.execute(f"SELECT id FROM {table_name} WHERE {check_conditions}", check_values)
                    if cursor.fetchone():
                        skipped += 1
                        continue
                placeholders = ",".join(["?"] * len(columns))
                cursor.execute(f"INSERT INTO {table_name} ({','.join(columns)}) VALUES ({placeholders})", row_data)
                added += 1
            conn.commit(); conn.close()
            refresh_callback()
            QtWidgets.QMessageBox.information(self, "نجاح الاستيراد", f"تمت العملية!\n\n✅ سجلات جديدة: {added}\n⚠️ سجلات متخطاة: {skipped}")
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "خطأ", f"حدث خطأ أثناء الاستيراد:\n{e}")

    # ==================== 1. الشاشة الرئيسية ====================
    def create_home_page(self):
        page = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(page)
        
        welcome_lbl = QtWidgets.QLabel("مرحباً بك في لوحة تحكم النظام الإداري")
        welcome_lbl.setStyleSheet("font-size: 26px; font-weight: bold; color: #2c3e50; margin-bottom: 10px;")
        layout.addWidget(welcome_lbl)

        grid = QtWidgets.QGridLayout()
        cards = [
            ("إضافة عقار جديد سريع", lambda: self.stacked_widget.setCurrentIndex(1)),
            ("إضافة موظف جديد سريع", lambda: self.stacked_widget.setCurrentIndex(2)),
            ("تسجيل مصاريف مالية", lambda: self.stacked_widget.setCurrentIndex(3))
        ]
        for idx, (text, action) in enumerate(cards):
            btn = QtWidgets.QPushButton(text)
            btn.setStyleSheet("padding: 20px; font-size: 18px; font-weight: bold; background-color: #34495e; color: white; border-radius: 12px;")
            btn.setCursor(QtGui.QCursor(Qt.PointingHandCursor))
            btn.clicked.connect(action)
            grid.addWidget(btn, 0, idx)
        layout.addLayout(grid)

        # ------------------ لوحة التنبيهات  ------------------
        alerts_group = QtWidgets.QGroupBox("🔔 تنبيهات هامة (عقود وتأمينات تنتهي خلال 30 يوماً)")
        alerts_group.setStyleSheet("QGroupBox { font-size: 18px; color: #c0392b; border: 2px solid #e74c3c; background-color: #fff5f5; }")
        alerts_layout = QtWidgets.QVBoxLayout(alerts_group)
        
        self.alerts_list = QtWidgets.QListWidget()
        self.alerts_list.setStyleSheet("QListWidget { background-color: transparent; border: none; font-size: 16px; font-weight: bold; color: #c0392b; }")
        alerts_layout.addWidget(self.alerts_list)
        
        layout.addWidget(alerts_group)
        # ------------------------------------------------------------

        self.canvas = FigureCanvas(Figure(figsize=(5, 3)))
        layout.addWidget(self.canvas)
        self.plot_home_chart()
        self.stacked_widget.addWidget(page)

    def plot_home_chart(self):
        """دالة مسؤولة عن رسم المخطط البياني في الشاشة الرئيسية"""
        self.canvas.figure.clear()
        ax = self.canvas.figure.add_subplot(111)
        
        try:
            conn = sqlite3.connect(DB_PATH)
            data = conn.execute("SELECT type, amount FROM finance").fetchall()
            conn.close()

            income = sum([float(row[1]) for row in data if row[0] == "إيرادات"])
            expense = sum([float(row[1]) for row in data if row[0] == "مصاريف"])

            if income == 0 and expense == 0:
                ax.text(0.5, 0.5, 'لا توجد بيانات مالية حتى الآن', 
                        horizontalalignment='center', verticalalignment='center', 
                        fontsize=14, color='#7f8c8d')
                ax.set_xticks([])
                ax.set_yticks([])
                ax.set_title("الملخص المالي")
            else:
                categories = ['الإيرادات', 'المصروفات']
                amounts = [income, expense]
                colors = ['#27ae60', '#c0392b'] 
                
                ax.bar(categories, amounts, color=colors, width=0.5)
                ax.set_title("ملخص الإيرادات والمصروفات العام")
                ax.set_ylabel("المبلغ")
                
        except Exception as e:
            print(f"Error plotting home chart: {e}")

        self.canvas.draw()

    def load_alerts(self):
        """دالة للبحث عن التواريخ المنتهية أو التي ستنتهي قريباً وتنبيه المستخدم"""
        self.alerts_list.clear()
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        alerts_found = False

        try:
            cursor.execute("SELECT shop_name, contract_end FROM shops WHERE contract_end <= date('now', '+30 days')")
            shops_expiring = cursor.fetchall()
            for shop in shops_expiring:
                item = QtWidgets.QListWidgetItem(f" تنبيه إيجار: العقار ({shop[0]}) ينتهي عقده في تاريخ {shop[1]}")
                self.alerts_list.addItem(item)
                alerts_found = True

            cursor.execute("SELECT plate_number, insurance_expiry FROM vehicles WHERE insurance_expiry <= date('now', '+30 days')")
            vehicles_expiring = cursor.fetchall()
            for v in vehicles_expiring:
                item = QtWidgets.QListWidgetItem(f" تنبيه مركبة: السيارة ({v[0]}) ينتهي تأمينها/رخصتها في {v[1]}")
                self.alerts_list.addItem(item)
                alerts_found = True
                
        except Exception as e:
            print("Error loading alerts:", e)

        if not alerts_found:
            success_item = QtWidgets.QListWidgetItem("✅ لا توجد تنبيهات عاجلة. جميع العقود والتراخيص سارية.")
            success_item.setForeground(QtGui.QColor("#27ae60")) 
            self.alerts_list.addItem(success_item)

        conn.close()

    # ==================== 2. شاشة العقارات ====================
    def create_shops_page(self):
        page = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(page)

        form_group = QtWidgets.QGroupBox("بيانات العقار والمحل")
        form_layout = QtWidgets.QGridLayout(form_group)

        self.shop_name_input = QtWidgets.QLineEdit()
        self.tenant_name_input = QtWidgets.QLineEdit()
        self.rent_amount_input = QtWidgets.QLineEdit()
        self.elec_account_input = QtWidgets.QLineEdit()
        self.contract_start_input = QtWidgets.QDateEdit(QtCore.QDate.currentDate())
        self.contract_end_input = QtWidgets.QDateEdit(QtCore.QDate.currentDate().addYears(1))
        self.shop_status_input = QtWidgets.QComboBox()
        self.shop_status_input.addItems(["مؤجر", "شاغر", "صيانة"])

        form_layout.addWidget(QtWidgets.QLabel("اسم المحل/العقار:"), 0, 0); form_layout.addWidget(self.shop_name_input, 0, 1)
        form_layout.addWidget(QtWidgets.QLabel("اسم المستأجر:"), 0, 2); form_layout.addWidget(self.tenant_name_input, 0, 3)
        form_layout.addWidget(QtWidgets.QLabel("قيمة الإيجار:"), 1, 0); form_layout.addWidget(self.rent_amount_input, 1, 1)
        form_layout.addWidget(QtWidgets.QLabel("حساب الكهرباء:"), 1, 2); form_layout.addWidget(self.elec_account_input, 1, 3)
        form_layout.addWidget(QtWidgets.QLabel("بداية العقد:"), 2, 0); form_layout.addWidget(self.contract_start_input, 2, 1)
        form_layout.addWidget(QtWidgets.QLabel("نهاية العقد:"), 2, 2); form_layout.addWidget(self.contract_end_input, 2, 3)
        form_layout.addWidget(QtWidgets.QLabel("الحالة:"), 3, 0); form_layout.addWidget(self.shop_status_input, 3, 1)
        layout.addWidget(form_group)

        btn_layout = QtWidgets.QHBoxLayout()
        add_btn = QtWidgets.QPushButton("إضافة عقار")
        self.set_btn_icon(add_btn, "add.png")
        add_btn.clicked.connect(self.add_shop_to_db)
        add_btn.setStyleSheet("padding: 12px; font-size: 16px; font-weight: bold; background-color: #27ae60; color: white; border-radius: 8px;")

        update_btn = QtWidgets.QPushButton("تعديل المحدد")
        self.set_btn_icon(update_btn, "edit.png")
        update_btn.clicked.connect(self.update_shop_in_db)
        update_btn.setStyleSheet("padding: 12px; font-size: 16px; font-weight: bold; background-color: #2980b9; color: white; border-radius: 8px;")

        delete_btn = QtWidgets.QPushButton("حذف المحدد")
        self.set_btn_icon(delete_btn, "delete.png")
        delete_btn.clicked.connect(self.delete_shop_from_db)
        delete_btn.setStyleSheet("padding: 12px; font-size: 16px; font-weight: bold; background-color: #c0392b; color: white; border-radius: 8px;")

        clear_btn = QtWidgets.QPushButton("مسح الخانات")
        self.set_btn_icon(clear_btn, "clear.png")
        clear_btn.clicked.connect(self.clear_shop_fields)
        clear_btn.setStyleSheet("padding: 12px; font-size: 16px; font-weight: bold; background-color: #7f8c8d; color: white; border-radius: 8px;")

        import_btn = QtWidgets.QPushButton("استيراد Excel")
        self.set_btn_icon(import_btn, "excel.png")
        import_btn.setStyleSheet("padding: 12px; font-size: 16px; font-weight: bold; background-color: #f39c12; color: white; border-radius: 8px;")
        import_btn.clicked.connect(lambda: self.import_excel_to_table("shops", ["shop_name", "tenant_name", "rent_amount", "contract_start", "contract_end", "electricity_account", "status"], [0], self.load_shops_data))

        btn_layout.addWidget(add_btn); btn_layout.addWidget(update_btn); btn_layout.addWidget(delete_btn); btn_layout.addWidget(clear_btn); btn_layout.addWidget(import_btn)
        layout.addLayout(btn_layout)

        self.shop_table = QtWidgets.QTableWidget()
        self.shop_table.setColumnCount(8)
        self.shop_table.setHorizontalHeaderLabels(["ID", "العقار/المحل", "المستأجر", "الإيجار", "بداية العقد", "نهاية العقد", "الكهرباء", "الحالة"])
        self.shop_table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        self.shop_table.hideColumn(0)
        self.shop_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.shop_table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.shop_table.itemSelectionChanged.connect(self.fill_shop_fields_from_selection)
        layout.addWidget(self.shop_table)

        self.load_shops_data()
        self.stacked_widget.addWidget(page)

    def load_shops_data(self):
        self.shop_table.setRowCount(0)
        conn = sqlite3.connect(DB_PATH)
        rows = conn.execute("SELECT * FROM shops").fetchall()
        conn.close()
        for row_idx, row_data in enumerate(rows):
            self.shop_table.insertRow(row_idx)
            for col_idx, value in enumerate(row_data):
                item = QtWidgets.QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignCenter)
                self.shop_table.setItem(row_idx, col_idx, item)

    def add_shop_to_db(self):
        conn = sqlite3.connect(DB_PATH)
        conn.execute("INSERT INTO shops (shop_name, tenant_name, rent_amount, contract_start, contract_end, electricity_account, status) VALUES (?,?,?,?,?,?,?)",
                     (self.shop_name_input.text(), self.tenant_name_input.text(), self.rent_amount_input.text(),
                      self.contract_start_input.date().toString("yyyy-MM-dd"), self.contract_end_input.date().toString("yyyy-MM-dd"),
                      self.elec_account_input.text(), self.shop_status_input.currentText()))
        conn.commit(); conn.close()
        self.clear_shop_fields()
        self.load_shops_data()

    def update_shop_in_db(self):
        row = self.shop_table.currentRow()
        if row < 0: return QtWidgets.QMessageBox.warning(self, "تنبيه", "حدد عقاراً للتعديل")
        record_id = self.shop_table.item(row, 0).text()
        conn = sqlite3.connect(DB_PATH)
        conn.execute("UPDATE shops SET shop_name=?, tenant_name=?, rent_amount=?, contract_start=?, contract_end=?, electricity_account=?, status=? WHERE id=?",
                     (self.shop_name_input.text(), self.tenant_name_input.text(), self.rent_amount_input.text(),
                      self.contract_start_input.date().toString("yyyy-MM-dd"), self.contract_end_input.date().toString("yyyy-MM-dd"),
                      self.elec_account_input.text(), self.shop_status_input.currentText(), record_id))
        conn.commit(); conn.close()
        self.load_shops_data()

    def delete_shop_from_db(self):
        row = self.shop_table.currentRow()
        if row < 0: return
        if QtWidgets.QMessageBox.question(self, "تأكيد", "هل أنت متأكد من الحذف؟") == QtWidgets.QMessageBox.Yes:
            conn = sqlite3.connect(DB_PATH)
            conn.execute("DELETE FROM shops WHERE id=?", (self.shop_table.item(row, 0).text(),))
            conn.commit(); conn.close()
            self.clear_shop_fields()
            self.load_shops_data()

    def clear_shop_fields(self):
        self.shop_name_input.clear(); self.tenant_name_input.clear(); self.rent_amount_input.clear(); self.elec_account_input.clear()
        self.contract_start_input.setDate(QtCore.QDate.currentDate()); self.contract_end_input.setDate(QtCore.QDate.currentDate().addYears(1))
        self.shop_table.clearSelection()

    def fill_shop_fields_from_selection(self):
        row = self.shop_table.currentRow()
        if row < 0: return
        self.shop_name_input.setText(self.shop_table.item(row, 1).text())
        self.tenant_name_input.setText(self.shop_table.item(row, 2).text())
        self.rent_amount_input.setText(self.shop_table.item(row, 3).text())
        self.contract_start_input.setDate(QtCore.QDate.fromString(self.shop_table.item(row, 4).text(), "yyyy-MM-dd"))
        self.contract_end_input.setDate(QtCore.QDate.fromString(self.shop_table.item(row, 5).text(), "yyyy-MM-dd"))
        self.elec_account_input.setText(self.shop_table.item(row, 6).text())
        self.shop_status_input.setCurrentText(self.shop_table.item(row, 7).text())

    # ==================== 3. شاشة الموارد البشرية ====================
    def create_hr_page(self):
        page = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(page)

        form_group = QtWidgets.QGroupBox("ملف الموظف الجديد")
        form_layout = QtWidgets.QGridLayout(form_group)

        self.emp_name_input = QtWidgets.QLineEdit()
        self.emp_job_input = QtWidgets.QLineEdit()
        self.emp_salary_input = QtWidgets.QLineEdit()
        self.emp_hire_input = QtWidgets.QDateEdit(QtCore.QDate.currentDate())
        self.emp_status_input = QtWidgets.QComboBox()
        self.emp_status_input.addItems(["على رأس العمل", "إجازة", "مستقيل"])

        form_layout.addWidget(QtWidgets.QLabel("اسم الموظف:"), 0, 0); form_layout.addWidget(self.emp_name_input, 0, 1)
        form_layout.addWidget(QtWidgets.QLabel("المسمى الوظيفي:"), 0, 2); form_layout.addWidget(self.emp_job_input, 0, 3)
        form_layout.addWidget(QtWidgets.QLabel("الراتب الشهري:"), 1, 0); form_layout.addWidget(self.emp_salary_input, 1, 1)
        form_layout.addWidget(QtWidgets.QLabel("تاريخ التعيين:"), 1, 2); form_layout.addWidget(self.emp_hire_input, 1, 3)
        form_layout.addWidget(QtWidgets.QLabel("حالة الموظف:"), 2, 0); form_layout.addWidget(self.emp_status_input, 2, 1)
        layout.addWidget(form_group)

        btn_layout = QtWidgets.QHBoxLayout()
        add_btn = QtWidgets.QPushButton("إضافة موظف")
        self.set_btn_icon(add_btn, "add.png")
        add_btn.clicked.connect(self.add_emp_to_db)
        add_btn.setStyleSheet("padding: 12px; font-size: 16px; font-weight: bold; background-color: #27ae60; color: white; border-radius: 8px;")

        update_btn = QtWidgets.QPushButton("تعديل المحدد")
        self.set_btn_icon(update_btn, "edit.png")
        update_btn.clicked.connect(self.update_emp_in_db)
        update_btn.setStyleSheet("padding: 12px; font-size: 16px; font-weight: bold; background-color: #2980b9; color: white; border-radius: 8px;")

        delete_btn = QtWidgets.QPushButton("حذف المحدد")
        self.set_btn_icon(delete_btn, "delete.png")
        delete_btn.clicked.connect(self.delete_emp_from_db)
        delete_btn.setStyleSheet("padding: 12px; font-size: 16px; font-weight: bold; background-color: #c0392b; color: white; border-radius: 8px;")

        clear_btn = QtWidgets.QPushButton("مسح الخانات")
        self.set_btn_icon(clear_btn, "clear.png")
        clear_btn.clicked.connect(self.clear_emp_fields)
        clear_btn.setStyleSheet("padding: 12px; font-size: 16px; font-weight: bold; background-color: #7f8c8d; color: white; border-radius: 8px;")

        import_btn = QtWidgets.QPushButton("استيراد Excel")
        self.set_btn_icon(import_btn, "excel.png")
        import_btn.setStyleSheet("padding: 12px; font-size: 16px; font-weight: bold; background-color: #f39c12; color: white; border-radius: 8px;")
        import_btn.clicked.connect(lambda: self.import_excel_to_table("employees", ["name", "job_title", "salary", "hire_date", "status"], [0], self.load_emp_data))

        btn_layout.addWidget(add_btn); btn_layout.addWidget(update_btn); btn_layout.addWidget(delete_btn); btn_layout.addWidget(clear_btn); btn_layout.addWidget(import_btn)
        layout.addLayout(btn_layout)

        self.emp_table = QtWidgets.QTableWidget()
        self.emp_table.setColumnCount(6)
        self.emp_table.setHorizontalHeaderLabels(["ID", "اسم الموظف", "الوظيفة", "الراتب", "تاريخ التعيين", "الحالة"])
        self.emp_table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        self.emp_table.hideColumn(0)
        self.emp_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.emp_table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.emp_table.itemSelectionChanged.connect(self.fill_emp_fields_from_selection)
        layout.addWidget(self.emp_table)

        self.load_emp_data()
        self.stacked_widget.addWidget(page)

    def load_emp_data(self):
        self.emp_table.setRowCount(0)
        conn = sqlite3.connect(DB_PATH)
        rows = conn.execute("SELECT * FROM employees").fetchall()
        conn.close()
        for row_idx, row_data in enumerate(rows):
            self.emp_table.insertRow(row_idx)
            for col_idx, value in enumerate(row_data):
                item = QtWidgets.QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignCenter)
                self.emp_table.setItem(row_idx, col_idx, item)

    def add_emp_to_db(self):
        conn = sqlite3.connect(DB_PATH)
        conn.execute("INSERT INTO employees (name, job_title, salary, hire_date, status) VALUES (?,?,?,?,?)",
                     (self.emp_name_input.text(), self.emp_job_input.text(), self.emp_salary_input.text(),
                      self.emp_hire_input.date().toString("yyyy-MM-dd"), self.emp_status_input.currentText()))
        conn.commit(); conn.close()
        self.clear_emp_fields()
        self.load_emp_data()

    def update_emp_in_db(self):
        row = self.emp_table.currentRow()
        if row < 0: return QtWidgets.QMessageBox.warning(self, "تنبيه", "حدد صفاً للتعديل")
        record_id = self.emp_table.item(row, 0).text()
        conn = sqlite3.connect(DB_PATH)
        conn.execute("UPDATE employees SET name=?, job_title=?, salary=?, hire_date=?, status=? WHERE id=?",
                     (self.emp_name_input.text(), self.emp_job_input.text(), self.emp_salary_input.text(),
                      self.emp_hire_input.date().toString("yyyy-MM-dd"), self.emp_status_input.currentText(), record_id))
        conn.commit(); conn.close()
        self.load_emp_data()

    def delete_emp_from_db(self):
        row = self.emp_table.currentRow()
        if row < 0: return
        if QtWidgets.QMessageBox.question(self, "تأكيد", "هل أنت متأكد من الحذف؟") == QtWidgets.QMessageBox.Yes:
            conn = sqlite3.connect(DB_PATH)
            conn.execute("DELETE FROM employees WHERE id=?", (self.emp_table.item(row, 0).text(),))
            conn.commit(); conn.close()
            self.clear_emp_fields()
            self.load_emp_data()

    def clear_emp_fields(self):
        self.emp_name_input.clear(); self.emp_job_input.clear(); self.emp_salary_input.clear()
        self.emp_hire_input.setDate(QtCore.QDate.currentDate())
        self.emp_table.clearSelection()

    def fill_emp_fields_from_selection(self):
        row = self.emp_table.currentRow()
        if row < 0: return
        self.emp_name_input.setText(self.emp_table.item(row, 1).text())
        self.emp_job_input.setText(self.emp_table.item(row, 2).text())
        self.emp_salary_input.setText(self.emp_table.item(row, 3).text())
        self.emp_hire_input.setDate(QtCore.QDate.fromString(self.emp_table.item(row, 4).text(), "yyyy-MM-dd"))
        self.emp_status_input.setCurrentText(self.emp_table.item(row, 5).text())

    # ==================== 4. شاشة الإدارة المالية ====================
    def create_finance_page(self):
        page = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(page)

        form_group = QtWidgets.QGroupBox("تسجيل حركة مالية (سند)")
        form_layout = QtWidgets.QGridLayout(form_group)

        self.fin_type = QtWidgets.QComboBox(); self.fin_type.addItems(["إيرادات", "مصاريف"])
        self.fin_amount = QtWidgets.QLineEdit(); self.fin_amount.setPlaceholderText("0.00")
        self.fin_category = QtWidgets.QLineEdit(); self.fin_category.setPlaceholderText("مثال: إيجارات، فواتير، رواتب")
        self.fin_date = QtWidgets.QDateEdit(QtCore.QDate.currentDate())
        self.fin_desc = QtWidgets.QLineEdit(); self.fin_desc.setPlaceholderText("شرح وتفاصيل الحركة المفتوحة")

        form_layout.addWidget(QtWidgets.QLabel("نوع الحركة:"), 0, 0); form_layout.addWidget(self.fin_type, 0, 1)
        form_layout.addWidget(QtWidgets.QLabel("المبلغ المالي:"), 0, 2); form_layout.addWidget(self.fin_amount, 0, 3)
        form_layout.addWidget(QtWidgets.QLabel("التصنيف/البند:"), 1, 0); form_layout.addWidget(self.fin_category, 1, 1)
        form_layout.addWidget(QtWidgets.QLabel("التاريخ:"), 1, 2); form_layout.addWidget(self.fin_date, 1, 3)
        form_layout.addWidget(QtWidgets.QLabel("البيان والوصف:"), 2, 0); form_layout.addWidget(self.fin_desc, 2, 1, 1, 3)
        layout.addWidget(form_group)

        btn_layout = QtWidgets.QHBoxLayout()
        add_btn = QtWidgets.QPushButton("إضافة سند")
        self.set_btn_icon(add_btn, "add.png")
        add_btn.clicked.connect(self.add_finance_record)
        add_btn.setStyleSheet("padding: 12px; font-size: 16px; font-weight: bold; background-color: #27ae60; color: white; border-radius: 8px;")

        delete_btn = QtWidgets.QPushButton("حذف المحدد")
        self.set_btn_icon(delete_btn, "delete.png")
        delete_btn.clicked.connect(self.delete_finance_record)
        delete_btn.setStyleSheet("padding: 12px; font-size: 16px; font-weight: bold; background-color: #c0392b; color: white; border-radius: 8px;")

        import_btn = QtWidgets.QPushButton("استيراد Excel")
        self.set_btn_icon(import_btn, "excel.png")
        import_btn.setStyleSheet("padding: 12px; font-size: 16px; font-weight: bold; background-color: #f39c12; color: white; border-radius: 8px;")
        import_btn.clicked.connect(lambda: self.import_excel_to_table("finance", ["type", "amount", "category", "date", "description"], [1, 3, 4], self.load_finance_data))

        btn_layout.addWidget(add_btn); btn_layout.addWidget(delete_btn); btn_layout.addWidget(import_btn)
        layout.addLayout(btn_layout)

        self.fin_table = QtWidgets.QTableWidget()
        self.fin_table.setColumnCount(6)
        self.fin_table.setHorizontalHeaderLabels(["ID", "نوع السند", "المبلغ", "البند", "التاريخ", "البيان والشرح"])
        self.fin_table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        self.fin_table.hideColumn(0)
        self.fin_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.fin_table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        layout.addWidget(self.fin_table)

        self.load_finance_data()
        self.stacked_widget.addWidget(page)

    def load_finance_data(self):
        self.fin_table.setRowCount(0)
        conn = sqlite3.connect(DB_PATH)
        rows = conn.execute("SELECT * FROM finance").fetchall()
        conn.close()
        for row_idx, row_data in enumerate(rows):
            self.fin_table.insertRow(row_idx)
            for col_idx, value in enumerate(row_data):
                item = QtWidgets.QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignCenter)
                self.fin_table.setItem(row_idx, col_idx, item)
        if hasattr(self, 'canvas'):
            self.plot_home_chart()

    def add_finance_record(self):
        try:
            amt = float(self.fin_amount.text())
        except:
            return QtWidgets.QMessageBox.warning(self, "خطأ", "أدخل رقم مبلغ صحيح")
        conn = sqlite3.connect(DB_PATH)
        conn.execute("INSERT INTO finance (type, amount, category, date, description) VALUES (?,?,?,?,?)",
                     (self.fin_type.currentText(), amt, self.fin_category.text(),
                      self.fin_date.date().toString("yyyy-MM-dd"), self.fin_desc.text()))
        conn.commit(); conn.close()
        self.fin_amount.clear(); self.fin_category.clear(); self.fin_desc.clear()
        self.load_finance_data()

    def delete_finance_record(self):
        row = self.fin_table.currentRow()
        if row < 0: return
        if QtWidgets.QMessageBox.question(self, "تأكيد", "حذف السند المالي المحدد؟") == QtWidgets.QMessageBox.Yes:
            conn = sqlite3.connect(DB_PATH)
            conn.execute("DELETE FROM finance WHERE id=?", (self.fin_table.item(row, 0).text(),))
            conn.commit(); conn.close()
            self.load_finance_data()

    # ==================== 5. شاشة الموردين والمشتريات ====================
    def create_suppliers_purchases_page(self):
        page = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(page)
        
        tabs = QtWidgets.QTabWidget()
        supplier_tab = QtWidgets.QWidget()
        self.setup_suppliers_tab(supplier_tab)
        tabs.addTab(supplier_tab, "سجل الموردين")
        
        purchase_tab = QtWidgets.QWidget()
        self.setup_purchases_tab(purchase_tab)
        tabs.addTab(purchase_tab, "فاتورة المشتريات")
        
        layout.addWidget(tabs)
        self.stacked_widget.addWidget(page)

    def setup_suppliers_tab(self, parent_widget):
        layout = QtWidgets.QVBoxLayout(parent_widget)
        form_group = QtWidgets.QGroupBox("إضافة مورد جديد")
        form_layout = QtWidgets.QGridLayout(form_group)

        self.supp_name = QtWidgets.QLineEdit(); self.supp_name.setPlaceholderText("اسم المورد / المندوب")
        self.supp_company = QtWidgets.QLineEdit(); self.supp_company.setPlaceholderText("اسم الشركة")
        self.supp_phone = QtWidgets.QLineEdit(); self.supp_phone.setPlaceholderText("رقم الهاتف")
        self.supp_notes = QtWidgets.QLineEdit(); self.supp_notes.setPlaceholderText("ملاحظات")

        form_layout.addWidget(QtWidgets.QLabel("اسم المورد:"), 0, 0); form_layout.addWidget(self.supp_name, 0, 1)
        form_layout.addWidget(QtWidgets.QLabel("الشركة:"), 0, 2); form_layout.addWidget(self.supp_company, 0, 3)
        form_layout.addWidget(QtWidgets.QLabel("الهاتف:"), 1, 0); form_layout.addWidget(self.supp_phone, 1, 1)
        form_layout.addWidget(QtWidgets.QLabel("ملاحظات:"), 1, 2); form_layout.addWidget(self.supp_notes, 1, 3)
        layout.addWidget(form_group)

        btn_layout = QtWidgets.QHBoxLayout()
        add_btn = QtWidgets.QPushButton("إضافة مورد")
        self.set_btn_icon(add_btn, "add.png")
        add_btn.clicked.connect(self.add_supplier)
        add_btn.setStyleSheet("padding: 12px; font-size: 16px; font-weight: bold; background-color: #27ae60; color: white; border-radius: 8px;")
        
        del_btn = QtWidgets.QPushButton("حذف المحدد")
        self.set_btn_icon(del_btn, "delete.png")
        del_btn.clicked.connect(self.delete_supplier)
        del_btn.setStyleSheet("padding: 12px; font-size: 16px; font-weight: bold; background-color: #c0392b; color: white; border-radius: 8px;")
        
        import_btn = QtWidgets.QPushButton("استيراد Excel")
        self.set_btn_icon(import_btn, "excel.png")
        import_btn.setStyleSheet("padding: 12px; font-size: 16px; font-weight: bold; background-color: #f39c12; color: white; border-radius: 8px;")
        import_btn.clicked.connect(lambda: self.import_excel_to_table("suppliers", ["name", "company", "phone", "notes"], [0], self.load_suppliers_data))

        btn_layout.addWidget(add_btn); btn_layout.addWidget(del_btn); btn_layout.addWidget(import_btn)
        layout.addLayout(btn_layout)

        self.supp_table = QtWidgets.QTableWidget()
        self.supp_table.setColumnCount(5)
        self.supp_table.setHorizontalHeaderLabels(["ID", "اسم المورد", "الشركة", "الهاتف", "ملاحظات"])
        self.supp_table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        self.supp_table.hideColumn(0)
        self.supp_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.supp_table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        layout.addWidget(self.supp_table)
        self.load_suppliers_data()

    def load_suppliers_data(self):
        self.supp_table.setRowCount(0)
        conn = sqlite3.connect(DB_PATH)
        rows = conn.execute("SELECT * FROM suppliers").fetchall()
        conn.close()
        for r_idx, r_data in enumerate(rows):
            self.supp_table.insertRow(r_idx)
            for c_idx, val in enumerate(r_data):
                item = QtWidgets.QTableWidgetItem(str(val))
                item.setTextAlignment(Qt.AlignCenter)
                self.supp_table.setItem(r_idx, c_idx, item)

    def add_supplier(self):
        if not self.supp_name.text(): return
        conn = sqlite3.connect(DB_PATH)
        conn.execute("INSERT INTO suppliers (name, company, phone, notes) VALUES (?,?,?,?)",
                     (self.supp_name.text(), self.supp_company.text(), self.supp_phone.text(), self.supp_notes.text()))
        conn.commit(); conn.close()
        self.supp_name.clear(); self.supp_company.clear(); self.supp_phone.clear(); self.supp_notes.clear()
        self.load_suppliers_data()

    def delete_supplier(self):
        row = self.supp_table.currentRow()
        if row < 0: return
        conn = sqlite3.connect(DB_PATH)
        conn.execute("DELETE FROM suppliers WHERE id=?", (self.supp_table.item(row, 0).text(),))
        conn.commit(); conn.close()
        self.load_suppliers_data()

    def setup_purchases_tab(self, parent_widget):
        layout = QtWidgets.QVBoxLayout(parent_widget)
        form_group = QtWidgets.QGroupBox("تسجيل فاتورة شراء واردة")
        form_layout = QtWidgets.QGridLayout(form_group)

        self.pur_invoice = QtWidgets.QLineEdit(); self.pur_invoice.setPlaceholderText("رقم الفاتورة")
        self.pur_supplier = QtWidgets.QLineEdit(); self.pur_supplier.setPlaceholderText("اسم المورد")
        self.pur_amount = QtWidgets.QLineEdit(); self.pur_amount.setPlaceholderText("0.00")
        self.pur_date = QtWidgets.QDateEdit(QtCore.QDate.currentDate())
        self.pur_status = QtWidgets.QComboBox(); self.pur_status.addItems(["مدفوعة كاملة", "آجل / متبقي"])

        form_layout.addWidget(QtWidgets.QLabel("رقم الفاتورة:"), 0, 0); form_layout.addWidget(self.pur_invoice, 0, 1)
        form_layout.addWidget(QtWidgets.QLabel("اسم المورد:"), 0, 2); form_layout.addWidget(self.pur_supplier, 0, 3)
        form_layout.addWidget(QtWidgets.QLabel("قيمة الفاتورة:"), 1, 0); form_layout.addWidget(self.pur_amount, 1, 1)
        form_layout.addWidget(QtWidgets.QLabel("تاريخ الفاتورة:"), 1, 2); form_layout.addWidget(self.pur_date, 1, 3)
        form_layout.addWidget(QtWidgets.QLabel("حالة السداد:"), 2, 0); form_layout.addWidget(self.pur_status, 2, 1)
        layout.addWidget(form_group)

        btn_layout = QtWidgets.QHBoxLayout()
        add_btn = QtWidgets.QPushButton("إضافة فاتورة")
        self.set_btn_icon(add_btn, "add.png")
        add_btn.clicked.connect(self.add_purchase)
        add_btn.setStyleSheet("padding: 12px; font-size: 16px; font-weight: bold; background-color: #27ae60; color: white; border-radius: 8px;")
        
        del_btn = QtWidgets.QPushButton("حذف المحدد")
        self.set_btn_icon(del_btn, "delete.png")
        del_btn.clicked.connect(self.delete_purchase)
        del_btn.setStyleSheet("padding: 12px; font-size: 16px; font-weight: bold; background-color: #c0392b; color: white; border-radius: 8px;")
        
        import_btn = QtWidgets.QPushButton("استيراد Excel")
        self.set_btn_icon(import_btn, "excel.png")
        import_btn.setStyleSheet("padding: 12px; font-size: 16px; font-weight: bold; background-color: #f39c12; color: white; border-radius: 8px;")
        import_btn.clicked.connect(lambda: self.import_excel_to_table("purchases", ["invoice_no", "supplier_name", "amount", "date", "status"], [0], self.load_purchases_data))

        btn_layout.addWidget(add_btn); btn_layout.addWidget(del_btn); btn_layout.addWidget(import_btn)
        layout.addLayout(btn_layout)

        self.pur_table = QtWidgets.QTableWidget()
        self.pur_table.setColumnCount(6)
        self.pur_table.setHorizontalHeaderLabels(["ID", "رقم الفاتورة", "المورد", "المبلغ الإجمالي", "التاريخ", "الحالة"])
        self.pur_table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        self.pur_table.hideColumn(0)
        self.pur_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.pur_table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        layout.addWidget(self.pur_table)
        self.load_purchases_data()

    def load_purchases_data(self):
        self.pur_table.setRowCount(0)
        conn = sqlite3.connect(DB_PATH)
        rows = conn.execute("SELECT * FROM purchases").fetchall()
        conn.close()
        for r_idx, r_data in enumerate(rows):
            self.pur_table.insertRow(r_idx)
            for c_idx, val in enumerate(r_data):
                item = QtWidgets.QTableWidgetItem(str(val))
                item.setTextAlignment(Qt.AlignCenter)
                self.pur_table.setItem(r_idx, c_idx, item)

    def add_purchase(self):
        if not self.pur_invoice.text(): return
        conn = sqlite3.connect(DB_PATH)
        conn.execute("INSERT INTO purchases (invoice_no, supplier_name, amount, date, status) VALUES (?,?,?,?,?)",
                     (self.pur_invoice.text(), self.pur_supplier.text(), self.pur_amount.text(),
                      self.pur_date.date().toString("yyyy-MM-dd"), self.pur_status.currentText()))
        conn.commit(); conn.close()
        self.pur_invoice.clear(); self.pur_supplier.clear(); self.pur_amount.clear()
        self.load_purchases_data()

    def delete_purchase(self):
        row = self.pur_table.currentRow()
        if row < 0: return
        conn = sqlite3.connect(DB_PATH)
        conn.execute("DELETE FROM purchases WHERE id=?", (self.pur_table.item(row, 0).text(),))
        conn.commit(); conn.close()
        self.load_purchases_data()

    # ==================== 6. شاشة الأصول والمركبات ====================
    def create_assets_page(self):
        page = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(page)

        form_group = QtWidgets.QGroupBox("بيانات أسطول المركبات والأصول")
        form_layout = QtWidgets.QGridLayout(form_group)

        self.v_plate = QtWidgets.QLineEdit(); self.v_plate.setPlaceholderText("مثال: أ ب ج 1234")
        self.v_model = QtWidgets.QLineEdit(); self.v_model.setPlaceholderText("النوع والموديل")
        self.v_insurance = QtWidgets.QDateEdit(QtCore.QDate.currentDate())
        self.v_installment = QtWidgets.QLineEdit(); self.v_installment.setPlaceholderText("0.00 إن وُجد")
        self.v_status = QtWidgets.QComboBox(); self.v_status.addItems(["نشط ومستمر", "تحت الصيانة", "منتهي الإيجار"])
        self.v_notes = QtWidgets.QLineEdit(); self.v_notes.setPlaceholderText("أي تفاصيل إضافية")

        form_layout.addWidget(QtWidgets.QLabel("رقم اللوحة/الأصل:"), 0, 0); form_layout.addWidget(self.v_plate, 0, 1)
        form_layout.addWidget(QtWidgets.QLabel("الماركة والموديل:"), 0, 2); form_layout.addWidget(self.v_model, 0, 3)
        form_layout.addWidget(QtWidgets.QLabel("انتهاء التأمين/الرخصة:"), 1, 0); form_layout.addWidget(self.v_insurance, 1, 1)
        form_layout.addWidget(QtWidgets.QLabel("قسط التأجير/التمويل:"), 1, 2); form_layout.addWidget(self.v_installment, 1, 3)
        form_layout.addWidget(QtWidgets.QLabel("حالة التشغيل:"), 2, 0); form_layout.addWidget(self.v_status, 2, 1)
        form_layout.addWidget(QtWidgets.QLabel("ملاحظات:"), 2, 2); form_layout.addWidget(self.v_notes, 2, 3)
        layout.addWidget(form_group)

        btn_layout = QtWidgets.QHBoxLayout()
        add_btn = QtWidgets.QPushButton("إضافة مركبة")
        self.set_btn_icon(add_btn, "add.png")
        add_btn.clicked.connect(self.add_vehicle)
        add_btn.setStyleSheet("padding: 12px; font-size: 16px; font-weight: bold; background-color: #27ae60; color: white; border-radius: 8px;")

        update_btn = QtWidgets.QPushButton("تعديل المحدد")
        self.set_btn_icon(update_btn, "edit.png")
        update_btn.clicked.connect(self.update_vehicle)
        update_btn.setStyleSheet("padding: 12px; font-size: 16px; font-weight: bold; background-color: #2980b9; color: white; border-radius: 8px;")

        delete_btn = QtWidgets.QPushButton("حذف المحدد")
        self.set_btn_icon(delete_btn, "delete.png")
        delete_btn.clicked.connect(self.delete_vehicle)
        delete_btn.setStyleSheet("padding: 12px; font-size: 16px; font-weight: bold; background-color: #c0392b; color: white; border-radius: 8px;")

        clear_btn = QtWidgets.QPushButton("مسح الخانات")
        self.set_btn_icon(clear_btn, "clear.png")
        clear_btn.clicked.connect(self.clear_vehicle_fields)
        clear_btn.setStyleSheet("padding: 12px; font-size: 16px; font-weight: bold; background-color: #7f8c8d; color: white; border-radius: 8px;")

        import_btn = QtWidgets.QPushButton("استيراد Excel")
        self.set_btn_icon(import_btn, "excel.png")
        import_btn.setStyleSheet("padding: 12px; font-size: 16px; font-weight: bold; background-color: #f39c12; color: white; border-radius: 8px;")
        import_btn.clicked.connect(lambda: self.import_excel_to_table("vehicles", ["plate_number", "brand_model", "insurance_expiry", "installment_amount", "status", "notes"], [0], self.load_vehicles_data))

        btn_layout.addWidget(add_btn); btn_layout.addWidget(update_btn); btn_layout.addWidget(delete_btn); btn_layout.addWidget(clear_btn); btn_layout.addWidget(import_btn)
        layout.addLayout(btn_layout)

        self.v_table = QtWidgets.QTableWidget()
        self.v_table.setColumnCount(7)
        self.v_table.setHorizontalHeaderLabels(["ID", "رقم اللوحة", "الموديل والنوع", "انتهاء الرخصة", "القسط", "الحالة", "ملاحظات"])
        self.v_table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        self.v_table.hideColumn(0)
        self.v_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.v_table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.v_table.itemSelectionChanged.connect(self.fill_vehicle_fields_from_selection)
        layout.addWidget(self.v_table)
        self.load_vehicles_data()
        self.stacked_widget.addWidget(page)

    def load_vehicles_data(self):
        self.v_table.setRowCount(0)
        conn = sqlite3.connect(DB_PATH)
        rows = conn.execute("SELECT * FROM vehicles").fetchall()
        conn.close()
        for r_idx, r_data in enumerate(rows):
            self.v_table.insertRow(r_idx)
            for c_idx, val in enumerate(r_data):
                item = QtWidgets.QTableWidgetItem(str(val))
                item.setTextAlignment(Qt.AlignCenter)
                self.v_table.setItem(r_idx, c_idx, item)

    def add_vehicle(self):
        if not self.v_plate.text(): return
        conn = sqlite3.connect(DB_PATH)
        conn.execute("INSERT INTO vehicles (plate_number, brand_model, insurance_expiry, installment_amount, status, notes) VALUES (?,?,?,?,?,?)",
                     (self.v_plate.text(), self.v_model.text(), self.v_insurance.date().toString("yyyy-MM-dd"),
                      self.v_installment.text(), self.v_status.currentText(), self.v_notes.text()))
        conn.commit(); conn.close()
        self.clear_vehicle_fields()
        self.load_vehicles_data()

    def update_vehicle(self):
        row = self.v_table.currentRow()
        if row < 0: return
        record_id = self.v_table.item(row, 0).text()
        conn = sqlite3.connect(DB_PATH)
        conn.execute("UPDATE vehicles SET plate_number=?, brand_model=?, insurance_expiry=?, installment_amount=?, status=?, notes=? WHERE id=?",
                     (self.v_plate.text(), self.v_model.text(), self.v_insurance.date().toString("yyyy-MM-dd"),
                      self.v_installment.text(), self.v_status.currentText(), self.v_notes.text(), record_id))
        conn.commit(); conn.close()
        self.load_vehicles_data()

    def delete_vehicle(self):
        row = self.v_table.currentRow()
        if row < 0: return
        if QtWidgets.QMessageBox.question(self, "تأكيد", "هل تريد حذف المركبة المحددة؟") == QtWidgets.QMessageBox.Yes:
            conn = sqlite3.connect(DB_PATH)
            conn.execute("DELETE FROM vehicles WHERE id=?", (self.v_table.item(row, 0).text(),))
            conn.commit(); conn.close()
            self.clear_vehicle_fields()
            self.load_vehicles_data()

    def clear_vehicle_fields(self):
        self.v_plate.clear(); self.v_model.clear(); self.v_installment.clear(); self.v_notes.clear()
        self.v_insurance.setDate(QtCore.QDate.currentDate())
        self.v_table.clearSelection()

    def fill_vehicle_fields_from_selection(self):
        row = self.v_table.currentRow()
        if row < 0: return
        self.v_plate.setText(self.v_table.item(row, 1).text())
        self.v_model.setText(self.v_table.item(row, 2).text())
        self.v_insurance.setDate(QtCore.QDate.fromString(self.v_table.item(row, 3).text(), "yyyy-MM-dd"))
        self.v_installment.setText(self.v_table.item(row, 4).text())
        self.v_status.setCurrentText(self.v_table.item(row, 5).text())
        self.v_notes.setText(self.v_table.item(row, 6).text())

    # ==================== 7. شاشة التقارير والإحصائيات ====================
    def create_reports_page(self):
        page = QtWidgets.QFrame()
        layout = QtWidgets.QVBoxLayout(page)

        title = QtWidgets.QLabel("التقارير والإحصائيات الشاملة")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #1e293b; margin-bottom: 10px;")
        layout.addWidget(title)

        control_layout = QtWidgets.QHBoxLayout()
        self.report_type_combo = QtWidgets.QComboBox()
        self.report_type_combo.addItems([
            "تقرير العقارات والإيجارات",
            "تقرير الموارد البشرية",
            "تقرير الإدارة المالية",
            "تقرير المشتريات والموردين",
            "تقرير الأصول والمركبات"
        ])
        self.report_type_combo.setStyleSheet("padding: 10px; font-size: 16px; min-width: 250px;")
        
        gen_btn = QtWidgets.QPushButton("عرض البيانات")
        self.set_btn_icon(gen_btn, "reports.png")
        gen_btn.clicked.connect(self.generate_report)
        
        export_excel_btn = QtWidgets.QPushButton("تصدير Excel")
        self.set_btn_icon(export_excel_btn, "excel.png")
        export_excel_btn.clicked.connect(self.export_to_excel)
        
        export_pdf_btn = QtWidgets.QPushButton("طباعة / تصدير PDF")
        self.set_btn_icon(export_pdf_btn, "pdf.png")
        export_pdf_btn.clicked.connect(self.export_to_pdf_html)
        
        for btn in [gen_btn, export_excel_btn, export_pdf_btn]:
            btn.setStyleSheet("padding: 12px; font-size: 16px; border-radius: 8px; font-weight: bold; background-color: #34495e; color: white;")

        control_layout.addWidget(QtWidgets.QLabel("اختر نوع التقرير:"))
        control_layout.addWidget(self.report_type_combo, 1)
        control_layout.addWidget(gen_btn)
        control_layout.addWidget(export_excel_btn)
        control_layout.addWidget(export_pdf_btn)
        layout.addLayout(control_layout)

        splitter = QtWidgets.QSplitter(Qt.Vertical)
        
        self.report_table = QtWidgets.QTableWidget()
        self.report_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.report_table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.report_table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        splitter.addWidget(self.report_table)

        self.rep_figure = Figure(figsize=(5, 3), dpi=100)
        self.rep_canvas = FigureCanvas(self.rep_figure)
        splitter.addWidget(self.rep_canvas)
        
        layout.addWidget(splitter)
        self.stacked_widget.addWidget(page)
        self.generate_report()

    def generate_report(self):
        report_index = self.report_type_combo.currentIndex()
        self.report_table.setRowCount(0)
        self.rep_figure.clear() 
        ax = self.rep_figure.add_subplot(111)
        
        conn = sqlite3.connect(DB_PATH)

        if report_index == 0: 
            headers = ["ID", "اسم المحل", "المستأجر", "الإيجار", "بداية العقد", "نهاية العقد", "الكهرباء", "الحالة"]
            data = conn.execute("SELECT * FROM shops").fetchall()
            names = [row[1] for row in data]
            amounts = [float(str(row[3]).replace(',', '')) if str(row[3]).replace('.','').replace(',','').isdigit() else 0 for row in data]
            if names: ax.bar(names, amounts, color='#3498db'); ax.set_title("Rent Amounts by Shop")
                
        elif report_index == 1:
            headers = ["ID", "اسم الموظف", "المسمى الوظيفي", "الراتب", "تاريخ التعيين", "الحالة"]
            data = conn.execute("SELECT * FROM employees").fetchall()
            names = [row[1] for row in data]
            amounts = [float(str(row[3]).replace(',', '')) if str(row[3]).replace('.','').replace(',','').isdigit() else 0 for row in data]
            if names: ax.bar(names, amounts, color='#2ecc71'); ax.set_title("Employee Salaries")

        elif report_index == 2:
            headers = ["ID", "النوع", "المبلغ", "التصنيف", "التاريخ", "البيان"]
            data = conn.execute("SELECT * FROM finance").fetchall()
            income = sum([float(row[2]) for row in data if row[1] == "إيرادات"])
            expense = sum([float(row[2]) for row in data if row[1] == "مصاريف"])
            if income > 0 or expense > 0:
                ax.pie([income, expense], labels=['Income', 'Expenses'], autopct='%1.1f%%', colors=['#2ecc71', '#e74c3c'])
                ax.set_title("Income vs Expenses")

        elif report_index == 3:
            headers = ["ID", "رقم الفاتورة", "المورد", "المبلغ", "التاريخ", "الحالة"]
            data = conn.execute("SELECT * FROM purchases").fetchall()
            suppliers = [row[2] for row in data]
            amounts = [float(row[3]) if str(row[3]).replace('.','').isdigit() else 0 for row in data]
            if suppliers: ax.bar(suppliers, amounts, color='#9b59b6'); ax.set_title("Purchases by Supplier")

        else: 
            headers = ["ID", "رقم اللوحة", "النوع والموديل", "انتهاء التأمين", "القسط", "الحالة", "ملاحظات"]
            data = conn.execute("SELECT * FROM vehicles").fetchall()
            statuses = [row[5] for row in data]
            status_counts = {i:statuses.count(i) for i in set(statuses)}
            if status_counts:
                ax.pie(status_counts.values(), labels=status_counts.keys(), autopct='%1.1f%%')
                ax.set_title("Vehicles Status")

        self.rep_canvas.draw()
        
        self.report_table.setColumnCount(len(headers))
        self.report_table.setHorizontalHeaderLabels(headers)
        self.report_table.hideColumn(0)
        
        for row_idx, row_data in enumerate(data):
            self.report_table.insertRow(row_idx)
            for col_idx, item_data in enumerate(row_data):
                item = QtWidgets.QTableWidgetItem(str(item_data) if item_data is not None else "")
                item.setTextAlignment(Qt.AlignCenter)
                self.report_table.setItem(row_idx, col_idx, item)
                
        conn.close()

    def export_to_excel(self):
        if self.report_table.rowCount() == 0:
            return QtWidgets.QMessageBox.warning(self, "تنبيه", "لا توجد بيانات لتصديرها!")
        path, _ = QtWidgets.QFileDialog.getSaveFileName(self, "حفظ التقرير كـ Excel", "", "CSV Files (*.csv)")
        if not path: return
        try:
            with open(path, 'w', newline='', encoding='utf-8-sig') as stream:
                writer = csv.writer(stream)
                headers = [self.report_table.horizontalHeaderItem(col).text() for col in range(self.report_table.columnCount())]
                writer.writerow(headers)
                for row in range(self.report_table.rowCount()):
                    row_data = [self.report_table.item(row, col).text() for col in range(self.report_table.columnCount())]
                    writer.writerow(row_data)
            QtWidgets.QMessageBox.information(self, "نجاح", "تم تصدير التقرير بنجاح!")
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "خطأ", str(e))

    def export_to_pdf_html(self):
        if self.report_table.rowCount() == 0:
            return QtWidgets.QMessageBox.warning(self, "تنبيه", "لا توجد بيانات لطباعتها!")
        html_content = f"""
        <html dir="rtl"><head><meta charset="utf-8"><title>{self.report_type_combo.currentText()}</title>
        <style>body {{ font-family: Tahoma, sans-serif; padding: 20px; }} h2 {{ text-align: center; color: #2c3e50; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }} th, td {{ border: 1px solid #bdc3c7; padding: 12px; text-align: center; }}
        th {{ background-color: #34495e; color: white; }} tr:nth-child(even) {{ background-color: #f2f2f2; }}</style></head>
        <body><h2>{self.report_type_combo.currentText()}</h2><table><thead><tr>
        """
        for col in range(1, self.report_table.columnCount()):
            html_content += f"<th>{self.report_table.horizontalHeaderItem(col).text()}</th>"
        html_content += "</tr></thead><tbody>"
        for row in range(self.report_table.rowCount()):
            html_content += "<tr>"
            for col in range(1, self.report_table.columnCount()):
                item = self.report_table.item(row, col)
                html_content += f"<td>{item.text() if item else ''}</td>"
            html_content += "</tr>"
        html_content += "</tbody></table></body></html>"
        path, _ = QtWidgets.QFileDialog.getSaveFileName(self, "حفظ التقرير للطباعة", "", "HTML Files (*.html)")
        if path:
            with open(path, 'w', encoding='utf-8') as f: f.write(html_content)
            webbrowser.open(path)

