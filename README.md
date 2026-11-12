# 🛡️ Sentinela CFTV - Monitoramento de Equipamentos & Alertas no WhatsApp

Sistema leve em Python para monitorar a conectividade de **DVRs, NVRs, Câmeras IP, Switches PoE e Centrais de Alarme**. Quando algum equipamento para de responder, o sistema detecta a queda e dispara um alerta imediato no **WhatsApp** da equipe de campo/diretoria.

---

## 🚀 Funcionalidades

- **Checagem Rápida via Porta de Serviço (TCP):** Testa portas reais dos equipamentos (ex.: RTSP `554`, Intelbras `37777`, Hikvision `8000`, Web `80/8080`), garantindo que o serviço de vídeo/rede não travou.
- **Checagem Paralela (Multithread):** Verifica dezenas de câmeras e DVRs simultaneamente em apenas 2 a 3 segundos.
- **Filtro Inteligente de Falso Positivo:** Só alerta após 2 falhas consecutivas, evitando avisos desnecessários por oscilações rápidas de rede.
- **Anti-Spam:** Não fica repetindo alertas a cada minuto enquanto o equipamento estiver fora do ar.
- **Aviso de Restabelecimento:** Notifica no WhatsApp assim que o equipamento volta a responder.
- **Compatível com Agendador de Tarefas do Windows:** Pode rodar em loop contínuo ou com a flag `--uma-vez`.

---

## 📁 Estrutura de Arquivos

```text
sentinela_cftv/
├── .env                  # Chaves e endpoint da API do WhatsApp (não versionado)
├── .env.example          # Modelo para configuração
├── .gitignore            # Protege credenciais e cache
├── dispositivos.json     # Cadastro de IPs e portas das filiais
├── sentinela.py          # Script principal
├── status_cache.json     # Histórico de status gerado automaticamente
└── requirements.txt      # Dependências mínimas (requests, python-dotenv)
```

---

## 🛠️ Instalação e Uso

### 1. Instalar dependências
```bash
pip install -r requirements.txt
```

### 2. Configurar os equipamentos (`dispositivos.json`)
Edite o arquivo `dispositivos.json` com os IPs e portas dos seus equipamentos:
```json
[
  {
    "nome": "DVR Portaria",
    "local": "Filial CACB",
    "host": "192.168.1.100",
    "porta": 37777,
    "tipo": "DVR"
  },
  {
    "nome": "Câmera Portão",
    "local": "Escola João Batista",
    "host": "192.168.2.50",
    "porta": 554,
    "tipo": "Câmera IP"
  }
]
```

### 3. Configurar WhatsApp (`.env`)
Copie o `.env.example` para `.env` e preencha com os dados da sua API (Evolution API ou Z-API):
```ini
WHATSAPP_API_URL=http://localhost:8080/message/sendText
WHATSAPP_DESTINATARIO=5511999999999
WHATSAPP_API_KEY=sua_chave_aqui
```

### 4. Executar

* **Modo contínuo (roda a cada 5 minutos):**
  ```bash
  python sentinela.py
  ```
  *(Para alterar o intervalo, use `python sentinela.py --intervalo 10`)*

* **Modo único (para Agendador de Tarefas do Windows):**
  ```bash
  python sentinela.py --uma-vez
  ```

---

## 🕒 Como Agendar no Windows (Sem precisar deixar janela aberta)

1. Abra o **Agendador de Tarefas** do Windows (`taskschd.msc`).
2. Clique em **Criar Tarefa Básica**.
3. Escolha disparar: **Diariamente** ou **Ao Inicializar o Computador**.
4. Em **Ação**, selecione **Iniciar um Programa**:
   - **Programa/script:** `python` (ou o caminho completo do executável do seu python)
   - **Argumentos:** `sentinela.py --uma-vez`
   - **Iniciar em:** `C:\sentinela_cftv`
5. Em disparadores, configure para **Repetir a cada: 5 minutos**.
