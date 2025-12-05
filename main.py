from flask import Flask, render_template, redirect, url_for, request, session, flash
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-in-production'

# Список замовлень (в реальному проекті - база даних)
ORDERS = []

# Тестові товари
PRODUCTS = [
    {
        'id': 1,
        'name': 'iPhone 15 Pro',
        'price': 45999,
        'category': 'Смартфони',
        'image': 'https://images.unsplash.com/photo-1510557880182-3d4d3cba35a5?w=400',
        'description': 'Новітній флагманський смартфон від Apple з процесором A17 Pro'
    },
    {
        'id': 2,
        'name': 'MacBook Pro 14"',
        'price': 89999,
        'category': 'Ноутбуки',
        'image': 'https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=400',
        'description': 'Потужний ноутбук для професіоналів з чипом M3'
    },
    {
        'id': 3,
        'name': 'AirPods Pro 2',
        'price': 9999,
        'category': 'Навушники',
        'image': 'https://images.unsplash.com/photo-1606841837239-c5a1a4a07af7?w=400',
        'description': 'Бездротові навушники з активним шумозаглушенням'
    },
    {
        'id': 4,
        'name': 'iPad Air',
        'price': 24999,
        'category': 'Планшети',
        'image': 'https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?w=400',
        'description': 'Універсальний планшет для роботи та розваг'
    },
    {
        'id': 5,
        'name': 'Samsung Galaxy S24',
        'price': 35999,
        'category': 'Смартфони',
        'image': 'https://images.unsplash.com/photo-1610945415295-d9bbf067e59c?w=400',
        'description': 'Флагманський смартфон Samsung з AI-функціями'
    },
    {
        'id': 6,
        'name': 'Apple Watch Series 9',
        'price': 16999,
        'category': 'Смарт-годинники',
        'image': 'https://images.unsplash.com/photo-1579586337278-3befd40fd17a?w=400',
        'description': 'Розумний годинник для здоров\'я та фітнесу'
    }
]


# Головна сторінка - каталог
@app.route('/')
def index():
    search = request.args.get('search', '').lower()
    category = request.args.get('category', '')

    # Фільтрація товарів
    filtered_products = PRODUCTS

    if search:
        filtered_products = [p for p in filtered_products
                             if search in p['name'].lower() or search in p['description'].lower()]

    if category:
        filtered_products = [p for p in filtered_products if p['category'] == category]

    # Унікальні категорії
    categories = list(set([p['category'] for p in PRODUCTS]))

    return render_template('index.html',
                           products=filtered_products,
                           categories=categories)


# Сторінка товару
@app.route('/product/<int:product_id>')
def product_detail(product_id):
    product = next((p for p in PRODUCTS if p['id'] == product_id), None)
    if not product:
        flash('Товар не знайдено', 'warning')
        return redirect(url_for('index'))
    return render_template('product_detail.html', product=product)


# Додати в кошик
@app.route('/add_to_cart/<int:product_id>')
def add_to_cart(product_id):
    if 'cart' not in session:
        session['cart'] = []

    # Перевірити чи товар вже в кошику
    cart = session['cart']
    product_in_cart = False

    for item in cart:
        if item['id'] == product_id:
            item['quantity'] += 1
            product_in_cart = True
            break

    if not product_in_cart:
        product = next((p for p in PRODUCTS if p['id'] == product_id), None)
        if product:
            cart.append({
                'id': product['id'],
                'name': product['name'],
                'price': product['price'],
                'image': product['image'],
                'quantity': 1
            })

    session['cart'] = cart
    session.modified = True

    flash(f'Товар додано в кошик!', 'success')
    return redirect(request.referrer or url_for('index'))


# Кошик
@app.route('/cart')
def cart():
    cart_items = session.get('cart', [])
    total = sum(item['price'] * item['quantity'] for item in cart_items)
    return render_template('cart.html', cart_items=cart_items, total=total)


# Оновити кошик
@app.route('/update_cart/<int:product_id>/<action>')
def update_cart(product_id, action):
    cart = session.get('cart', [])

    for item in cart:
        if item['id'] == product_id:
            if action == 'increase':
                item['quantity'] += 1
            elif action == 'decrease':
                item['quantity'] -= 1
                if item['quantity'] <= 0:
                    cart.remove(item)
            elif action == 'remove':
                cart.remove(item)
            break

    session['cart'] = cart
    session.modified = True

    return redirect(url_for('cart'))


# Оформлення замовлення
@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    cart_items = session.get('cart', [])

    if not cart_items:
        flash('Ваш кошик порожній', 'warning')
        return redirect(url_for('index'))

    if request.method == 'POST':
        name = request.form.get('name')
        phone = request.form.get('phone')
        email = request.form.get('email')
        address = request.form.get('address')

        # Створити замовлення
        order = {
            'id': len(ORDERS) + 1,
            'date': datetime.now().strftime('%d.%m.%Y %H:%M'),
            'customer_name': name,
            'customer_phone': phone,
            'customer_email': email,
            'customer_address': address,
            'items': cart_items.copy(),
            'total': sum(item['price'] * item['quantity'] for item in cart_items),
            'status': 'Нове'
        }

        ORDERS.append(order)

        flash(f'Дякуємо, {name}! Ваше замовлення №{order["id"]} прийнято. Ми зв\'яжемося з вами найближчим часом.',
              'success')

        # Очистити кошик
        session['cart'] = []
        session.modified = True

        return redirect(url_for('index'))

    total = sum(item['price'] * item['quantity'] for item in cart_items)
    return render_template('checkout.html', cart_items=cart_items, total=total)


# Адмін - вхід
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        # Перевірка (в реальному проекті використовуйте хешування паролів!)
        if username == 'admin' and password == 'admin123':
            session['admin_logged_in'] = True
            flash('Успішний вхід в адмін-панель!', 'success')
            return redirect(url_for('admin_panel'))
        else:
            flash('Невірний логін або пароль', 'warning')

    return render_template('admin_login.html')


# Адмін - вихід
@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    flash('Ви вийшли з адмін-панелі', 'success')
    return redirect(url_for('index'))


# Адмін панель
@app.route('/admin')
def admin_panel():
    if not session.get('admin_logged_in'):
        flash('Спочатку увійдіть в систему', 'warning')
        return redirect(url_for('admin_login'))

    return render_template('admin_panel.html', products=PRODUCTS, orders=ORDERS)


# Адмін - додати товар
@app.route('/admin/add_product', methods=['GET', 'POST'])
def admin_add_product():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    if request.method == 'POST':
        new_product = {
            'id': max([p['id'] for p in PRODUCTS]) + 1 if PRODUCTS else 1,
            'name': request.form.get('name'),
            'price': int(request.form.get('price')),
            'category': request.form.get('category'),
            'image': request.form.get('image'),
            'description': request.form.get('description')
        }
        PRODUCTS.append(new_product)
        flash('Товар успішно додано!', 'success')
        return redirect(url_for('admin_panel'))

    return render_template('admin_add_product.html')


# Адмін - редагувати товар
@app.route('/admin/edit_product/<int:product_id>', methods=['GET', 'POST'])
def admin_edit_product(product_id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    product = next((p for p in PRODUCTS if p['id'] == product_id), None)
    if not product:
        flash('Товар не знайдено', 'warning')
        return redirect(url_for('admin_panel'))

    if request.method == 'POST':
        product['name'] = request.form.get('name')
        product['price'] = int(request.form.get('price'))
        product['category'] = request.form.get('category')
        product['image'] = request.form.get('image')
        product['description'] = request.form.get('description')
        flash('Товар успішно оновлено!', 'success')
        return redirect(url_for('admin_panel'))

    return render_template('admin_edit_product.html', product=product)


# Адмін - видалити товар
@app.route('/admin/delete_product/<int:product_id>')
def admin_delete_product(product_id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    global PRODUCTS
    PRODUCTS = [p for p in PRODUCTS if p['id'] != product_id]
    flash('Товар видалено!', 'success')
    return redirect(url_for('admin_panel'))


# Адмін - переглянути замовлення
@app.route('/admin/orders')
def admin_orders():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    return render_template('admin_orders.html', orders=ORDERS)


# Адмін - деталі замовлення
@app.route('/admin/order/<int:order_id>')
def admin_order_detail(order_id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    order = next((o for o in ORDERS if o['id'] == order_id), None)
    if not order:
        flash('Замовлення не знайдено', 'warning')
        return redirect(url_for('admin_orders'))

    return render_template('admin_order_detail.html', order=order)


# Адмін - змінити статус замовлення
@app.route('/admin/order/<int:order_id>/status/<status>')
def admin_change_order_status(order_id, status):
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    order = next((o for o in ORDERS if o['id'] == order_id), None)
    if order:
        order['status'] = status
        flash(f'Статус замовлення №{order_id} змінено на "{status}"', 'success')

    return redirect(url_for('admin_order_detail', order_id=order_id))


# Адмін - видалити замовлення
@app.route('/admin/order/<int:order_id>/delete')
def admin_delete_order(order_id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    global ORDERS
    ORDERS = [o for o in ORDERS if o['id'] != order_id]
    flash(f'Замовлення №{order_id} видалено', 'success')
    return redirect(url_for('admin_orders'))


if __name__ == '__main__':
    app.run(debug=True, port=5000)