import requests, json, time, ssl
import paho.mqtt.publish as publish

# === HiveMQ Broker Info ===
BROKER = "1295f52c06804a56b6b3d6350c788c52.s1.eu.hivemq.cloud"  # example only — use your actual one
PORT = 8883
USERNAME = "admin"
PASSWORD = "Jakarta@2025"

# === Yahoo Finance Symbol for Gold (USD/oz) ===
SYMBOL = "GC=F"

last_price = None

def get_gold_price():
    url = f"https://query1.finance.yahoo.com/v7/finance/quote?symbols={SYMBOL}"
    res = requests.get(url).json()
    data = res["quoteResponse"]["result"][0]
    price = data["regularMarketPrice"]
    change = data["regularMarketChangePercent"]
    return price, change

SSL = ssl.create_default_context()

while True:
    try:
        price, change = get_gold_price()
        if price != last_price:
            payload = json.dumps({
                "symbol": SYMBOL,
                "price": price,
                "change": round(change, 2)
            })
            print("Publishing:", payload)
            publish.single(
                topic="finance/gold",
                payload=payload,
                qos=0,
                hostname=BROKER,
                port=PORT,
                auth={'username': USERNAME, 'password': PASSWORD},
                tls=SSL
            )
            last_price = price
        time.sleep(60)
    except Exception as e:
        print("Error:", e)
        time.sleep(60)
