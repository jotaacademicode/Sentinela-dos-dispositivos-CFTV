import os
import sys
import json
import time
import socket
import argparse
import subprocess
import requests
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from dotenv import load_dotenv

# Suporte a UTF-8 no Windows para impressão correta de emojis e acentos
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

# Diretório base do script para garantir execução correta de qualquer pasta ou agendador
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ARQUIVO_DISPOSITIVOS = os.path.join(BASE_DIR, "dispositivos.json")
ARQUIVO_CACHE = os.path.join(BASE_DIR, "status_cache.json")
ARQUIVO_ENV = os.path.join(BASE_DIR, ".env")

load_dotenv(ARQUIVO_ENV)

# Configurações do Telegram
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

# Configurações opcionais do WhatsApp
WHATSAPP_API_URL = os.getenv("WHATSAPP_API_URL")
WHATSAPP_DESTINATARIO = os.getenv("WHATSAPP_DESTINATARIO")
WHATSAPP_API_KEY = os.getenv("WHATSAPP_API_KEY", "")


def enviar_alerta_telegram(mensagem: str) -> bool:
    """Envia alerta formatado para o Telegram via Bot API oficial e gratuita."""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        return False

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": mensagem,
        "parse_mode": "Markdown"
    }

    try:
        res = requests.post(url, json=payload, timeout=10)
        if res.status_code == 200:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Notificação enviada ao Telegram com sucesso!")
            return True
        else:
            print(f"Falha ao enviar Telegram: Status {res.status_code} - {res.text}")
    except Exception as e:
        print(f"Erro ao conectar com API Telegram: {e}")
    return False


def enviar_alerta_whatsapp(mensagem: str) -> bool:
    """Envia alerta formatado para o WhatsApp via Evolution API / Z-API."""
    if not WHATSAPP_API_URL or not WHATSAPP_DESTINATARIO:
        return False

    payload = {
        "number": WHATSAPP_DESTINATARIO,
        "text": mensagem
    }
    headers = {
        "apikey": WHATSAPP_API_KEY,
        "Content-Type": "application/json"
    }

    try:
        res = requests.post(WHATSAPP_API_URL, json=payload, headers=headers, timeout=10)
        if res.status_code in [200, 201]:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Notificação enviada ao WhatsApp com sucesso!")
            return True
        else:
            print(f"Falha ao enviar WhatsApp: Status {res.status_code} - {res.text}")
    except Exception as e:
        print(f"Erro ao conectar com API WhatsApp: {e}")
    return False


def disparar_notificacao(mensagem: str):
    """Encaminha o alerta para Telegram, WhatsApp ou console."""
    enviado_telegram = enviar_alerta_telegram(mensagem)
    enviado_whatsapp = enviar_alerta_whatsapp(mensagem)

    # Se nenhum canal de mensageria estiver configurado, exibe no terminal
    if not enviado_telegram and not enviado_whatsapp:
        print("\n[Aviso] Nenhum canal (Telegram/WhatsApp) configurado no .env. Alerta no console:")
        print(mensagem + "\n")


def testar_conexao(host: str, porta: int = None, timeout: float = 2.5) -> bool:
    """
    Testa se o dispositivo está acessível.
    Tenta via Socket TCP (porta do serviço). Se não houver porta, tenta Ping ICMP.
    """
    if porta:
        try:
            with socket.create_connection((host, int(porta)), timeout=timeout):
                return True
        except (socket.timeout, ConnectionRefusedError, OSError):
            return False
    else:
        param = "-n 1" if os.name == "nt" else "-c 1"
        comando = f"ping {param} -w 2000 {host}"
        res = subprocess.run(comando, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return res.returncode == 0


def carregar_cache() -> dict:
    """Lê o estado anterior dos dispositivos salvos em cache."""
    if os.path.exists(ARQUIVO_CACHE):
        try:
            with open(ARQUIVO_CACHE, "r", encoding="utf-8") as f:
                conteudo = f.read().strip()
                if not conteudo:
                    return {}
                return json.loads(conteudo)
        except Exception:
            return {}
    return {}


def salvar_cache(cache: dict):
    """Salva o estado atual dos dispositivos."""
    with open(ARQUIVO_CACHE, "w", encoding="utf-8") as f:
        json.dump(cache, f, indent=2, ensure_ascii=False)


def verificar_dispositivo_individual(disp: dict) -> tuple[dict, bool]:
    """Testa um único dispositivo e retorna o dicionário com o resultado."""
    host = disp["host"]
    porta = disp.get("porta")
    esta_online = testar_conexao(host, porta)
    return disp, esta_online


def verificar_dispositivos():
    """Realiza a checagem paralela de todos os equipamentos cadastrados."""
    if not os.path.exists(ARQUIVO_DISPOSITIVOS):
        print(f"Erro: Arquivo '{ARQUIVO_DISPOSITIVOS}' não encontrado.")
        return

    with open(ARQUIVO_DISPOSITIVOS, "r", encoding="utf-8") as f:
        dispositivos = json.load(f)

    if not dispositivos:
        print("Nenhum dispositivo cadastrado no arquivo dispositivos.json.")
        return

    cache = carregar_cache()
    agora = datetime.now()
    hora_str = agora.strftime("%H:%M:%S")

    print(f"\n--- Iniciando ronda do Sentinela [{hora_str}] ({len(dispositivos)} dispositivos) ---")

    # Checagem em paralelo usando Threads
    with ThreadPoolExecutor(max_workers=10) as executor:
        resultados = list(executor.map(verificar_dispositivo_individual, dispositivos))

    for disp, esta_online in resultados:
        identificador = f"{disp['local']} - {disp['nome']}"
        host = disp["host"]
        porta = disp.get("porta")
        tipo = disp.get("tipo", "Dispositivo")
        alvo_str = f"{host}:{porta}" if porta else f"{host} (ICMP)"

        info_anterior = cache.get(identificador, {
            "status": "ONLINE",
            "falhas_consecutivas": 0,
            "alerta_enviado": False
        })

        if esta_online:
            print(f"✅ [ONLINE] {identificador} ({alvo_str})")

            # Se estava OFFLINE e já havia alertado a equipe, notifica o restabelecimento!
            if info_anterior.get("status") == "OFFLINE" and info_anterior.get("alerta_enviado"):
                msg_recuperado = (
                    f"✅ *SISTEMA RESTABELECIDO*\n\n"
                    f"🏢 *Local:* {disp['local']}\n"
                    f"📹 *Equipamento:* {disp['nome']} ({tipo})\n"
                    f"🌐 *Host:* {alvo_str}\n"
                    f"🕒 *Horário do Retorno:* {hora_str}\n\n"
                    f"O dispositivo voltou a responder normalmente."
                )
                disparar_notificacao(msg_recuperado)

            cache[identificador] = {
                "status": "ONLINE",
                "falhas_consecutivas": 0,
                "alerta_enviado": False,
                "ultimo_sucesso": hora_str
            }

        else:
            falhas = info_anterior.get("falhas_consecutivas", 0) + 1
            print(f"❌ [FALHA #{falhas}] {identificador} ({alvo_str})")

            alerta_ja_enviado = info_anterior.get("alerta_enviado", False)

            # Só envia alerta a partir de 2 falhas consecutivas para filtrar oscilações pontuais
            if falhas >= 2 and not alerta_ja_enviado:
                msg_queda = (
                    f"⚠️ *ALERTA OPERACIONAL: CFTV OFFLINE*\n\n"
                    f"🏢 *Local:* {disp['local']}\n"
                    f"📹 *Equipamento:* {disp['nome']} ({tipo})\n"
                    f"🌐 *Host:* {alvo_str}\n"
                    f"🕒 *Identificado às:* {hora_str}\n\n"
                    f"❗ *Ação sugerida:* Verificar link de internet da filial, switch PoE ou alimentação do aparelho."
                )
                disparar_notificacao(msg_queda)
                alerta_ja_enviado = True

            cache[identificador] = {
                "status": "OFFLINE",
                "falhas_consecutivas": falhas,
                "alerta_enviado": alerta_ja_enviado,
                "ultima_queda": hora_str
            }

    salvar_cache(cache)
    print(f"--- Ronda concluída com sucesso [{datetime.now().strftime('%H:%M:%S')}] ---")


def main():
    parser = argparse.ArgumentParser(description="Sentinela CFTV - Monitoramento de Equipamentos")
    parser.add_argument(
        "--uma-vez", 
        action="store_true", 
        help="Executa a verificação apenas uma vez e encerra (ideal para o Agendador de Tarefas)."
    )
    parser.add_argument(
        "--intervalo", 
        type=int, 
        default=5, 
        help="Intervalo em minutos entre as verificações no modo contínuo (padrão: 5)."
    )
    args = parser.parse_args()

    if args.uma_vez:
        verificar_dispositivos()
    else:
        print("🛡️ Sentinela CFTV Ativado!")
        print(f"Modo contínuo: verificando a cada {args.intervalo} minutos.")
        print("Dica: Use '--uma-vez' se for rodar pelo Agendador de Tarefas do Windows.")
        print("Pressione Ctrl+C para encerrar.\n")
        try:
            while True:
                verificar_dispositivos()
                time.sleep(args.intervalo * 60)
        except KeyboardInterrupt:
            print("\nSentinela CFTV finalizado com sucesso.")


if __name__ == "__main__":
    main()
