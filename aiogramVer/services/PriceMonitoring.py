import aiohttp
import asyncio
from datetime import datetime

class PriceMonitoring:
    def __init__(self, key, db, bot):
        self.KEY = key
        self.URL = f"https://Api.BrsApi.ir/Market/Gold_Currency.php?key={self.KEY}"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36"
        }
        self.old_geram18 = None
        self.old_sekee = None
        self.db = db
        self.bot = bot

    async def send_to_channels(self, text):
        channels = self.db.get_sendable_channels()
        
        if not channels:
            print("No active channels")
            return
        
       
        tasks = []
        for channel in channels:
            task = self.bot.send_message(
                chat_id=channel[0],
                text=text,
                parse_mode="Markdown"
            )
            tasks.append(task)
        
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        
        for i, result in enumerate(results):
            channel_id = channels[i][0]
            if isinstance(result, Exception):
                 print(f"Error processing channel {channel_id}: {result}")
            else:
                print(f"Successfully processed channel {channel_id}")

    async def start(self):
        timeout = aiohttp.ClientTimeout(total=10)
        async with aiohttp.ClientSession(headers=self.headers, timeout=timeout) as session:
            while True:
                try:
                    async with session.get(self.URL) as response:
                        if response.status != 200:
                            print("Request failed:", response.status)
                            await asyncio.sleep(10)
                            continue

                        data = await response.json()
                        
                        geram18 = next(
                            (item["price"] for item in data["gold"] if item["symbol"] == "IR_GOLD_18K"),
                            None
                        )
                        sekee = next(
                            (item["price"] for item in data["gold"] if item["symbol"] == "IR_COIN_EMAMI"),
                            None
                        )

                        if geram18 is None or sekee is None:
                            print("Price elements not found")
                            await asyncio.sleep(100)
                            continue

                        
                        if self.old_geram18 is None or self.old_sekee is None:
                            self.old_geram18 = geram18
                            self.old_sekee = sekee
                            print(f"Initial values - geram18: {geram18:,} | sekee: {sekee:,}")
                            await asyncio.sleep(100)
                            continue

                        # بررسی تغییرات
                        geram18_changed = self.old_geram18 != geram18
                        sekee_changed = self.old_sekee != sekee

                        if not geram18_changed and not sekee_changed:
                            print(f"[{datetime.now().strftime('%H:%M:%S')}] No changes detected, sleeping...")
                            await asyncio.sleep(100)
                            continue
                            #pass

                        # ساخت پیام
                        geram18_status = "📈 افزایش" if geram18 > self.old_geram18 else "📉 کاهش"
                        sekee_status = "📈 افزایش" if sekee > self.old_sekee else "📉 کاهش"
                        
                        geram18_diff = abs(geram18 - self.old_geram18)
                        sekee_diff = abs(sekee - self.old_sekee)
                        
                        geram18_sign = "+" if geram18 > self.old_geram18 else "-"
                        sekee_sign = "+" if sekee > self.old_sekee else "-"

                        text = f"""
💰 **آخرین تغییرات قیمت طلا و سکه** 💰

 **طلا 18 عیار:**
وضعیت قیمت: {geram18_status}
قیمت فعلی: {geram18:,} تومان
قیمت قبلی: {self.old_geram18:,} تومان
تفاوت قیمت: {geram18_sign}{geram18_diff:,} تومان

 **سکه امامی:**
وضعیت قیمت: {sekee_status}
قیمت فعلی: {sekee:,} تومان
قیمت قبلی: {self.old_sekee:,} تومان
تفاوت قیمت: {sekee_sign}{sekee_diff:,} تومان
                        """

                        # ارسال به کانال‌ها
                        await self.send_to_channels(text)

                        # به‌روزرسانی قیمت‌ها
                        self.old_geram18 = geram18
                        self.old_sekee = sekee

                        await asyncio.sleep(100)

                except Exception as e:
                    print(f"Error: {e}")
                    await asyncio.sleep(100)
            
        
    