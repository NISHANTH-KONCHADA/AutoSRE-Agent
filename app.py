import json
import logging
import traceback
from datetime import datetime
from flask import Flask, request, jsonify, session, redirect, url_for

app = Flask(__name__)
app.secret_key = 'your_secret_key_for_testing' # Flask requires a secret key for session management, even if mock_session is used directly.

# Setup logging
logging.basicConfig(level=logging.INFO)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>E-commerce App</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 0; padding: 0; background-color: #f4f4f4; color: #333; }
        .container { width: 80%; margin: auto; overflow: hidden; }
        header { background: #333; color: #fff; padding-top: 20px; min-height: 70px; border-bottom: #77aaff 3px solid; }
        header a { color: #fff; text-decoration: none; text-transform: uppercase; font-size: 16px; }
        header ul { padding: 0; list-style: none; }
        header li { display: inline; padding: 0 20px 0 20px; }
        header #branding { float: left; }
        header #branding h1 { margin: 0; }
        header nav { float: right; margin-top: 10px; }
        .main-content { padding: 20px; background: #fff; margin-top: 20px; border-radius: 8px; box-shadow: 0 0 10px rgba(0,0,0,0.1); }
        .product-card { border: 1px solid #ddd; padding: 15px; margin-bottom: 10px; background: #fafafa; border-radius: 5px; display: flex; justify-content: space-between; align-items: center; }
        .product-card h3 { margin-top: 0; }
        .product-card .price { font-weight: bold; color: #007bff; }
        .button { background: #007bff; color: #fff; padding: 8px 15px; border: none; cursor: pointer; border-radius: 5px; text-decoration: none; }
        .button:hover { background: #0056b3; }
        .cart-summary { margin-top: 20px; padding: 15px; border: 1px solid #eee; background: #f9f9f9; border-radius: 5px; }
        .cart-item { display: flex; justify-content: space-between; padding: 5px 0; border-bottom: 1px dotted #eee; }
        .cart-item:last-child { border-bottom: none; }
        .error-message { color: red; font-weight: bold; }
    </style>
</head>
<body>
    <header>
        <div class="container">
            <div id="branding">
                <h1><span class="highlight">My</span>Shop</h1>
            </div>
            <nav>
                <ul>
                    <li><a href="/">Home</a></li>
                    <li><a href="/cart">Cart</a></li>
                    <li><a href="/checkout">Checkout</a></li>
                </ul>
            </nav>
        </div>
    </header>
    <div class="container main-content">
        <!-- Content will be injected here by the Python app -->
        {content}
    </div>
</body>
</html>
"""

mock_products = {
    "1": {"name": "Laptop", "price": 1200},
    "2": {"name": "Mouse", "price": 25},
    "3": {"name": "Keyboard", "price": 75},
}

# This `mock_session` is used in the traceback, so we must maintain its presence
# and its use in place of a real Flask `session` object.
mock_session = {} # Global mock for cart items, likely for simplified problem context

@app.route('/')
def home():
    products_html = ""
    for prod_id, product in mock_products.items():
        products_html += f"""
        <div class="product-card">
            <h3>{product['name']}</h3>
            <span class="price">${product['price']:.2f}</span>
            <form action="/add_to_cart" method="post" style="display:inline;">
                <input type="hidden" name="product_id" value="{prod_id}">
                <button type="submit" class="button">Add to Cart</button>
            </form>
        </div>
        """
    return HTML_TEMPLATE.format(content=f"<h2>Welcome to MyShop</h2>{products_html}")

@app.route('/add_to_cart', methods=['POST'])
def add_to_cart():
    product_id = request.form.get('product_id')
    if product_id and product_id in mock_products:
        # Initialize 'cart_items' if it doesn't exist in mock_session
        if 'cart_items' not in mock_session:
            mock_session['cart_items'] = []
        
        product = mock_products[product_id]
        mock_session['cart_items'].append({
            'id': product_id,
            'name': product['name'],
            'price': product['price'],
            'quantity': 1 # For simplicity, always add 1
        })
    return redirect(url_for('home'))

@app.route('/cart')
def cart():
    # Safely get cart_items, defaulting to an empty list
    cart_items = mock_session.get('cart_items', [])
    
    if not cart_items:
        content = "<p>Your cart is empty.</p>"
    else:
        cart_summary_html = "<h2>Your Shopping Cart</h2>"
        total_price = 0
        for item in cart_items:
            # Ensure quantity exists or default to 1
            quantity = item.get('quantity', 1)
            cart_summary_html += f"""
            <div class="cart-item">
                <span>{item['name']} x {quantity}</span>
                <span>${item['price'] * quantity:.2f}</span>
            </div>
            """
            total_price += item['price'] * quantity
        cart_summary_html += f"""
        <div class="cart-summary">
            <h3>Total: ${total_price:.2f}</h3>
            <p><a href="/checkout" class="button">Proceed to Checkout</a></p>
        </div>
        """
        content = cart_summary_html
    return HTML_TEMPLATE.format(content=content)

@app.route('/checkout')
def checkout():
    # FIX APPLIED HERE: Use .get() with a default empty list to prevent KeyError
    items = mock_session.get('cart_items', [])
    
    if not items:
        content = "<p>Your cart is empty. Nothing to checkout.</p>"
    else:
        # Ensure quantity exists or default to 1 for sum calculation
        total = sum(item['price'] * item.get('quantity', 1) for item in items)
        content = f"""
        <h2>Checkout Summary</h2>
        <p>Total items: {len(items)}</p>
        <p>Total amount: ${total:.2f}</p>
        <p>Thank you for your purchase! (This is a mock checkout)</p>
        <p><a href="/" class="button">Continue Shopping</a></p>
        """
        # In a real application, you might clear the cart here:
        # mock_session.pop('cart_items', None)
    return HTML_TEMPLATE.format(content=content)

@app.errorhandler(Exception)
def handle_exception(e):
    # Log the error
    app.logger.error(f"An unhandled exception occurred: {e}")
    app.logger.error(traceback.format_exc())

    # Generate a unique error report ID or timestamp
    # Using a simpler hash and timestamp combination for error_id
    error_id = f"ERR-{hash(str(e))}-{datetime.now().strftime('%Y%m%d%H%M%S')}"

    # Prepare error report data
    error_report = {
        "error_id": error_id,
        "type": e.__class__.__name__,
        "message": str(e),
        "traceback": traceback.format_exc(),
        "path": request.path,
        "method": request.method,
        "headers": dict(request.headers),
        # request.form and request.args might be empty or missing depending on context
        "form": dict(request.form) if request.method == 'POST' else {},
        "args": dict(request.args),
    }

    # Save error report to a JSON file
    report_filename = f"error_report.json"
    try:
        with open(report_filename, 'w') as f:
            json.dump(error_report, f, indent=4)
        app.logger.info(f"Error report saved to {report_filename}")
    except Exception as file_error:
        app.logger.error(f"Failed to save error report: {file_error}")

    # Return a user-friendly error page or message
    error_content = f"""
    <div class="error-message">
        <h2>Oops! Something went wrong.</h2>
        <p>We're sorry for the inconvenience. Our team has been notified.</p>
        <p>Error ID: {error_id}</p>
        <p><a href="/" class="button">Go Home</a></p>
    </div>
    """
    return HTML_TEMPLATE.format(content=error_content), 500

if __name__ == '__main__':
    app.run(debug=True)
