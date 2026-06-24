import sqlite3
import os


DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "company_data.db")

def create_connection():
    """إنشاء اتصال بقاعدة البيانات"""
    conn = None
    try:
        conn = sqlite3.connect(DB_PATH)
        return conn
    except Exception as e:
        print(f"Error connecting to database: {e}")
    return conn

def setup_database():
    """إنشاء الجداول الأساسية إذا لم تكن موجودة"""
    conn = create_connection()
    if conn is not None:
        cursor = conn.cursor()

        # 1. إنشاء جدول المحلات والعقارات
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS shops (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                shop_name TEXT NOT NULL,
                tenant_name TEXT,
                rent_amount REAL,
                contract_start DATE,
                contract_end DATE,
                electricity_account TEXT,
                status TEXT DEFAULT 'مؤجر'
            )
        ''')

        # 2. إنشاء جدول الموظفين
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                emp_name TEXT NOT NULL,
                phone TEXT,
                job_title TEXT,
                kafala_status TEXT DEFAULT 'على كفالة الشركة',
                health_insurance_expiry DATE,
                iqama_expiry DATE
            )
        ''')

        conn.commit()
        conn.close()
        print("تم إعداد قاعدة البيانات والجداول بنجاح! ✅")
    else:
        print("فشل الاتصال بقاعدة البيانات. ❌")

if __name__ == '__main__':
    setup_database()