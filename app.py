import os
import json
import uuid
import string
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import random
import re
from utils import (
    validate_phone, generate_payment_phone,
    calculate_daily_income, update_order_progress,
    calculate_team_commission, hide_phone_digits
)

app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "fallback_secret_key_for_development")

# Add template filters
@app.template_filter('iso_to_datetime')
def iso_to_datetime(value):
    if value:
        return datetime.fromisoformat(value)
    return None

@app.template_filter('iso_to_date')
def iso_to_date(value):
    if value:
        return datetime.fromisoformat(value).strftime('%Y-%m-%d')
    return None

@app.template_global()
def now():
    return datetime.now()

# File paths for JSON storage
USERS_FILE = 'users.json'
TRANSACTIONS_FILE = 'transactions.json'
USED_CODES_FILE = 'used_codes.json'
GIFT_CODES_FILE = 'gift_codes.json'

# Admin password hash for 302591
ADMIN_PASSWORD_HASH = generate_password_hash("302591")

# Products configuration
PRODUCTS = [
    {
        'id': 1,
        'name': 'VIP 1',
        'price': 300,
        'duration': 10,
        'daily_income': 60,
        'total_return': 600,
        'vip_requirement': 0,
        'description': 'باقة المبتدئين - استثمار آمن ومربح'
    },
    {
        'id': 2,
        'name': 'VIP 2',
        'price': 600,
        'duration': 20,
        'daily_income': 90,
        'total_return': 1800,
        'vip_requirement': 1,
        'description': 'باقة متقدمة لعوائد أكبر'
    },
    {
        'id': 3,
        'name': 'VIP 3',
        'price': 1200,
        'duration': 30,
        'daily_income': 120,
        'total_return': 3600,
        'vip_requirement': 2,
        'description': 'باقة احترافية للمستثمرين الجادين'
    },
    {
        'id': 4,
        'name': 'VIP 4',
        'price': 2000,
        'duration': 35,
        'daily_income': 200,
        'total_return': 7000,
        'vip_requirement': 3,
        'description': 'باقة الخبراء - عوائد استثنائية'
    }
]

def load_json_file(filename):
    """Load JSON file, return empty dict if file doesn't exist"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def save_json_file(filename, data):
    """Save data to JSON file"""
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def get_current_user():
    """Get current logged-in user"""
    if 'user_phone' in session:
        users = load_json_file(USERS_FILE)
        user = users.get(session['user_phone'])
        if user and not user.get('blocked', False):
            return user
    return None

def is_admin():
    """Check if current session is admin"""
    return session.get('is_admin', False)

def add_transaction(user_phone, trans_type, amount, details=None, status='completed'):
    """Add transaction to the system"""
    transactions = load_json_file(TRANSACTIONS_FILE)
    
    transaction = {
        'id': str(uuid.uuid4()),
        'user_phone': user_phone,
        'type': trans_type,
        'amount': amount,
        'status': status,
        'details': details or {},
        'created_at': datetime.now().isoformat()
    }
    
    transactions[transaction['id']] = transaction
    save_json_file(TRANSACTIONS_FILE, transactions)
    return transaction

def generate_invite_code():
    """Generate random alphanumeric invite code"""
    length = 8
    characters = string.ascii_uppercase + string.digits
    return ''.join(random.choice(characters) for _ in range(length))

def calculate_vip_level(total_investment):
    """Calculate VIP level based on total investment"""
    if total_investment >= 2000:
        return 3
    elif total_investment >= 900:
        return 2
    elif total_investment >= 300:
        return 1
    else:
        return 0

def process_team_commissions(user_phone, amount):
    """Process commissions for team members when they buy products or make deposits"""
    users = load_json_file(USERS_FILE)
    user = users.get(user_phone)
    
    if not user or not user.get('invited_by'):
        return
    
    # Find level 1 user by invite code
    level1_user_phone = None
    for phone, user_data in users.items():
        if user_data.get('invite_code') == user.get('invited_by'):
            level1_user_phone = phone
            break
    
    if level1_user_phone and level1_user_phone in users:
        # Level 1 commission (15%)
        commission1 = amount * 0.15
        users[level1_user_phone]['balance'] += commission1
        add_transaction(level1_user_phone, 'commission', commission1, {
            'level': 1,
            'from_user': user_phone,
            'original_amount': amount,
            'commission_rate': '15%',
            'description': f'عمولة مستوى أول من {hide_phone_digits(user_phone)}'
        })
        
        # Find level 2 user
        level1_invited_by = users[level1_user_phone].get('invited_by')
        if level1_invited_by:
            level2_user_phone = None
            for phone, user_data in users.items():
                if user_data.get('invite_code') == level1_invited_by:
                    level2_user_phone = phone
                    break
            
            if level2_user_phone and level2_user_phone in users:
                # Level 2 commission (8%)
                commission2 = amount * 0.08
                users[level2_user_phone]['balance'] += commission2
                add_transaction(level2_user_phone, 'commission', commission2, {
                    'level': 2,
                    'from_user': user_phone,
                    'original_amount': amount,
                    'commission_rate': '8%',
                    'description': f'عمولة مستوى ثاني من {hide_phone_digits(user_phone)}'
                })
                
                # Find level 3 user
                level2_invited_by = users[level2_user_phone].get('invited_by')
                if level2_invited_by:
                    level3_user_phone = None
                    for phone, user_data in users.items():
                        if user_data.get('invite_code') == level2_invited_by:
                            level3_user_phone = phone
                            break
                    
                    if level3_user_phone and level3_user_phone in users:
                        # Level 3 commission (1%)
                        commission3 = amount * 0.01
                        users[level3_user_phone]['balance'] += commission3
                        add_transaction(level3_user_phone, 'commission', commission3, {
                            'level': 3,
                            'from_user': user_phone,
                            'original_amount': amount,
                            'commission_rate': '1%',
                            'description': f'عمولة مستوى ثالث من {hide_phone_digits(user_phone)}'
                        })
    
    save_json_file(USERS_FILE, users)

@app.route('/')
def index():
    user = get_current_user()
    if user:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        phone = request.form.get('phone', '').strip()
        password = request.form.get('password', '')
        
        if not validate_phone(phone):
            flash('رقم الهاتف غير صحيح', 'error')
            return render_template('login.html')
        
        users = load_json_file(USERS_FILE)
        user = users.get(phone)
        
        if not user:
            flash('رقم الهاتف غير مسجل', 'error')
            return render_template('login.html')
        
        if user.get('blocked', False):
            flash('تم حظر حسابك. يرجى التواصل مع الإدارة', 'error')
            return render_template('login.html')
        
        if check_password_hash(user['password_hash'], password):
            session['user_phone'] = phone
            flash('تم تسجيل الدخول بنجاح', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('كلمة المرور خاطئة', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    # Get referral code from URL parameter
    ref_code = request.args.get('ref', '').strip()
    
    if request.method == 'POST':
        phone = request.form.get('phone', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        invite_code = request.form.get('invite_code', '').strip()
        
        # Use referral code from URL if form field is empty
        if not invite_code and ref_code:
            invite_code = ref_code
        
        # Validation
        if not validate_phone(phone):
            flash('رقم الهاتف غير صحيح', 'error')
            return render_template('register.html', ref_code=ref_code)
        
        if len(password) < 6:
            flash('كلمة المرور يجب أن تكون 6 أحرف على الأقل', 'error')
            return render_template('register.html', ref_code=ref_code)
        
        if password != confirm_password:
            flash('كلمة المرور غير متطابقة', 'error')
            return render_template('register.html', ref_code=ref_code)
        
        users = load_json_file(USERS_FILE)
        
        if phone in users:
            flash('رقم الهاتف مسجل بالفعل', 'error')
            return render_template('register.html', ref_code=ref_code)
        
        # Validate invite code if provided
        invited_by = None
        if invite_code:
            invite_user = None
            for user_phone, user_data in users.items():
                if user_data.get('invite_code') == invite_code:
                    invite_user = user_phone
                    break
            
            if not invite_user:
                flash('رمز الدعوة غير صحيح', 'error')
                return render_template('register.html', ref_code=ref_code)
            invited_by = invite_user
        
        # Generate unique invite code for new user
        new_invite_code = generate_invite_code()
        while any(user.get('invite_code') == new_invite_code for user in users.values()):
            new_invite_code = generate_invite_code()
        
        # Create user
        new_user = {
            'phone': phone,
            'user_id': str(uuid.uuid4()),
            'password_hash': generate_password_hash(password),
            'balance': 100.0,  # Welcome bonus
            'investment_balance': 0.0,
            'total_investment': 0.0,
            'vip_level': 0,
            'invite_code': new_invite_code,
            'invited_by': invited_by,
            'team_members': [],
            'orders': [],
            'bank_info': {},
            'created_at': datetime.now().isoformat(),
            'last_daily_checkin': None,
            'daily_checkin_count': 0,
            'blocked': False,
            'show_welcome': True
        }
        
        users[phone] = new_user
        
        # Add to inviter's team if invited
        if invited_by:
            users[invited_by]['team_members'].append({
                'phone': phone,
                'joined_at': datetime.now().isoformat()
            })
        
        save_json_file(USERS_FILE, users)
        
        # Add welcome transaction
        add_transaction(phone, 'welcome_bonus', 100.0, {'description': 'مكافأة الترحيب'})
        
        flash('تم إنشاء الحساب بنجاح! يمكنك الآن تسجيل الدخول', 'success')
        return redirect(url_for('login') + '?welcome=true')
    
    return render_template('register.html', ref_code=ref_code)

@app.route('/logout')
def logout():
    session.clear()
    flash('تم تسجيل الخروج', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    
    # Update order progress
    if user['orders']:
        user['orders'] = update_order_progress(user['orders'])
        users = load_json_file(USERS_FILE)
        users[user['phone']] = user
        save_json_file(USERS_FILE, users)
    
    # Calculate daily income
    daily_income = calculate_daily_income(user['orders'])
    
    # Calculate total team members
    total_team_members = len(user.get('team_members', []))
    
    # Generate random masked phone numbers for live transactions
    import hashlib
    current_time = datetime.now().strftime('%Y-%m-%d-%H-%M')
    seed = hashlib.md5(current_time.encode()).hexdigest()
    random.seed(seed)
    
    # Generate realistic masked phone numbers
    prefixes = ['01278', '01085', '01122', '01095', '01012']
    random_draw_numbers = []
    for i in range(3):
        prefix = random.choice(prefixes)
        last_digits = random.randint(100, 999)
        masked_phone = f"{prefix}{random.randint(100, 999)}×××"
        random_draw_numbers.append(masked_phone)
    
    return render_template('dashboard.html', 
                         user=user, 
                         daily_income=daily_income,
                         total_team_members=total_team_members,
                         random_draw_numbers=random_draw_numbers)

@app.route('/daily_checkin', methods=['POST'])
def daily_checkin():
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    
    # Check if already checked in within last 24 hours
    if user.get('last_daily_checkin'):
        last_checkin = datetime.fromisoformat(user['last_daily_checkin'])
        now = datetime.now()
        time_diff = now - last_checkin
        
        if time_diff.total_seconds() < 24 * 3600:  # Less than 24 hours
            remaining_hours = 24 - (time_diff.total_seconds() / 3600)
            flash(f'يمكنك الحصول على التسجيل اليومي مرة أخرى بعد {remaining_hours:.1f} ساعة', 'error')
            return redirect(url_for('dashboard'))
    
    # Fixed bonus amount of 5 EGP
    bonus = 5.0
    
    users = load_json_file(USERS_FILE)
    users[user['phone']]['balance'] += bonus
    users[user['phone']]['last_daily_checkin'] = datetime.now().isoformat()
    users[user['phone']]['daily_checkin_count'] = users[user['phone']].get('daily_checkin_count', 0) + 1
    save_json_file(USERS_FILE, users)
    
    add_transaction(user['phone'], 'daily_checkin', bonus, {
        'description': 'مكافأة الدخول اليومي - 5 جنيه',
        'checkin_count': users[user['phone']]['daily_checkin_count']
    })
    
    flash(f'تم إضافة 5 جنيه كمكافأة تسجيل يومي! العدد الإجمالي: {users[user["phone"]]["daily_checkin_count"]}', 'success')
    return redirect(url_for('dashboard'))

@app.route('/dismiss_welcome', methods=['POST'])
def dismiss_welcome():
    user = get_current_user()
    if not user:
        return jsonify({'error': 'غير مسموح'}), 403
    
    users = load_json_file(USERS_FILE)
    users[user['phone']]['show_welcome'] = False
    save_json_file(USERS_FILE, users)
    
    return jsonify({'success': True})

@app.route('/products')
def products():
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    
    return render_template('products.html', user=user, products=PRODUCTS)

@app.route('/buy_product/<int:product_id>')
def buy_product(product_id):
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    
    # Find product
    product = next((p for p in PRODUCTS if p['id'] == product_id), None)
    if not product:
        flash('المنتج غير موجود', 'error')
        return redirect(url_for('products'))
    
    # Check VIP requirement
    if user['vip_level'] < product['vip_requirement']:
        flash(f'تحتاج إلى مستوى VIP {product["vip_requirement"]} لشراء هذا المنتج', 'error')
        return redirect(url_for('products'))
    
    # Check balance
    if user['balance'] < product['price']:
        flash('رصيدك غير كافي لشراء هذا المنتج', 'error')
        return redirect(url_for('products'))
    
    # Create order
    order = {
        'id': str(uuid.uuid4()),
        'product_id': product_id,
        'product_name': product['name'],
        'price': product['price'],
        'daily_income': product['daily_income'],
        'duration': product['duration'],
        'status': 'countdown',
        'created_at': datetime.now().isoformat(),
        'countdown_end': (datetime.now() + timedelta(hours=24)).isoformat(),
        'days_passed': 0,
        'remaining_days': product['duration'],
        'last_income_date': None
    }
    
    # Update user
    users = load_json_file(USERS_FILE)
    users[user['phone']]['balance'] -= product['price']
    users[user['phone']]['investment_balance'] += product['price']
    users[user['phone']]['total_investment'] += product['price']
    users[user['phone']]['orders'].append(order)
    
    # Update VIP level
    users[user['phone']]['vip_level'] = calculate_vip_level(users[user['phone']]['total_investment'])
    
    save_json_file(USERS_FILE, users)
    
    # Add transaction
    add_transaction(user['phone'], 'product_purchase', product['price'], {
        'product_id': product_id,
        'product_name': product['name'],
        'order_id': order['id']
    })
    
    # Process team commissions when buying product
    process_team_commissions(user['phone'], product['price'])
    
    flash(f'تم شراء {product["name"]} بنجاح! سيبدأ الاستثمار خلال 24 ساعة', 'success')
    return redirect(url_for('my_orders'))

@app.route('/start_investment/<order_id>', methods=['POST'])
def start_investment(order_id):
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    
    # Find order
    order = next((o for o in user['orders'] if o['id'] == order_id), None)
    if not order:
        flash('الطلب غير موجود', 'error')
        return redirect(url_for('my_orders'))
    
    if order['status'] != 'ready':
        flash('الطلب غير جاهز للبدء', 'error')
        return redirect(url_for('my_orders'))
    
    # Start investment
    users = load_json_file(USERS_FILE)
    for i, o in enumerate(users[user['phone']]['orders']):
        if o['id'] == order_id:
            users[user['phone']]['orders'][i]['status'] = 'active'
            users[user['phone']]['orders'][i]['start_date'] = datetime.now().isoformat()
            break
    
    save_json_file(USERS_FILE, users)
    
    flash('تم بدء الاستثمار بنجاح!', 'success')
    return redirect(url_for('my_orders'))

@app.route('/collect_daily_income/<order_id>', methods=['POST'])
def collect_daily_income(order_id):
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    
    # Find order
    order = next((o for o in user['orders'] if o['id'] == order_id), None)
    if not order:
        flash('الطلب غير موجود', 'error')
        return redirect(url_for('my_orders'))
    
    if order['status'] != 'active':
        flash('الاستثمار غير نشط', 'error')
        return redirect(url_for('my_orders'))
    
    # Check if already collected today
    if order.get('last_income_date'):
        last_income = datetime.fromisoformat(order['last_income_date']).date()
        today = datetime.now().date()
        if last_income >= today:
            flash('تم استلام الدخل اليومي اليوم بالفعل', 'error')
            return redirect(url_for('my_orders'))
    
    # Collect daily income
    users = load_json_file(USERS_FILE)
    for i, o in enumerate(users[user['phone']]['orders']):
        if o['id'] == order_id:
            users[user['phone']]['orders'][i]['days_passed'] += 1
            users[user['phone']]['orders'][i]['remaining_days'] -= 1
            users[user['phone']]['orders'][i]['last_income_date'] = datetime.now().isoformat()
            
            # Check if completed
            if users[user['phone']]['orders'][i]['remaining_days'] <= 0:
                users[user['phone']]['orders'][i]['status'] = 'completed'
                users[user['phone']]['orders'][i]['remaining_days'] = 0
            
            break
    
    users[user['phone']]['balance'] += order['daily_income']
    save_json_file(USERS_FILE, users)
    
    # Add transaction
    add_transaction(user['phone'], 'daily_income', order['daily_income'], {
        'order_id': order_id,
        'product_name': order['product_name'],
        'day': order['days_passed'] + 1
    })
    
    remaining = max(0, order['remaining_days'] - 1)
    if remaining > 0:
        flash(f'تم استلام {order["daily_income"]} جنيه! متبقي {remaining} يوم', 'success')
    else:
        flash(f'تم استلام {order["daily_income"]} جنيه! اكتمل الاستثمار', 'success')
    
    return redirect(url_for('my_orders'))

@app.route('/my_orders')
def my_orders():
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    
    # Update order progress
    if user['orders']:
        user['orders'] = update_order_progress(user['orders'])
        users = load_json_file(USERS_FILE)
        users[user['phone']] = user
        save_json_file(USERS_FILE, users)
    
    return render_template('my_orders.html', user=user)

@app.route('/deposit', methods=['GET', 'POST'])
def deposit():
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        amount = request.form.get('amount')
        wallet_type = request.form.get('wallet_type')
        wallet_owner = request.form.get('wallet_owner', '').strip()
        wallet_number = request.form.get('wallet_number', '').strip()
        
        if not amount or not wallet_type:
            flash('يرجى اختيار المبلغ ونوع المحفظة', 'error')
            return render_template('deposit.html', user=user)
        
        if not wallet_owner or not wallet_number:
            flash('يرجى إدخال جميع بيانات المحفظة', 'error')
            return render_template('deposit.html', user=user)
        
        try:
            amount = float(amount)
            if amount not in [300, 600, 900, 1200, 1500, 2000]:
                flash('يرجى اختيار مبلغ صحيح', 'error')
                return render_template('deposit.html', user=user)
        except ValueError:
            flash('المبلغ غير صحيح', 'error')
            return render_template('deposit.html', user=user)
        
        # Store deposit info in session
        session['deposit_info'] = {
            'amount': amount,
            'wallet_type': wallet_type,
            'wallet_owner': wallet_owner,
            'wallet_number': wallet_number,
            'created_at': datetime.now().isoformat()
        }
        
        return redirect(url_for('deposit_details'))
    
    return render_template('deposit.html', user=user)

@app.route('/deposit_details', methods=['GET', 'POST'])
def deposit_details():
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    
    deposit_info = session.get('deposit_info')
    if not deposit_info:
        return redirect(url_for('deposit'))
    
    if request.method == 'POST':
        # Handle receipt upload (for now we'll just simulate it)
        receipt_file = request.files.get('receipt')
        
        if not receipt_file or receipt_file.filename == '':
            flash('يرجى رفع إيصال التحويل', 'error')
            return render_template('deposit_confirm.html', 
                                 user=user, 
                                 deposit_info=deposit_info,
                                 payment_phone=generate_payment_phone())
        
        # Create transaction
        transaction = add_transaction(user['phone'], 'deposit', deposit_info['amount'], {
            'wallet_type': deposit_info['wallet_type'],
            'wallet_owner': deposit_info['wallet_owner'],
            'wallet_number': deposit_info['wallet_number'],
            'payment_phone': generate_payment_phone(),
            'receipt_uploaded': True
        }, status='pending')
        
        # Process team commissions for deposit
        process_team_commissions(user['phone'], deposit_info['amount'])
        
        # Clear session
        session.pop('deposit_info', None)
        
        # Show success message in center of screen
        flash('تم قبول الطلب بنجاح! انتظر من 5 إلى 15 دقيقة وسيتم إضافة المبلغ لحسابك تلقائياً', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('deposit_confirm.html', 
                         user=user, 
                         deposit_info=deposit_info,
                         payment_phone=generate_payment_phone())

@app.route('/withdraw', methods=['GET', 'POST'])
def withdraw():
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        amount = request.form.get('amount')
        bank_id = request.form.get('bank_id')
        
        if not amount or not bank_id:
            flash('يرجى إدخال جميع البيانات', 'error')
            return render_template('withdraw.html', user=user)
        
        try:
            amount = float(amount)
            if amount <= 0:
                flash('المبلغ يجب أن يكون أكبر من صفر', 'error')
                return render_template('withdraw.html', user=user)
        except ValueError:
            flash('المبلغ غير صحيح', 'error')
            return render_template('withdraw.html', user=user)
        
        # Find bank info
        bank_info = user.get('bank_info', {}).get(bank_id)
        if not bank_info:
            flash('بيانات البنك غير موجودة', 'error')
            return render_template('withdraw.html', user=user)
        
        # Calculate fee (10%)
        fee = amount * 0.1
        total_deducted = amount + fee
        
        if user['balance'] < total_deducted:
            flash(f'رصيدك غير كافي. تحتاج {total_deducted:.2f} جنيه (شامل رسوم 10%)', 'error')
            return render_template('withdraw.html', user=user)
        
        # Create transaction
        transaction = add_transaction(user['phone'], 'withdrawal', amount, {
            'bank_info': bank_info,
            'fee': fee,
            'total_deducted': total_deducted
        }, status='pending')
        
        flash(f'تم تقديم طلب السحب بنجاح! المبلغ: {amount} جنيه + رسوم {fee:.2f} جنيه', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('withdraw.html', user=user)

@app.route('/register_bank', methods=['POST'])
def register_bank():
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    
    bank_name = request.form.get('bank_name', '').strip()
    account_number = request.form.get('account_number', '').strip()
    account_holder = request.form.get('account_holder', '').strip()
    
    if not bank_name or not account_number or not account_holder:
        flash('يرجى إدخال جميع بيانات البنك', 'error')
        return redirect(url_for('profile'))
    
    # Save bank info
    users = load_json_file(USERS_FILE)
    if 'bank_info' not in users[user['phone']]:
        users[user['phone']]['bank_info'] = {}
    
    bank_id = str(uuid.uuid4())
    users[user['phone']]['bank_info'][bank_id] = {
        'bank_name': bank_name,
        'account_number': account_number,
        'account_holder': account_holder,
        'created_at': datetime.now().isoformat()
    }
    
    save_json_file(USERS_FILE, users)
    
    flash('تم تسجيل بيانات البنك بنجاح', 'success')
    return redirect(url_for('profile'))

@app.route('/gift_code', methods=['POST'])
def gift_code():
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    
    code = request.form.get('code', '').strip().upper()
    
    if not code:
        flash('يرجى إدخال كود الهدية', 'error')
        return redirect(url_for('dashboard'))
    
    # Check if code exists
    gift_codes = load_json_file(GIFT_CODES_FILE)
    gift_code_data = gift_codes.get(code)
    
    if not gift_code_data:
        flash('كود الهدية غير صحيح', 'error')
        return redirect(url_for('dashboard'))
    
    if not gift_code_data.get('active', True):
        flash('كود الهدية غير متاح', 'error')
        return redirect(url_for('dashboard'))
    
    # Check usage limit
    if gift_code_data.get('usage_count', 0) >= gift_code_data.get('max_uses', 1):
        flash('تم استنفاد استخدامات كود الهدية', 'error')
        return redirect(url_for('dashboard'))
    
    # Check if user already used this code
    used_codes = load_json_file(USED_CODES_FILE)
    user_used_codes = used_codes.get(user['phone'], [])
    
    if code in user_used_codes:
        flash('لقد استخدمت هذا الكود من قبل', 'error')
        return redirect(url_for('dashboard'))
    
    # Redeem code
    amount = gift_code_data['amount']
    
    # Update user balance
    users = load_json_file(USERS_FILE)
    users[user['phone']]['balance'] += amount
    save_json_file(USERS_FILE, users)
    
    # Mark code as used
    if user['phone'] not in used_codes:
        used_codes[user['phone']] = []
    used_codes[user['phone']].append(code)
    save_json_file(USED_CODES_FILE, used_codes)
    
    # Update gift code usage
    gift_codes[code]['usage_count'] = gift_codes[code].get('usage_count', 0) + 1
    save_json_file(GIFT_CODES_FILE, gift_codes)
    
    # Add transaction
    add_transaction(user['phone'], 'gift_code', amount, {
        'code': code,
        'description': gift_code_data.get('description', 'كود هدية')
    })
    
    flash(f'تم استخدام كود الهدية بنجاح! تم إضافة {amount} جنيه إلى رصيدك', 'success')
    return redirect(url_for('dashboard'))

@app.route('/transactions')
def transactions():
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    
    # Get user transactions
    all_transactions = load_json_file(TRANSACTIONS_FILE)
    user_transactions = [t for t in all_transactions.values() if t['user_phone'] == user['phone']]
    user_transactions.sort(key=lambda x: x['created_at'], reverse=True)
    
    return render_template('transactions.html', user=user, transactions=user_transactions)

@app.route('/team')
def team():
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    
    # Get team statistics
    users = load_json_file(USERS_FILE)
    team_stats = calculate_team_commission(user, users)
    
    return render_template('team.html', user=user, team_stats=team_stats)

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        if 'change_password' in request.form:
            current_password = request.form.get('current_password', '')
            new_password = request.form.get('new_password', '')
            confirm_password = request.form.get('confirm_password', '')
            
            if not check_password_hash(user['password_hash'], current_password):
                flash('كلمة المرور الحالية خاطئة', 'error')
                return render_template('profile.html', user=user)
            
            if len(new_password) < 6:
                flash('كلمة المرور الجديدة يجب أن تكون 6 أحرف على الأقل', 'error')
                return render_template('profile.html', user=user)
            
            if new_password != confirm_password:
                flash('كلمة المرور الجديدة غير متطابقة', 'error')
                return render_template('profile.html', user=user)
            
            # Update password
            users = load_json_file(USERS_FILE)
            users[user['phone']]['password_hash'] = generate_password_hash(new_password)
            save_json_file(USERS_FILE, users)
            
            flash('تم تغيير كلمة المرور بنجاح', 'success')
    
    return render_template('profile.html', user=user)

# Admin routes
@app.route('/admin')
def admin_dashboard():
    if not is_admin():
        return redirect(url_for('admin_login'))
    
    # Calculate statistics
    users = load_json_file(USERS_FILE)
    transactions = load_json_file(TRANSACTIONS_FILE)
    
    stats = {
        'total_users': len(users),
        'total_deposits': sum(t['amount'] for t in transactions.values() if t['type'] == 'deposit' and t['status'] == 'completed'),
        'total_withdrawals': sum(t['amount'] for t in transactions.values() if t['type'] == 'withdrawal' and t['status'] == 'completed'),
        'pending_transactions': len([t for t in transactions.values() if t['status'] == 'pending']),
        'blocked_users': len([u for u in users.values() if u.get('blocked', False)])
    }
    
    # Recent activities
    recent_transactions = sorted(transactions.values(), key=lambda x: x['created_at'], reverse=True)[:10]
    recent_activities = []
    for t in recent_transactions:
        activity = {
            'type': t['type'],
            'description': f'{t["user_phone"]} - {t["amount"]} جنيه',
            'created_at': t['created_at'],
            'status': t['status'],
            'status_color': 'success' if t['status'] == 'completed' else 'warning' if t['status'] == 'pending' else 'danger'
        }
        recent_activities.append(activity)
    
    return render_template('admin.html', 
                         login_required=False, 
                         stats=stats, 
                         recent_activities=recent_activities)

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        password = request.form.get('password', '')
        
        if check_password_hash(ADMIN_PASSWORD_HASH, password):
            session['is_admin'] = True
            flash('تم تسجيل دخول الأدمن بنجاح', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('كلمة مرور الأدمن خاطئة', 'error')
    
    return render_template('admin.html', login_required=True)

@app.route('/admin/logout')
def admin_logout():
    session.pop('is_admin', None)
    flash('تم تسجيل خروج الأدمن', 'info')
    return redirect(url_for('admin_login'))

@app.route('/admin/users')
def admin_users():
    if not is_admin():
        return redirect(url_for('admin_login'))
    
    users = load_json_file(USERS_FILE)
    return render_template('admin_users.html', users=users)

@app.route('/admin/user/<phone>/toggle_block', methods=['POST'])
def admin_toggle_user_block(phone):
    if not is_admin():
        return redirect(url_for('admin_login'))
    
    users = load_json_file(USERS_FILE)
    if phone in users:
        users[phone]['blocked'] = not users[phone].get('blocked', False)
        save_json_file(USERS_FILE, users)
        
        status = 'حظر' if users[phone]['blocked'] else 'إلغاء حظر'
        flash(f'تم {status} المستخدم {phone}', 'success')
    
    return redirect(url_for('admin_users'))

@app.route('/admin/user/<phone>/update_balance', methods=['POST'])
def admin_update_user_balance(phone):
    if not is_admin():
        return redirect(url_for('admin_login'))
    
    try:
        amount = float(request.form.get('amount', 0))
        action = request.form.get('action', 'add')
        
        users = load_json_file(USERS_FILE)
        if phone in users:
            if action == 'add':
                users[phone]['balance'] += amount
                add_transaction(phone, 'admin_bonus', amount, {'description': 'إضافة رصيد من الأدمن'})
            else:
                users[phone]['balance'] = amount
                add_transaction(phone, 'admin_adjustment', amount, {'description': 'تعديل رصيد من الأدمن'})
            
            save_json_file(USERS_FILE, users)
            flash(f'تم تحديث رصيد المستخدم {phone}', 'success')
    except ValueError:
        flash('المبلغ غير صحيح', 'error')
    
    return redirect(url_for('admin_users'))

@app.route('/admin/transactions')
def admin_transactions():
    if not is_admin():
        return redirect(url_for('admin_login'))
    
    transactions = load_json_file(TRANSACTIONS_FILE)
    transactions_list = sorted(transactions.values(), key=lambda x: x['created_at'], reverse=True)
    
    return render_template('admin_transactions.html', transactions=transactions_list)

@app.route('/admin/transaction/<transaction_id>/<action>', methods=['POST'])
def admin_transaction_action(transaction_id, action):
    if not is_admin():
        return redirect(url_for('admin_login'))
    
    if action not in ['approve', 'reject']:
        flash('إجراء غير صحيح', 'error')
        return redirect(url_for('admin_transactions'))
    
    transactions = load_json_file(TRANSACTIONS_FILE)
    transaction = transactions.get(transaction_id)
    
    if not transaction or transaction['status'] != 'pending':
        flash('المعاملة غير موجودة أو تم معالجتها بالفعل', 'error')
        return redirect(url_for('admin_transactions'))
    
    users = load_json_file(USERS_FILE)
    user_phone = transaction['user_phone']
    
    if action == 'approve':
        if transaction['type'] == 'deposit':
            users[user_phone]['balance'] += transaction['amount']
            transaction['status'] = 'completed'
            flash(f'تم قبول إيداع {transaction["amount"]} جنيه للمستخدم {user_phone}', 'success')
        
        elif transaction['type'] == 'withdrawal':
            total_deducted = transaction['details']['total_deducted']
            if users[user_phone]['balance'] >= total_deducted:
                users[user_phone]['balance'] -= total_deducted
                transaction['status'] = 'completed'
                flash(f'تم قبول سحب {transaction["amount"]} جنيه للمستخدم {user_phone}', 'success')
            else:
                flash('رصيد المستخدم غير كافي', 'error')
                return redirect(url_for('admin_transactions'))
    
    else:  # reject
        transaction['status'] = 'rejected'
        flash(f'تم رفض معاملة {transaction["type"]} للمستخدم {user_phone}', 'info')
    
    save_json_file(TRANSACTIONS_FILE, transactions)
    save_json_file(USERS_FILE, users)
    
    return redirect(url_for('admin_transactions'))

@app.route('/admin/gift_codes')
def admin_gift_codes():
    if not is_admin():
        return redirect(url_for('admin_login'))
    
    gift_codes = load_json_file(GIFT_CODES_FILE)
    return render_template('admin_gift_codes.html', gift_codes=gift_codes)

@app.route('/admin/create_gift_code', methods=['POST'])
def admin_create_gift_code():
    if not is_admin():
        return redirect(url_for('admin_login'))
    
    try:
        amount = float(request.form.get('amount', 0))
        max_uses = int(request.form.get('max_uses', 1))
        description = request.form.get('description', '').strip()
        
        if amount <= 0 or max_uses <= 0:
            flash('البيانات غير صحيحة', 'error')
            return redirect(url_for('admin_gift_codes'))
        
        # Generate unique code
        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        gift_codes = load_json_file(GIFT_CODES_FILE)
        
        while code in gift_codes:
            code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        
        gift_codes[code] = {
            'amount': amount,
            'max_uses': max_uses,
            'usage_count': 0,
            'description': description,
            'active': True,
            'created_at': datetime.now().isoformat()
        }
        
        save_json_file(GIFT_CODES_FILE, gift_codes)
        flash(f'تم إنشاء كود الهدية {code} بنجاح', 'success')
        
    except ValueError:
        flash('البيانات غير صحيحة', 'error')
    
    return redirect(url_for('admin_gift_codes'))

@app.route('/admin/gift_code/<code>/toggle', methods=['POST'])
def admin_toggle_gift_code(code):
    if not is_admin():
        return redirect(url_for('admin_login'))
    
    gift_codes = load_json_file(GIFT_CODES_FILE)
    if code in gift_codes:
        gift_codes[code]['active'] = not gift_codes[code].get('active', True)
        save_json_file(GIFT_CODES_FILE, gift_codes)
        
        status = 'تفعيل' if gift_codes[code]['active'] else 'إيقاف'
        flash(f'تم {status} كود الهدية {code}', 'success')
    
    return redirect(url_for('admin_gift_codes'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
