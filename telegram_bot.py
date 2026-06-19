import requests
import datetime

TELEGRAM_TOKEN = "8975847430:AAH79XOLFffTn4pi5FI71tLEHsXviXYIgUM"
CHAT_ID = "1816746552"

def send_message(text):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": "HTML"
    }
    response = requests.post(url, json=payload)
    return response.ok

if __name__ == "__main__":
    today = datetime.date.today().strftime("%d %b %Y")
    ok = send_message(
        f"<b>Morning Dashboard conectado!</b>\n\n"
        f"Seu digest diario esta configurado e funcionando.\n"
        f"<i>{today}</i>"
    )
    if ok:
        print("Mensagem enviada com sucesso!")
    else:
        print("Erro ao enviar mensagem.")
