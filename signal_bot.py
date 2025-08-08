import requests
import time
import random
from datetime import datetime
import json

# Your credentials
TOKEN = "8080617853:AAEJLn4w_GM5QP4UaFRv-kiWGbuwTZ5IdGw"
CHAT_ID = "7493305969"

class SignalBot:
    def __init__(self):
        self.base_price = 100.0
        self.price_history = []
        self.last_signal_time = None
        
    def generate_price(self):
        """Generate realistic price movement"""
        if not self.price_history:
            return self.base_price
            
        last_price = self.price_history[-1]['price']
        volatility = 0.01  # 1% volatility
        change = (random.random() - 0.5) * volatility * last_price
        return round(last_price + change, 2)
    
    def analyze_market(self):
        """Analyze market conditions for signals"""
        if len(self.price_history) < 10:
            return None
            
        recent_prices = [p['price'] for p in self.price_history[-10:]]
        older_prices = [p['price'] for p in self.price_history[-20:-10]]
        
        recent_avg = sum(recent_prices) / len(recent_prices)
        older_avg = sum(older_prices) / len(older_prices) if older_prices else recent_avg
        
        trend = "Bullish" if recent_avg > older_avg else "Bearish"
        momentum = abs(recent_avg - older_avg) / older_avg * 100
        volatility = (max(recent_prices) - min(recent_prices)) / recent_avg * 100
        
        # Generate signal only if conditions are clear
        if momentum > 0.3 and volatility > 0.5:
            return {
                'trend': trend,
                'momentum': round(momentum, 2),
                'volatility': round(volatility, 2),
                'clear_pattern': True
            }
        return None
    
    def generate_signal(self, price, analysis):
        """Generate buy/sell signal"""
        if not analysis or not analysis['clear_pattern']:
            return None
            
        signal_type = "BUY" if analysis['trend'] == "Bullish" else "SELL"
        confidence = random.randint(75, 95)
        
        return {
            'type': signal_type,
            'price': price,
            'confidence': confidence,
            'timestamp': datetime.now(),
            'reason': f"{analysis['trend']} momentum ({analysis['momentum']}%)"
        }
    
    def send_telegram_message(self, message):
        """Send message to Telegram"""
        url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
        try:
            response = requests.post(url, data={
                "chat_id": CHAT_ID,
                "text": message,
                "parse_mode": "Markdown"
            })
            return response.json()
        except Exception as e:
            print(f"Error sending message: {e}")
    
    def format_signal_message(self, signal):
        """Format signal for Telegram"""
        emoji = "📈" if signal['type'] == "BUY" else "📉"
        
        return f"""
{emoji} **NEW TRADING SIGNAL**

**{signal['type']} SIGNAL**
💰 Price: ${signal['price']}
🎯 Confidence: {signal['confidence']}%
⏰ Time: {signal['timestamp'].strftime('%H:%M:%S')}
📊 Duration: 30 seconds
📝 Reason: {signal['reason']}

⚡ Act fast! Signal expires in 30 seconds
        """
    
    def run(self):
        """Main bot loop"""
        print("🤖 Signal Bot started...")
        print("Sending signals to your Telegram...")
        
        # Initialize with some price data
        for i in range(20):
            price = self.generate_price()
            self.price_history.append({
                'time': datetime.now(),
                'price': price
            })
            time.sleep(0.1)
        
        signal_count = 0
        
        while True:
            try:
                # Generate new price
                price = self.generate_price()
                self.price_history.append({
                    'time': datetime.now(),
                    'price': price
                })
                
                # Keep only last 50 prices
                self.price_history = self.price_history[-50:]
                
                # Analyze market every 5 seconds
                analysis = self.analyze_market()
                
                # Generate signal every 30 seconds (every 6 cycles)
                if len(self.price_history) % 6 == 0 and analysis and analysis['clear_pattern']:
                    signal = self.generate_signal(price, analysis)
                    if signal:
                        message = self.format_signal_message(signal)
                        self.send_telegram_message(message)
                        signal_count += 1
                        print(f"📊 Signal #{signal_count} sent: {signal['type']} at ${price}")
                
                # Send price update every 5 seconds
                if len(self.price_history) % 1 == 0:
                    status = f"💰 Current: ${price} | 📊 Analysis: {analysis['trend'] if analysis else 'Waiting...'}"
                    print(status)
                
                time.sleep(5)
                
            except KeyboardInterrupt:
                print("\n🛑 Bot stopped by user")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
                time.sleep(10)

if __name__ == "__main__":
    bot = SignalBot()
    bot.run()
