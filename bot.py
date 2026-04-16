import requests
import asyncio
import os
from telegram import Bot
from datetime import datetime

# ====== CONFIG (do NOT touch) ======
TOKEN = os.getenv("TOKEN")        # Your bot token from BotFather
CHAT_ID = int(os.getenv("CHAT_ID"))  # Your Telegram chat ID

bot = Bot(token=TOKEN)

URL = "https://p2p.binance.com/bapi/c2c/v2/friendly/c2c/adv/search"
HEADERS = {"Content-Type": "application/json"}

# ====== Fetch Offers Function ======
def fetch_offers(trade_type, pay_type, top_n=5):
    payload = {
        "asset": "USDT",
        "fiat": "TND",
        "merchantCheck": False,
        "payTypes": [pay_type],
        "tradeType": trade_type,
        "page": 1,
        "rows": top_n
    }

    response = requests.post(URL, json=payload, headers=HEADERS)
    data = response.json()

    offers = []
    if "data" in data:
        for item in data["data"]:
            adv = item["adv"]
            price = float(adv["price"])
            min_limit = float(adv.get("minSingleTransAmount", 0))
            max_limit = float(adv.get("maxSingleTransAmount", 0))
            offers.append({
                "price": price,
                "min_limit": min_limit,
                "max_limit": max_limit
            })

    return offers

# ====== MAIN BOT LOOP ======
async def main_loop():
    while True:
        try:
            # ---- SELL TAB (Your Customers) ----
            sell_postepay = fetch_offers("SELL", "PostePay", 5)
            sell_postepay.sort(key=lambda x: x["price"], reverse=True)

            sell_flouci = fetch_offers("SELL", "Flouci", 5)
            sell_flouci.sort(key=lambda x: x["price"], reverse=True)

            # ---- BUY TAB (Your Competition) ----
            buy_postepay = fetch_offers("BUY", "PostePay", 5)
            buy_postepay.sort(key=lambda x: x["price"])

            buy_flouci = fetch_offers("BUY", "Flouci", 5)
            buy_flouci.sort(key=lambda x: x["price"])

            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            message = f"🇹🇳 USDT/TND P2P Market\n🕒 {now}\n\n"

            # 🟢 SELL TAB
            message += "🟢 SELL TAB (Your Customers)\n"
            message += "━━━━━━━━━━━━━━━━━━━━\n"

            message += "🏦 PostePay — Top 5\n"
            if sell_postepay:
                message += f"💎 Highest: {sell_postepay[0]['price']} TND\n"
                for i, offer in enumerate(sell_postepay, start=1):
                    message += f"  {i}. 💰 {offer['price']} TND | Min: {offer['min_limit']:.0f} | Max: {offer['max_limit']:.0f} TND\n"
            else:
                message += "  ⚠️ No offers\n"

            message += "\n📱 Flouci — Top 5\n"
            if sell_flouci:
                message += f"💎 Highest: {sell_flouci[0]['price']} TND\n"
                for i, offer in enumerate(sell_flouci, start=1):
                    message += f"  {i}. 💰 {offer['price']} TND | Min: {offer['min_limit']:.0f} | Max: {offer['max_limit']:.0f} TND\n"
            else:
                message += "  ⚠️ No offers\n"

            # 🔴 BUY TAB
            message += "\n🔴 BUY TAB (Your Competition)\n"
            message += "━━━━━━━━━━━━━━━━━━━━\n"

            message += "🏦 PostePay — Top 5\n"
            if buy_postepay:
                message += f"📉 Lowest: {buy_postepay[0]['price']} TND\n"
                for i, offer in enumerate(buy_postepay, start=1):
                    message += f"  {i}. 💵 {offer['price']} TND\n"
            else:
                message += "  ⚠️ No offers\n"

            message += "\n📱 Flouci — Top 5\n"
            if buy_flouci:
                message += f"📉 Lowest: {buy_flouci[0]['price']} TND\n"
                for i, offer in enumerate(buy_flouci, start=1):
                    message += f"  {i}. 💵 {offer['price']} TND\n"
            else:
                message += "  ⚠️ No offers\n"

            await bot.send_message(chat_id=CHAT_ID, text=message)

        except Exception as e:
            await bot.send_message(chat_id=CHAT_ID, text=f"⚠️ Error: {e}")

        await asyncio.sleep(60)

if __name__ == "__main__":
    asyncio.run(main_loop())