# 🛡️ Sentinela CFTV - Monitoramento de Equipamentos & Alertas no Telegram / WhatsApp

Sistema leve em Python para monitorar a conectividade de **DVRs, NVRs, Câmeras IP, Switches PoE e Centrais de Alarme**. Quando algum equipamento para de responder, o sistema detecta a queda e dispara um alerta imediato no **Telegram** ou **WhatsApp** da equipe de campo.

---

## 🚀 Funcionalidades

- **Alertas no Telegram (Oficial e Gratuito):** Notificações instantâneas no celular pelo Telegram Bot, sem precisar de servidores intermediários.
- **Checagem Rápida via Porta de Serviço (TCP):** Testa portas reais dos equipamentos (RTSP `554`, Intelbras `37777`, Hikvision `8000`, Web `80/8080`), garantindo que o serviço de vídeo não travou.
- **Checagem Paralela (Multithread):** Verifica dezenas de câmeras e DVRs simultaneamente em apenas 2 a 3 segundos.
- **Filtro Inteligente de Falso Positivo:** Só alerta após 2 falhas consecutivas, evitando avisos desnecessários por oscilações rápidas de rede.
- **Anti-Spam:** Não repete alertas a cada minuto enquanto o equipamento estiver fora do ar.
- **Aviso de Restabelecimento:** Notifica assim que o equipamento volta a responder.
- **Compatível com Agendador de Tarefas do Windows:** Pode rodar em loop contínuo ou com a flag `--uma-vez`.

---

## 🛠️ Como Configurar o Bot no Telegram em 1 Minuto

1. No Telegram, procure por **`@BotFather`** (bot oficial com selo azul).
2. Envie o comando: `/newbot`
3. Escolha um nome para o bot (ex: `Sentinela CFTV`).
4. Escolha um usuário terminando em `bot` (ex: `meu_sentinela_cftv_bot`).
5. O BotFather enviará o **`TOKEN`** (ex: `7123456789:AAH...`). Copie esse token.
6. Procure pelo seu bot criado e clique em **Começar** (`/start`).
7. Para descobrir seu **`CHAT_ID`**, procure pelo bot **`@userinfobot`** no Telegram e envie `/start`. Ele responderá com o seu número de Id (ex: `123456789`).
8. Cole o `TOKEN` e o `CHAT_ID` no arquivo `.env`.

---

## 📁 Estrutura de Arquivos

```text
sentinela_cftv/
├── .env                  # Chaves do Telegram e WhatsApp (ignorado pelo git)
├── .env.example          # Modelo de configuração
├── .gitignore            # Protege credenciais e cache
├── dispositivos.json     # Cadastro de IPs e portas das filiais
├── sentinela.py          # Script principal
├── status_cache.json     # Histórico de status gerado automaticamente
└── requirements.txt      # Dependências mínimas (requests, python-dotenv)
```

---

## ▶️ Como Executar

* **Modo contínuo (roda a cada 5 minutos):**
  ```bash
  python sentinela.py
  ```

* **Modo único (para Agendador de Tarefas do Windows):**
  ```bash
  python sentinela.py --uma-vez
  ```
