# 🤖 Ollama Code Assistant v3
Seu assistente de programação local, com chat!

## Como usar
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
ollama pull qwen2.5-coder:7b
python3 assistente.py --chat

## Comandos
- python3 assistente.py --list-models
- python3 assistente.py --chat
- python3 assistente.py pasta --chat
- python3 assistente.py arquivo.py --bug
