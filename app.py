from flask import Flask, render_template_string

app = Flask(__name__)

# أسعار الذهب والعملات المحتسبة محلياً أو إضافية
LOCAL_DATA = {
    "currency_symbol": "SDG",
    "usd_to_local": 2700.0,
    "gold_21_gram": 68000.0
}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>أسواق المال والأسعار</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background-color: #12181f;
            color: #ffffff;
            display: flex;
            justify-content: center;
            align-items: flex-start;
            min-height: 100vh;
            padding: 10px;
        }
        .app-container {
            width: 100%;
            max-width: 480px;
            background-color: #18222d;
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 10px 25px rgba(0,0,0,0.5);
            border: 1px solid #23303e;
        }
        .header {
            padding: 15px;
            text-align: center;
            background-color: #18222d;
            border-bottom: 1px solid #23303e;
            font-size: 1.2rem;
            font-weight: bold;
            color: #ffffff;
        }
        .tab-bar {
            display: flex;
            background-color: #12181f;
            border-bottom: 1px solid #23303e;
            padding: 10px 5px;
            gap: 15px;
            overflow-x: auto;
            font-size: 0.9rem;
            color: #8b98a5;
        }
        .tab { white-space: nowrap; cursor: pointer; padding-bottom: 5px; }
        .tab.active { color: #ffffff; font-weight: bold; border-bottom: 2px solid #22c55e; }
        
        .market-list {
            display: flex;
            flex-direction: column;
        }
        .market-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 14px 16px;
            border-bottom: 1px solid #202b37;
        }
        .item-info { display: flex; flex-direction: column; gap: 4px; }
        .item-name { font-size: 1rem; font-weight: 600; color: #ffffff; }
        .item-code { font-size: 0.75rem; color: #6e7c8c; }
        
        .item-values { text-align: left; display: flex; flex-direction: column; gap: 4px; }
        .item-price { font-size: 1.05rem; font-weight: bold; }
        .item-change { font-size: 0.8rem; font-weight: 500; }
        
        .green { color: #22c55e; }
        .red { color: #ef4444; }
        
        .trade-btn {
            display: block;
            width: calc(100% - 20px);
            margin: 15px 10px;
            padding: 12px;
            background-color: #22c55e;
            color: #ffffff;
            text-align: center;
            font-weight: bold;
            border-radius: 8px;
            text-decoration: none;
            font-size: 1rem;
        }
    </style>
</head>
<body>

<div class="app-container">
    <div class="header">أسواق المال والمؤشرات</div>
    
    <div class="tab-bar">
        <div class="tab active">شائعة 🔥</div>
        <div class="tab">عملات رقمية</div>
        <div class="tab">سُلع ودهب</div>
        <div class="tab">محلّي</div>
    </div>

    <div class="market-list">
        <!-- الذهب عيار 21 -->
        <div class="market-item">
            <div class="item-info">
                <span class="item-name">الذهب عيار 21 (جرام)</span>
                <span class="item-code">محلّي | <span id="time-1">14:30:00</span></span>
            </div>
            <div class="item-values">
                <span class="item-price gold">{{ "{:,.0f}".format(data['gold_21_gram']) }} {{ data['currency_symbol'] }}</span>
                <span class="item-change green">+0.45%</span>
            </div>
        </div>

        <!-- الدولار محلي -->
        <div class="market-item">
            <div class="item-info">
                <span class="item-name">الدولار مقابل المحلّي</span>
                <span class="item-code">USD/{{ data['currency_symbol'] }} | <span id="time-2">14:30:00</span></span>
            </div>
            <div class="item-values">
                <span class="item-price">{{ "{:,.0f}".format(data['usd_to_local']) }} {{ data['currency_symbol'] }}</span>
                <span class="item-change green">+0.12%</span>
            </div>
        </div>

        <!-- البيتكوين -->
        <div class="market-item">
            <div class="item-info">
                <span class="item-name">بتكوين</span>
                <span class="item-code">BTC / USD | <span id="time-btc">--:--:--</span></span>
            </div>
            <div class="item-values">
                <span class="item-price" id="btc-price">جاري التحميل...</span>
                <span class="item-change" id="btc-change">0.00%</span>
            </div>
        </div>

        <!-- إيثيريوم -->
        <div class="market-item">
            <div class="item-info">
                <span class="item-name">إيثريوم</span>
                <span class="item-code">ETH / USD | <span id="time-eth">--:--:--</span></span>
            </div>
            <div class="item-values">
                <span class="item-price" id="eth-price">جاري التحميل...</span>
                <span class="item-change" id="eth-change">0.00%</span>
            </div>
        </div>

        <!-- سولانا -->
        <div class="market-item">
            <div class="item-info">
                <span class="item-name">سولانا</span>
                <span class="item-code">SOL / USD | <span id="time-sol">--:--:--</span></span>
            </div>
            <div class="item-values">
                <span class="item-price" id="sol-price">جاري التحميل...</span>
                <span class="item-change" id="sol-change">0.00%</span>
            </div>
        </div>
    </div>

    <a href="#" class="trade-btn">إبدأ التداول</a>
</div>

<script>
    function getCurrentTime() {
        const now = new Date();
        return now.toTimeString().split(' ')[0];
    }

    async function fetchPrices() {
        try {
            const response = await fetch('https://api.binance.com/api/v3/ticker/24hr');
            const data = await response.json();
            const timeStr = getCurrentTime();

            const pairs = [
                { symbol: 'BTCUSDT', priceId: 'btc-price', changeId: 'btc-change', timeId: 'time-btc' },
                { symbol: 'ETHUSDT', priceId: 'eth-price', changeId: 'eth-change', timeId: 'time-eth' },
                { symbol: 'SOLUSDT', priceId: 'sol-price', changeId: 'sol-change', timeId: 'time-sol' }
            ];

            pairs.forEach(pair => {
                const item = data.find(d => d.symbol === pair.symbol);
                if (item) {
                    const price = parseFloat(item.lastPrice).toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2});
                    const changePercent = parseFloat(item.priceChangePercent).toFixed(2);
                    
                    const priceEl = document.getElementById(pair.priceId);
                    const changeEl = document.getElementById(pair.changeId);
                    const timeEl = document.getElementById(pair.timeId);

                    priceEl.innerText = '$' + price;
                    timeEl.innerText = timeStr;

                    if (changePercent >= 0) {
                        changeEl.innerText = '+' + changePercent + '%';
                        changeEl.className = 'item-change green';
                    } else {
                        changeEl.innerText = changePercent + '%';
                        changeEl.className = 'item-change red';
                    }
                }
            });

            document.getElementById('time-1').innerText = timeStr;
            document.getElementById('time-2').innerText = timeStr;

        } catch (e) {
            console.error('خطأ في الاتصال بالبيانات:', e);
        }
    }

    fetchPrices();
    setInterval(fetchPrices, 3000);
</script>

</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE, data=LOCAL_DATA)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)