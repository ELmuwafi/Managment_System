from PyQt5 import QtWidgets
from main_app import ModernERP
import sys 

# ==================== كتلة التشغيل الأساسية ====================
if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = ModernERP()
    window.show()
    sys.exit(app.exec_())