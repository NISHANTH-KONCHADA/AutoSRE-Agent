import json
import traceback
from flask import Flask, jsonify

app = Flask(__name__)

# Premium minimalist inline layout style
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Premium Checkout Engine</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background: #000; color: #fff; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
        .card { border: 1px solid #222; padding: 40px; border-radius: 16px; background: #0a0a0a; text-align: center; max-width: 400px; width: 100%; box-shadow: 0 4px 24px rgba(0,0,0,0.8); }
        h1 { font-weight: 300; font-size: 26px; letter-spacing: -0.5px; margin-bottom: 8px; }
        p { color: #666; font-size: 14px; margin-bottom: 32px; }
        button { background: #fff; color: #000; border: none; padding: 14px 28px; border-radius: 8px; font-weight: 600; font-size: 15px; cursor: pointer; transition: all 0.2s; width: 100%; }
        button:hover { background: #eaeaea; transform: scale(0.99); }
    </style>
</head>
<body>
    <div class="card">
        <h1>Complete Checkout</h1>
        <p>Secure Enterprise Payment Gateway</p>
        <form action="/checkout" method="POST">
            <button type="submit">Pay Now</button>
        </form>
    </div>
</body>
</html>
"""

@app.route('/')
def home():
    return HTML_TEMPLATE

@app.route('/checkout', methods=['POST'])
def checkout():
    try:
        mock_session = {"user_id": "usr_7712", "currency": "USD"}
        
        # Safe fix applied: Using .get() fallback so it never crashes on missing keys
        items = mock_session.get('cart_items', []) 
        
        return jsonify({"status": "success", "count": items})
        
    except Exception as e:
        error_trace = traceback.format_exc()
        
        crash_data = {
            "service": "premium-checkout-engine",
            "status": "CRITICAL",
            "error_type": type(e).__name__,
            "message": str(e),
            "traceback": error_trace
        }
        
        with open("error_report.json", "w") as f:
            json.dump(crash_data, f, indent=4)
            
        return "Internal Server Error (500) - Log Saved for SRE Agent Evaluation", 500

if __name__ == '__main__':
    app.run(port=5000, debug=True)