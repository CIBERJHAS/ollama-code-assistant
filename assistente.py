import argparse
import requests
import sys
import os
import glob

OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_TAGS = "http://localhost:11434/api/tags"
DEFAULT_MODEL = "qwen2.5-coder:7b"

historico = []

def listar_modelos():
    try:
        r = requests.get(OLLAMA_TAGS)
        print("\n📦 Modelos instalados:\n")
        for m in r.json()["models"]:
            print(f" - {m['name']}")
    except:
        print("Ollama não tá rodando. Roda: ollama serve")

def ler_arquivo(caminho):
    try:
        with open(caminho, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    except Exception as e:
        return f"[Erro ao ler {caminho}: {e}]"

def ler_pasta(pasta):
    print(f"\n📂 Lendo pasta: {pasta}")
    codigo_total = ""
    extensoes = ["*.py", "*.js", "*.ts", "*.sh", "*.html", "*.css", "*.java", "*.c", "*.cpp"]
    arquivos = []
    for ext in extensoes:
        arquivos += glob.glob(os.path.join(pasta, "**", ext), recursive=True)
    for arq in arquivos:
        print(f" - {arq}")
        codigo_total += f"\n\n=== ARQUIVO: {arq} ===\n" + ler_arquivo(arq)
    return codigo_total, arquivos

def perguntar_ollama(prompt, model, contexto=""):
    full_prompt = f"Você é um assistente de programação que fala português.\n\nContexto do código:\n{contexto}\n\nHistórico:\n{' '.join(historico[-5:])}\n\nPergunta: {prompt}"
    try:
        r = requests.post(OLLAMA_URL, json={"model": model, "prompt": full_prompt, "stream": False})
        resposta = r.json()["response"]
        historico.append(f"Usuário: {prompt}\nAssistente: {resposta}\n")
        return resposta
    except Exception as e:
        return f"Erro: {e} - O Ollama tá rodando?"

def modo_chat(model, contexto, arquivos):
    print("\n" + "="*50)
    print(f"💬 CHAT ATIVADO - Modelo: {model}")
    if arquivos:
        print(f"📂 Contexto: {len(arquivos)} arquivos carregados")
    print("Digite 'sair' pra sair, 'limpar' pra limpar histórico, 'salvar' pra salvar conversa")
    print("="*50 + "\n")

    while True:
        pergunta = input("Você > ")
        if pergunta.lower() in ["sair", "exit", "quit"]:
            print("👋 Falou! Até mais.")
            break
        if pergunta.lower() == "limpar":
            historico.clear()
            print("🧹 Histórico limpo!")
            continue
        if pergunta.lower() == "salvar":
            with open("conversa.md", "w") as f:
                f.write("# Conversa com Ollama\n\n" + "\n".join(historico))
            print("✅ Salvo em conversa.md")
            continue
        if not pergunta.strip():
            continue

        print("\n🤖 Ollama digitando...\n")
        resposta = perguntar_ollama(pergunta, model, contexto)
        print(resposta + "\n")

def main():
    parser = argparse.ArgumentParser(description="Ollama Code Assistant v3 - com Chat")
    parser.add_argument("arquivo", nargs="?", help="Arquivo ou pasta")
    parser.add_argument("--explicar", action="store_true")
    parser.add_argument("--bug", action="store_true")
    parser.add_argument("--otimizar", action="store_true")
    parser.add_argument("--resumir", action="store_true")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--salvar", help="Salvar resposta em .md")
    parser.add_argument("--list-models", action="store_true")
    parser.add_argument("--chat", action="store_true", help="Entrar no modo chat")
    args = parser.parse_args()

    if args.list_models:
        listar_modelos()
        return

    contexto = ""
    arquivos = []
    if args.arquivo:
        if os.path.isdir(args.arquivo):
            contexto, arquivos = ler_pasta(args.arquivo)
        elif os.path.exists(args.arquivo):
            contexto = ler_arquivo(args.arquivo)
            arquivos = [args.arquivo]

    if args.chat:
        modo_chat(args.model, contexto, arquivos)
        return

    if not args.arquivo:
        print("Uso: python assistente.py --chat  ou  python assistente.py pasta --chat")
        sys.exit(1)

    if args.bug:
        prompt = "Ache os bugs e mostre como corrigir, em português."
    elif args.otimizar:
        prompt = "Otimize esse código."
    elif args.resumir:
        prompt = "Resuma esse projeto inteiro."
    else:
        prompt = "Explique o que esse código faz."

    resposta = perguntar_ollama(prompt, args.model, contexto)
    print(resposta)
    if args.salvar:
        nome = args.salvar if args.salvar.endswith(".md") else args.salvar + ".md"
        open(nome, "w").write(resposta)
        print(f"\n✅ Salvo em {nome}")

if __name__ == "__main__":
    main()
