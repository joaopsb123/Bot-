import discord

from discord.ext import commands

from datetime import datetime

import os

import json

import urllib.request

import urllib.parse

from dotenv import load_dotenv

load_dotenv()

# Configuração do Firebase (URL direta do Realtime Database)

FIREBASE_URL = "https://bot-discord-4d74d-default-rtdb.firebaseio.com"

DAILY_AMOUNT = 100

intents = discord.Intents.default()

intents.message_content = True

bot = commands.Bot(command_prefix='!', intents=intents, help_command=None)

SITE_URL = "https://juliab-six.vercel.app/"

# ========== FUNÇÕES DO FIREBASE (sem Admin SDK) ==========

def firebase_get(path):

    """Buscar dados do Firebase"""

    try:

        url = f"{FIREBASE_URL}/{path}.json"

        response = urllib.request.urlopen(url)

        data = response.read().decode()

        return json.loads(data) if data != 'null' else None

    except:

        return None

def firebase_put(path, data):

    """Salvar dados no Firebase"""

    try:

        url = f"{FIREBASE_URL}/{path}.json"

        json_data = json.dumps(data).encode()

        req = urllib.request.Request(url, data=json_data, method='PUT')

        req.add_header('Content-Type', 'application/json')

        urllib.request.urlopen(req)

        return True

    except Exception as e:

        print(f"Erro Firebase: {e}")

        return False

def firebase_patch(path, data):

    """Atualizar dados no Firebase"""

    try:

        url = f"{FIREBASE_URL}/{path}.json"

        json_data = json.dumps(data).encode()

        req = urllib.request.Request(url, data=json_data, method='PATCH')

        req.add_header('Content-Type', 'application/json')

        urllib.request.urlopen(req)

        return True

    except:

        return False

# ========== FUNÇÕES DO BANCO ==========

def get_user(user_id, username=None):

    """Buscar ou criar usuário"""

    user = firebase_get(f"users/{user_id}")

    

    if not user and username:

        user_data = {

            'username': username,

            'balance': 0,

            'last_daily': None,

            'total_earned': 0,

            'daily_streak': 0,

            'created_at': datetime.now().isoformat()

        }

        firebase_put(f"users/{user_id}", user_data)

        return user_data

    

    return user

def get_balance(user_id):

    """Pegar saldo do usuário"""

    user = get_user(user_id)

    return user.get('balance', 0) if user else 0

def get_top_users(limit=10):

    """Pegar ranking de usuários"""

    users = firebase_get("users")

    if not users:

        return []

    

    users_list = []

    for user_id, user_data in users.items():

        if user_data and user_data.get('username'):

            users_list.append({

                'username': user_data['username'],

                'balance': user_data.get('balance', 0)

            })

    

    users_list.sort(key=lambda x: x['balance'], reverse=True)

    return users_list[:limit]

def can_claim_daily(user_id):

    """Verificar se pode resgatar daily"""

    user = get_user(user_id)

    if not user or not user.get('last_daily'):

        return True

    

    try:

        last_daily = datetime.fromisoformat(user['last_daily'])

        time_diff = datetime.now() - last_daily

        return time_diff.total_seconds() >= 86400

    except:

        return True

def claim_daily(user_id):

    """Processar resgate diário"""

    user = get_user(user_id)

    now = datetime.now()

    

    if not user:

        return 0, 0

    

    # Calcular streak

    if user.get('last_daily'):

        try:

            last = datetime.fromisoformat(user['last_daily'])

            hours_since = (now - last).total_seconds() / 3600

            if hours_since < 48:

                streak = user.get('daily_streak', 0) + 1

            else:

                streak = 1

        except:

            streak = 1

    else:

        streak = 1

    

    # Calcular bônus (até 70%)

    bonus = 1.0 + (min(streak, 7) * 0.1)

    amount = int(DAILY_AMOUNT * bonus)

    

    # Atualizar usuário

    user['balance'] = user.get('balance', 0) + amount

    user['last_daily'] = now.isoformat()

    user['daily_streak'] = streak

    user['total_earned'] = user.get('total_earned', 0) + amount

    

    firebase_put(f"users/{user_id}", user)

    

    return amount, streak

# ========== COMANDOS DO BOT ==========

@bot.event

async def on_ready():

    print(f'✅ Bot conectado como {bot.user}')

    print(f'🌐 Site: {SITE_URL}')

    await bot.change_presence(activity=discord.Game(name='🌐 Acesse o site!'))

@bot.command(name='saldo')

async def saldo(ctx, member: discord.Member = None):

    if member is None:

        member = ctx.author

    

    get_user(str(member.id), member.name)

    balance = get_balance(str(member.id))

    

    embed = discord.Embed(

        title=f"💰 Saldo de {member.name}",

        description=f"**{balance}** moedas",

        color=discord.Color.blue()

    )

    embed.set_footer(text=f"🌐 Resgate em: {SITE_URL}")

    await ctx.send(embed=embed)

@bot.command(name='top')

async def top(ctx):

    top_users = get_top_users(10)

    

    embed = discord.Embed(

        title="🏆 Ranking Global",

        color=discord.Color.gold()

    )

    

    if not top_users:

        embed.description = "Nenhum usuário no ranking ainda!"

    else:

        ranking = ""

        for i, user in enumerate(top_users, 1):

            medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."

            ranking += f"{medal} **{user['username']}** - {user['balance']} moedas\n"

        

        embed.description = ranking

    

    embed.set_footer(text=f"🌐 Resgate em: {SITE_URL}")

    await ctx.send(embed=embed)

@bot.command(name='site')

async def site(ctx):

    embed = discord.Embed(

        title="🌐 Site de Resgate",

        description=f"Acesse para resgatar suas moedas diárias!",

        color=discord.Color.purple()

    )

    embed.add_field(name="📱 Link", value=SITE_URL, inline=False)

    await ctx.send(embed=embed)

@bot.command(name='daily')

async def daily(ctx):

    """Comando de resgate (redireciona para o site)"""

    embed = discord.Embed(

        title="❌ Resgate apenas pelo site!",

        description=f"O resgate diário é feito **exclusivamente** pelo site.",

        color=discord.Color.red()

    )

    embed.add_field(name="🌐 Link", value=SITE_URL, inline=False)

    embed.add_field(name="💡 Motivo", value="Para ter bônus de streak e interface mais amigável!", inline=False)

    await ctx.send(embed=embed)

@bot.command(name='ajuda')

async def ajuda(ctx):

    embed = discord.Embed(

        title="📚 Comandos do Bot",

        description="Lista de comandos disponíveis:",

        color=discord.Color.purple()

    )

    embed.add_field(name="!saldo", value="Ver seu saldo", inline=False)

    embed.add_field(name="!saldo @user", value="Ver saldo de outro usuário", inline=False)

    embed.add_field(name="!top", value="Ver ranking dos mais ricos", inline=False)

    embed.add_field(name="!site", value="Link do site de resgate", inline=False)

    embed.add_field(name="!daily", value="Informações sobre resgate", inline=False)

    embed.set_footer(text=f"🌐 Resgate em: {SITE_URL}")

    await ctx.send(embed=embed)

# ========== INICIAR BOT ==========

if __name__ == "__main__":

    token = os.getenv('DISCORD_TOKEN')

    if not token:

        print("❌ Token não encontrado! Configure a variável DISCORD_TOKEN")

    else:

        bot.run(token)