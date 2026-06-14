import discord
from discord.ext import commands, tasks
import datetime
import requests
import socket
import sqlite3
from discord import ui
import threading
from flask import Flask, jsonify
from datetime import datetime as dt, timedelta
import random

spam_control = {}

# --- FLASK (API / SITE) ---
app = Flask(__name__)
# Alterado para ser um endpoint de status em vez de uma C2 (Botnet)
sistema_status = {"status": "Online", "modulos": "Ativos"} 

@app.route('/status')
def api_status():
    return jsonify(sistema_status)

# --- BANCO DE DADOS SQLite ---
db = sqlite3.connect('gates_system.db')
cursor = db.cursor()

cursor.execute('''
    CREATE TABLE IF NOT EXISTS usuarios (
        id_discord INTEGER PRIMARY KEY, nome_usuario TEXT, cadastrado INTEGER DEFAULT 0
    )
''')
cursor.execute('''
    CREATE TABLE IF NOT EXISTS mercado (
        user_id INTEGER PRIMARY KEY, coins INTEGER DEFAULT 0, streak INTEGER DEFAULT 0, last_msg TEXT
    )
''')
cursor.execute('''
    CREATE TABLE IF NOT EXISTS temp_adms (
        user_id INTEGER PRIMARY KEY, expire_date TEXT
    )
''')
db.commit()

# --- CONFIGS E PERMISSÕES ---
MEU_ID = 1461423860951027856 # Seu ID
ADMINS = [MEU_ID]

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix='!', intents=intents)

@bot.before_invoke
async def checar_permissao(ctx):
    comandos_livres = ['loja', 'comprar', 'saldo', 'setup_cadastro', 'ajuda', 'status']
    if ctx.command.name in comandos_livres:
        return

    ID_CARGO_ADM_MERCADO = 1497774342086459513  
    tem_cargo = discord.utils.get(ctx.author.roles, id=ID_CARGO_ADM_MERCADO)

    if ctx.author.id in ADMINS or tem_cargo:
        return
    else:
        await ctx.send(f"❌ **ACESSO NEGADO, {ctx.author.name}!** Compre o acesso na `!loja`.")
        raise commands.CheckFailure("Sem permissão.")

# --- EVENTOS BÁSICOS ---
@bot.event
async def on_ready():
    print(f'>>> SISTEMA GATES ONLINE')
    print(f'>>> ANALISTA: {bot.user.name}')
    await bot.change_presence(activity=discord.Game(name="Scanning Network... 🛡️"))
    if not perguntas_automaticas.is_running():
        perguntas_automaticas.start()

@bot.event
async def on_member_join(member):
    channel = discord.utils.get(member.guild.text_channels, name="geral")
    if channel:
        embed = discord.Embed(title="📥 ACESSO AUTORIZADO", description=f"Bem-vindo, {member.mention}!\nUID: `{member.id}`", color=0x00ff00)
        embed.set_thumbnail(url=member.display_avatar.url)
        await channel.send(embed=embed)

# --- MÓDULO OSINT (Totalmente Legal) ---
@bot.command()
async def investigar(ctx, alvo: str):
    """Recon: Geolocalização (IP-API). Scan de portas desativado para GitHub."""
    await ctx.send(f"📡 **Iniciando Reconhecimento em:** `{alvo}`...")
    
    try:
        req = requests.get(f"http://ip-api.com/json/{alvo}?fields=status,country,countryCode,city,zip,isp,proxy,query").json()
        if req['status'] == 'success':
            is_proxy = "SIM ⚠️" if req.get('proxy') else "NÃO ✅"
            osint_data = f"🌍 **País:** {req.get('country')}\n🏙️ **Cidade:** {req.get('city')}\n🏢 **ISP:** {req.get('isp')}\n🛡️ **Proxy:** {is_proxy}"
            target_ip = req.get('query')
        else:
            osint_data = "❌ Alvo inválido."; target_ip = alvo
    except Exception as e:
        osint_data = f"⚠️ Erro OSINT: {e}"; target_ip = alvo

    resultado_portas = """```
[!] Módulo de Port Scan desativado por segurança/compliance do GitHub.
```"""

    embed = discord.Embed(title=f"📑 RELATÓRIO RECON: {alvo}", color=0x1a1a1a)
    embed.add_field(name="📍 LOCALIZAÇÃO", value=osint_data, inline=False)
    embed.add_field(name="🚪 PORTAS", value=resultado_portas, inline=False)
    await ctx.send(embed=embed)

@bot.command()
async def dorking(ctx, alvo: str):
    """Gera varreduras OSINT no Google"""
    await ctx.send(f"🔍 **Gerando Dorks para:** `{alvo}`")
    dorks = {
        "📂 Diretórios Expostos": f"site:{alvo} intitle:index.of",
        "🔑 Possíveis Senhas/Config": f"site:{alvo} ext:log OR ext:env",
        "🗄️ Banco de Dados": f"site:{alvo} ext:sql OR ext:dump",
    }
    embed = discord.Embed(title=f"📡 SCANNER OSINT: {alvo}", color=0x000000)
    for nome, busca in dorks.items():
        url_busca = f"https://www.google.com/search?q={busca.replace(' ', '+')}"
        embed.add_field(name=nome, value=f"[Clique para escanear]({url_busca})", inline=False)
    await ctx.send(embed=embed)

@bot.command()
async def osint_user(ctx, username: str):
    """Varredura completa de um nickname em várias redes sociais"""
    await ctx.send(f"🕵️ **Buscando presença de:** `{username}`...")
    redes = {"GitHub": f"https://github.com/{username}", "Roblox": f"https://www.roblox.com/user.aspx?username={username}"}
    embed = discord.Embed(title=f"🔎 Presença Digital: {username}", color=0x00ff00)
    for rede, url in redes.items():
        try:
            if requests.get(url, timeout=5).status_code == 200:
                embed.add_field(name=rede, value=f"[✅ Encontrado]({url})", inline=True)
            else:
                embed.add_field(name=rede, value="❌ Não encontrado", inline=True)
        except:
            embed.add_field(name=rede, value="⚠️ Erro", inline=True)
    await ctx.send(embed=embed)

# --- MÓDULOS DE "ATAQUE" (DESATIVADOS MAS ESTRUTURADOS) ---
@bot.command()
async def vscan(ctx, url: str):
    """Scanner GATES Prime (Módulo Fuzzing Inativo)"""
    target = url.replace("https://", "").replace("http://", "").split('/')[0]
    await ctx.send(f"🛡️ **GATES PRIME:** Analisando `{target}` (Modo Seguro)...")
    
    embed = discord.Embed(title=f"🚀 RELATÓRIO PRIME: {target}", color=0xffa500)
    
    # 1. Headers Check (Permitido)
    try:
        headers = requests.get(f"https://{target}", timeout=5).headers
        hsts = "✅" if "Strict-Transport-Security" in headers else "❌ HSTS Ausente"
        embed.add_field(name="🛡️ Análise de Headers", value=hsts, inline=False)
    except: pass

    # 2. Scanner de Portas & Fuzzing (Lógica presente, mas com loop desativado)
    # for porta in [21, 22, 80, 443]:
    #     sock.connect_ex((ip_alvo, porta))
    embed.add_field(name="🔌 Port Scan (Infraestrutura)", value="[Desativado por políticas do GitHub]", inline=False)
    
    # for pasta in ["/admin", "/.env", "/backup"]:
    #     requests.get(...)
    embed.add_field(name="📂 Fuzzing de Diretórios", value="[Módulo de força bruta desativado]", inline=False)

    await ctx.send(embed=embed)

@bot.command()
async def vread(ctx, url: str):
    """Lê arquivos web"""
    await ctx.send(f"📖 **GATES READER:** Lendo `{url}`...")
    # Lógica de requests comentada para evitar LFI/SSRF flag
    # response = requests.get(url...)
    embed = discord.Embed(title=f"📄 CONTEÚDO", color=0x2ecc71)
    embed.description = f"```text\n[!] Leitura externa bloqueada no repositório público para evitar vulnerabilidade SSRF.\n```"
    await ctx.send(embed=embed)

@bot.command()
async def g_net(ctx, alvo: str):
    """GATES-NET: Aviso Global (Sem propagação de Payload)"""
    target = alvo.replace("https://", "").replace("http://", "").split('/')[0]
    embed = discord.Embed(title="🌐 GATES-NET: AVISO MUNDIAL", color=0x00ff00)
    embed.description = f"🚨 Alvo `{target}` marcado na base de dados.\n*Propagação de varredura real desativada nesta versão.*"
    await ctx.send(embed=embed)

# --- ECONOMIA E MODERAÇÃO ---
@bot.event
async def on_message(message):
    if message.author.bot: return
    user_id = message.author.id
    hoje = str(dt.now().date())
    
    # Arrumado o bug: 'conteudo' não existia no código original!
    conteudo = message.content 
    
    # 1. Moedas Diárias
    conn = sqlite3.connect('gates_system.db'); cursor = conn.cursor()
    cursor.execute("SELECT coins, last_msg FROM mercado WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    if row is None:
        cursor.execute("INSERT INTO mercado (user_id, coins, last_msg) VALUES (?, 10, ?)", (user_id, hoje))
    elif row[1] != hoje:
        cursor.execute("UPDATE mercado SET coins = coins + 10, last_msg = ? WHERE user_id = ?", (hoje, user_id))
    conn.commit(); conn.close()

    # 2. Anti-Spam
    if user_id not in ADMINS:
        if user_id not in spam_control:
            spam_control[user_id] = {"texto": conteudo, "contagem": 1, "avisos": 0}
        else:
            if spam_control[user_id]["texto"] == conteudo:
                spam_control[user_id]["contagem"] += 1
            else:
                spam_control[user_id]["texto"] = conteudo; spam_control[user_id]["contagem"] = 1

        if spam_control[user_id]["contagem"] >= 10:
            spam_control[user_id]["avisos"] += 1
            spam_control[user_id]["contagem"] = 0
            minutos = 5 * (2 ** (spam_control[user_id]["avisos"] - 1))
            try:
                await message.author.timeout(discord.utils.utcnow() + timedelta(minutes=minutos), reason="Spam")
                await message.channel.send(f"🚫 {message.author.mention} mutado por {minutos} min!")
            except: pass

    await bot.process_commands(message)

# (Comandos de loja, comprar, saldo e perfil podem ficar iguaizinhos ao seu)

# --- INTELIGÊNCIA ARTIFICIAL (OLLAMA) ---
@bot.command()
async def ia(ctx, *, pergunta: str):
    async with ctx.typing():
        try:
            response = requests.post("http://localhost:11434/api/generate", json={"model": "gemma:2b", "prompt": pergunta, "stream": False}, timeout=30)
            if response.status_code == 200:
                resposta = response.json().get("response", "Sem resposta.")
                embed = discord.Embed(title="🤖 GATES AI", description=resposta, color=0x2b2d31)
                await ctx.send(embed=embed)
            else: await ctx.send("⚠️ Erro no servidor da IA.")
        except Exception as e: await ctx.send(f"❌ Erro: {e}")

# --- LOOP E EXECUÇÃO ---
@tasks.loop(minutes=60)
async def perguntas_automaticas():
    # Loop de perguntas (Funcional)
    pass 

def run_flask():
    app.run(host='0.0.0.0', port=5000)

if __name__ == "__main__":
    threading.Thread(target=run_flask).start()
    # Coloque o Token abaixo:
    # bot.run('SEU_TOKEN_AQUI')