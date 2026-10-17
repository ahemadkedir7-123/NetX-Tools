import os
import threading
import requests
from flask import Flask
import telebot
from telebot import types

# 1. የቦት ቶከን
TOKEN = "8788982436:AAGRmbaKk7BAcht3QjOQtGdd0vsdLt3EqjI"  # 
bot = telebot.TeleBot(TOKEN)

# 2. ማስገደድ የሚፈለጉባቸው የቴሌግራም ቻናሎች
REQUIRED_CHANNELS = ['@Nur_Tunnel_free_ethiopian', '@freeinternat10']

# 3. ቻናሎቹን መፈተሻ ፋንክሽን
def check_subscription(user_id):
    for channel in REQUIRED_CHANNELS:
        try:
            member = bot.get_chat_member(channel, user_id)
            if member.status not in ['creator', 'administrator', 'member']:
                return False
        except Exception as e:
            print(f"Error checking channel {channel}: {e}")
            return False
    return True

# 4. /start ትእዛዝ (ተጠቃሚው ቦቱን ሲጀምር / ሲመለስ)
@bot.message_handler(commands=['start'])
def send_welcome(message):
    chat_id = message.chat.id
    
    # ቻናል ማረጋገጫ
    if not check_subscription(chat_id):
        markup = types.InlineKeyboardMarkup()
        for ch in REQUIRED_CHANNELS:
            markup.add(types.InlineKeyboardButton(f"Join {ch}", url=f"https://t.me/{ch[1:]}"))
        markup.add(types.InlineKeyboardButton("✅ Checked / ቼክ አድርግ", callback_data="check_sub"))
        
        bot.send_message(
            chat_id, 
            "⚠️ **ቦቱን ከመጠቀምዎ በፊት ከታች ያሉትን ቻናሎች መቀላቀል አለብዎት!**\n\nእባክዎ ቻናሎቹን ይቀላቀሉና 'Checked' የሚለውን ይጫኑ።",
            reply_markup=markup,
            parse_mode="Markdown"
        )
        return

    # ቻናሎቹን ከቀላቀለ በኋላ ቦቱ ስራ መጀመሩን የሚገልጽ መልእክት
    bot.send_message(
        chat_id, 
        "🚀 **እንኳን ደህና መጡ! NetX Tools ቦት ተመልሶ ስራ ጀምሯል!**\n\n"
        "ሰርቨራችን አሁን ሙሉ በሙሉ በአየር ላይ ይገኛል፤ የሚፈልጉትን አገልግሎት መጠቀም ይችላሉ።\n\n"
        "🔍 ነፃ ዩአርኤሎችን/ሰርቨሮችን ለመፈለግ የሚፈልጉትን ሀገር ወይም ዶሜይን ይላኩ (ለምሳሌ: `Et` ብለው ይጻፉ)፦",
        parse_mode="Markdown"
    )

# 5. የቻናል ማረጋገጫ ቁልፍ ሲጫን (Callback Query)
@bot.callback_query_handler(func=lambda call: call.data == "check_sub")
def callback_inline(call):
    chat_id = call.message.chat.id
    if check_subscription(chat_id):
        bot.answer_callback_query(call.id, "✅ ማረጋገጫው ተሳክቷል!")
        bot.delete_message(chat_id, call.message.message_id)
        bot.send_message(
            chat_id, 
            "🎉 **እንኳን ደህና መጡ! NetX Tools ቦት ተመልሶ ስራ ጀምሯል!**\n\n"
            "አሁን የሚፈልጉትን ትእዛዝ መጠቀም ይችላሉ። ዩአርኤል ለመፈለግ ሀገር ያስገቡ፦",
            parse_mode="Markdown"
        )
    else:
        bot.answer_callback_query(call.id, "❌ እባክዎ በመጀመሪያ ቻናሎቹን ይቀላቀሉ!", show_alert=True)

# 6. ተጠቃሚው የሚጽፈውን ጽሁፍ ተቀብሎ `crt.sh` ላይ መፈለጊያ (Subdomain Finder)
@bot.message_handler(func=lambda message: True)
def find_subdomains(message):
    chat_id = message.chat.id
    query = message.text.strip()

    if not check_subscription(chat_id):
        send_welcome(message)
        return

    bot.send_message(chat_id, f"🔍 ለ `{query}` ነፃ ዩአርኤሎችን/ምርምር በመፈለግ ላይ...");

    try:
        url = f"https://crt.sh/?q={query}&output=json"
        response = requests.get(url, timeout=25)
        
        if response.status_code == 200:
            data = response.json()
            subdomains = set()
            for entry in data:
                name_value = entry.get('name_value')
                if name_value:
                    for sub in name_value.split('\n'):
                        subdomains.add(sub.strip())

            subdomain_list = list(subdomains)[:25] # እስከ 25 ውጤቶች ብቻ
            
            if subdomain_list:
                result_text = f"✅ **የተገኙ ውጤቶች ለ ({query}):**\n\n" + "\n".join([f"<code>{s}</code>" for s in subdomain_list])
                bot.send_message(chat_id, result_text, parse_mode="HTML")
            else:
                bot.send_message(chat_id, f"⚠️ ለ `{query}` ምንም ውጤት አልተገኘምም።", parse_mode="Markdown")
        else:
            bot.send_message(chat_id, "⚠️ ከሰርቨሩ ጋር ግንኙነት መፍጠር አልተቻለም፣ እባክዎ እንደገና ይሞክሩ።")
            
    except requests.exceptions.Timeout:
        bot.send_message(chat_id, "⏱️ ሰርቨሩ (crt.sh) መልስ ለመስጠት ዘግይቷል (Timeout)። እባክዎ ትንሽ ቆይተው እንደገና ይሞክሩ።")
    except Exception as e:
        bot.send_message(chat_id, f"❌ ስህተት ተፈጥሯል: {e}")

# 7. Render ዌብ ሰርቪስ ፖርት እንዳይዘጋ የሚያደርግ የ Flask ሰርቨር
app = Flask('')

@app.route('/')
def home():
    return "NetX Tools Telegram Bot is running successfully!"

def run_flask():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

# 8. ሰርቨሩን እና ቦቱን በአንድ ላይ ማስጀመር
if __name__ == "__main__":
    t = threading.Thread(target=run_flask)
    t.start()
    
    print("Bot is starting polling...")
    bot.infinity_polling()
