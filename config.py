import os

from dotenv import load_dotenv

load_dotenv()

# Discord

DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')

# Firebase - Configuração direta (mais simples)

FIREBASE_CONFIG = {

    "apiKey": "AIzaSyDJ_FRnNVJYOPbKUQZpx43WgYmqA-u-CB0",

    "authDomain": "bot-discord-4d74d.firebaseapp.com",

    "projectId": "bot-discord-4d74d",

    "storageBucket": "bot-discord-4d74d.firebasestorage.app",

    "messagingSenderId": "514594475218",

    "appId": "1:514594475218:web:e0bb790ab1cea3b4ef310b",

    "databaseURL": "https://bot-discord-4d74d-default-rtdb.firebaseio.com/"  # URL do Realtime Database

}

# Configurações

DAILY_AMOUNT = 100