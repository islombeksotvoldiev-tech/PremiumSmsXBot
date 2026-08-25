import psycopg2
import secrets
from config import DATABASE_URL

def get_connection():
    url = DATABASE_URL
    if url and url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql://", 1)
    return psycopg2.connect(url)

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id BIGINT PRIMARY KEY,
            full_name TEXT,
            referrals_count INT DEFAULT 0,
            diamonds_count INT DEFAULT 0,
            balance INT DEFAULT 0,
            total_deposited INT DEFAULT 0,
            discount_expiry TIMESTAMP NULL,
            notify_enabled BOOLEAN DEFAULT TRUE,
            api_key TEXT UNIQUE
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS promocodes (
            code TEXT PRIMARY KEY,
            reward_amount INT NOT NULL
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS used_promocodes (
            user_id BIGINT,
            code TEXT,
            PRIMARY KEY (user_id, code)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS payment_methods (
            id SERIAL PRIMARY KEY,
            name TEXT NOT NULL,
            card_number TEXT NOT NULL,
            photo_url TEXT,
            is_auto BOOLEAN DEFAULT TRUE
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id SERIAL PRIMARY KEY,
            user_id BIGINT,
            amount INT,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT NOW()
        )
    ''')
    
    # Buyurtmalar jadvali (SMM, SMS va Telegram Xizmatlari uchun)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id SERIAL PRIMARY KEY,
            user_id BIGINT NOT NULL,
            category TEXT NOT NULL,          -- 'smm', 'sms', 'tg_service'
            service_name TEXT NOT NULL,      -- masalan: 'Instagram Followers' yoki 'Telegram Stars'
            smm_order_id INT NULL,           -- SMM uchun API ID
            phone_number TEXT NULL,          -- SMS bo'lsa telefon raqam
            sms_code TEXT NULL,              -- SMS bo'lsa kelgan kod
            status TEXT DEFAULT 'kutilmoqda', -- 'kutilmoqda', 'bajarilgan', 'bekor qilingan'
            created_at TIMESTAMP DEFAULT NOW()
        )
    ''')
    
    cursor.execute("INSERT INTO settings (key, value) VALUES ('discount_price', '200000') ON CONFLICT DO NOTHING")
    cursor.execute("INSERT INTO settings (key, value) VALUES ('discount_percent', '10') ON CONFLICT DO NOTHING")
    cursor.execute("INSERT INTO settings (key, value) VALUES ('discount_days', '10') ON CONFLICT DO NOTHING")
    cursor.execute("INSERT INTO settings (key, value) VALUES ('manual_url', 'https://t.me/Mavlonbek_Abdusattarov') ON CONFLICT DO NOTHING")
    cursor.execute("INSERT INTO settings (key, value) VALUES ('api_base_url', 'https://premiumsms.uz/api/v2') ON CONFLICT DO NOTHING")

    conn.commit()
    cursor.close()
    conn.close()

def add_user(user_id: int, full_name: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO users (user_id, full_name)
        VALUES (%s, %s)
        ON CONFLICT (user_id) DO NOTHING
    ''', (user_id, full_name))
    conn.commit()
    cursor.close()
    conn.close()

def add_referral(referrer_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE users 
        SET referrals_count = referrals_count + 1, 
            diamonds_count = diamonds_count + 2, 
            balance = balance + 200 
        WHERE user_id = %s
    ''', (referrer_id,))
    conn.commit()
    cursor.close()
    conn.close()

def get_user_data(user_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT referrals_count, diamonds_count, balance, total_deposited FROM users WHERE user_id = %s", (user_id,))
    data = cursor.fetchone()
    cursor.close()
    conn.close()
    return data if data else (0, 0, 0, 0)

def get_top_referrals(by_diamonds=False):
    conn = get_connection()
    cursor = conn.cursor()
    order_col = "diamonds_count" if by_diamonds else "referrals_count"
    cursor.execute(f"SELECT full_name, {order_col} FROM users WHERE {order_col} > 0 ORDER BY {order_col} DESC LIMIT 10")
    top_list = cursor.fetchall()
    cursor.close()
    conn.close()
    return top_list

def use_promocode(user_id: int, code: str):
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT reward_amount FROM promocodes WHERE LOWER(code) = LOWER(%s)", (code,))
    promo = cursor.fetchone()
    
    if not promo:
        cursor.close()
        conn.close()
        return False, "not_found"
    
    reward = promo[0]
    
    cursor.execute("SELECT 1 FROM used_promocodes WHERE user_id = %s AND LOWER(code) = LOWER(%s)", (user_id, code))
    if cursor.fetchone():
        cursor.close()
        conn.close()
        return False, "used"
    
    cursor.execute("UPDATE users SET balance = balance + %s WHERE user_id = %s", (reward, user_id))
    cursor.execute("INSERT INTO used_promocodes (user_id, code) VALUES (%s, LOWER(%s))", (user_id, code))
    
    conn.commit()
    cursor.close()
    conn.close()
    return True, reward

def get_setting_value(key: str, default: str = "") -> str:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT value FROM settings WHERE key = %s", (key,))
    res = cursor.fetchone()
    cursor.close()
    conn.close()
    return res[0] if res else default

def set_setting_value(key: str, value: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO settings (key, value) VALUES (%s, %s)
        ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value
    ''', (key, value))
    conn.commit()
    cursor.close()
    conn.close()

def get_discount_settings():
    price = int(get_setting_value('discount_price', '200000'))
    percent = int(get_setting_value('discount_percent', '10'))
    days = int(get_setting_value('discount_days', '10'))
    return price, percent, days

def buy_discount_subscription(user_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    
    price, _, days = get_discount_settings()
    
    cursor.execute("SELECT balance FROM users WHERE user_id = %s", (user_id,))
    res = cursor.fetchone()
    balance = res[0] if res and res[0] is not None else 0
    
    if balance < price:
        cursor.close()
        conn.close()
        return False, "not_enough_money"
        
    cursor.execute('''
        UPDATE users 
        SET balance = balance - %s,
            discount_expiry = NOW() + INTERVAL '%s days'
        WHERE user_id = %s
    ''', (price, days, user_id))
    
    conn.commit()
    cursor.close()
    conn.close()
    return True, "success"

def get_notify_status(user_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT notify_enabled FROM users WHERE user_id = %s", (user_id,))
    res = cursor.fetchone()
    cursor.close()
    conn.close()
    return res[0] if res and res[0] is not None else True

def toggle_notify_status(user_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET notify_enabled = NOT notify_enabled WHERE user_id = %s RETURNING notify_enabled", (user_id,))
    new_status = cursor.fetchone()[0]
    conn.commit()
    cursor.close()
    conn.close()
    return new_status

def get_payment_methods():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, card_number, photo_url, is_auto FROM payment_methods")
    methods = cursor.fetchall()
    cursor.close()
    conn.close()
    return methods

def add_payment_method(name: str, card_number: str, photo_url: str, is_auto: bool):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO payment_methods (name, card_number, photo_url, is_auto)
        VALUES (%s, %s, %s, %s)
    ''', (name, card_number, photo_url, is_auto))
    conn.commit()
    cursor.close()
    conn.close()

def get_payment_method_by_id(pm_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, card_number, photo_url, is_auto FROM payment_methods WHERE id = %s", (pm_id,))
    method = cursor.fetchone()
    cursor.close()
    conn.close()
    return method

def create_transaction(user_id: int, amount: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO transactions (user_id, amount) VALUES (%s, %s) RETURNING id", (user_id, amount))
    tx_id = cursor.fetchone()[0]
    conn.commit()
    cursor.close()
    conn.close()
    return tx_id

def cancel_transaction(tx_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE transactions SET status = 'cancelled' WHERE id = %s", (tx_id,))
    conn.commit()
    cursor.close()
    conn.close()

# --- BUYURTMALAR BAZA FUNKSIYALARI ---

def get_user_orders(user_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT category, service_name, smm_order_id, phone_number, sms_code, status 
        FROM orders 
        WHERE user_id = %s 
        ORDER BY id DESC
    ''', (user_id,))
    orders = cursor.fetchall()
    cursor.close()
    conn.close()
    return orders

def add_smm_order(user_id: int, service_name: str, smm_order_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO orders (user_id, category, service_name, smm_order_id, status)
        VALUES (%s, 'smm', %s, %s, 'bajarilmoqda')
    ''', (user_id, service_name, smm_order_id))
    conn.commit()
    cursor.close()
    conn.close()

# --- API BAZA FUNKSIYALARI ---

def get_or_create_api_key(user_id: int) -> str:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT api_key FROM users WHERE user_id = %s", (user_id,))
    res = cursor.fetchone()
    
    if res and res[0]:
        key = res[0]
    else:
        key = secrets.token_hex(16)
        cursor.execute("UPDATE users SET api_key = %s WHERE user_id = %s", (key, user_id))
        conn.commit()
        
    cursor.close()
    conn.close()
    return key

def regenerate_api_key(user_id: int) -> str:
    conn = get_connection()
    cursor = conn.cursor()
    new_key = secrets.token_hex(16)
    cursor.execute("UPDATE users SET api_key = %s WHERE user_id = %s", (new_key, user_id))
    conn.commit()
    cursor.close()
    conn.close()
    return new_key

def get_user_by_api_key(api_key: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT user_id, balance FROM users WHERE api_key = %s", (api_key,))
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    return user
