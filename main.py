import requests
import time

# CONFIGURAÇÕES
TOKEN = "AAFVBrLVjI1qeC-e6fF9ArVg8bKkUyIlzS8"
CHAT_ID = "1305202768"
API_KEY = "3ec86b3d2bd0964a9c63717d4f016a71"

def enviar_sinal(msg):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    requests.post(url, data={"chat_id": CHAT_ID, "text": msg})

def verificar_jogos():
    url = "https://v3.football.api-sports.io/fixtures?live=all"

    headers = {
        'x-apisports-key': API_KEY
    }

    response = requests.get(url, headers=headers).json()

    for jogo in response['response']:
        minuto = jogo['fixture']['status']['elapsed']

        if minuto and 20 <= minuto <= 35:
            fixture_id = jogo['fixture']['id']

            stats_url = f"https://v3.football.api-sports.io/fixtures/statistics?fixture={fixture_id}"
            stats = requests.get(stats_url, headers=headers).json()

            try:
                time_casa = jogo['teams']['home']['name']
                time_fora = jogo['teams']['away']['name']

                ataques_perigosos = 0
                chutes = 0
                posse_casa = 0
                posse_fora = 0

                for team in stats['response']:
                    for stat in team['statistics']:

                        if stat['type'] == "Dangerous Attacks" and stat['value']:
                            ataques_perigosos += int(stat['value'])

                        if stat['type'] == "Total Shots" and stat['value']:
                            chutes += int(stat['value'])

                        if stat['type'] == "Ball Possession" and stat['value']:
                            valor = int(stat['value'].replace('%',''))
                            if team['team']['name'] == time_casa:
                                posse_casa = valor
                            else:
                                posse_fora = valor

                # FILTRO FORTE
                if (
                    ataques_perigosos >= 25 and
                    chutes >= 4 and
                    abs(posse_casa - posse_fora) >= 10
                ):

                    dominando = time_casa if posse_casa > posse_fora else time_fora

                    msg = f"""
🔥 ALERTA DE ESCANTEIO

🏟️ {time_casa} x {time_fora}
⏱️ {minuto} minutos

📊 Ataques perigosos: {ataques_perigosos}
🎯 Chutes: {chutes}
📈 Posse: {posse_casa}% x {posse_fora}%

🔥 Dominando: {dominando}

👉 Conferir pressão antes de entrar!
"""
                    enviar_sinal(msg)

            except:
                pass

while True:
    verificar_jogos()
    time.sleep(60)
