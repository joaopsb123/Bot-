import firebase_admin

from firebase_admin import credentials, db

from datetime import datetime, timedelta

import json

from config import FIREBASE_CONFIG, DAILY_AMOUNT

class Database:

    def __init__(self):

        try:

            # Inicializar Firebase sem credenciais (modo de desenvolvimento)

            if not firebase_admin._apps:

                # Usar configuração direta

                firebase_admin.initialize_app(options={

                    'databaseURL': FIREBASE_CONFIG['databaseURL'],

                    'projectId': FIREBASE_CONFIG['projectId']

                })

            self.ref = db.reference('/')

            print("✅ Conectado ao Firebase!")

            print(f"📁 Projeto: {FIREBASE_CONFIG['projectId']}")

        except Exception as e:

            print(f"❌ Erro ao conectar Firebase: {e}")

            print("💡 Verifique se o Realtime Database está ativado!")

    

    def get_user(self, user_id, username=None):

        try:

            user_ref = self.ref.child(f'users/{user_id}')

            user = user_ref.get()

            

            if not user and username:

                user_data = {

                    'username': username,

                    'balance': 0,

                    'last_daily': None,

                    'total_earned': 0,

                    'daily_streak': 0,

                    'created_at': datetime.now().isoformat()

                }

                user_ref.set(user_data)

                return user_data

            

            return user

        except Exception as e:

            print(f"❌ Erro get_user: {e}")

            return None

    

    def can_claim_daily(self, user_id):

        user = self.get_user(user_id)

        if not user or not user.get('last_daily'):

            return True

        

        try:

            last_daily = datetime.fromisoformat(user['last_daily'])

            time_diff = datetime.now() - last_daily

            return time_diff.total_seconds() >= 86400

        except:

            return True

    

    def claim_daily(self, user_id):

        user = self.get_user(user_id)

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

        

        # Calcular bônus

        bonus = 1.0 + (min(streak, 7) * 0.1)

        amount = int(DAILY_AMOUNT * bonus)

        

        # Atualizar usuário

        user_ref = self.ref.child(f'users/{user_id}')

        user_ref.update({

            'balance': user.get('balance', 0) + amount,

            'last_daily': now.isoformat(),

            'daily_streak': streak,

            'total_earned': user.get('total_earned', 0) + amount

        })

        

        # Registrar transação

        self.ref.child(f'transactions/{user_id}/{now.timestamp()}').set({

            'amount': amount,

            'type': 'daily',

            'timestamp': now.isoformat(),

            'description': f'Resgate diário (Streak: {streak})'

        })

        

        return amount, streak

    

    def get_balance(self, user_id):

        user = self.get_user(user_id)

        return user.get('balance', 0) if user else 0

    

    def get_top_users(self, limit=10):

        try:

            users_ref = self.ref.child('users').get()

            if not users_ref:

                return []

            

            users_list = []

            for user_id, user_data in users_ref.items():

                if user_data and user_data.get('username'):

                    users_list.append({

                        'username': user_data['username'],

                        'balance': user_data.get('balance', 0)

                    })

            

            # Ordenar por saldo

            users_list.sort(key=lambda x: x['balance'], reverse=True)

            return users_list[:limit]

        except Exception as e:

            print(f"❌ Erro get_top_users: {e}")

            return []

    

    def update_username(self, user_id, username):

        try:

            self.ref.child(f'users/{user_id}/username').set(username)

            return True

        except:

            return False

    

    def get_time_until_daily(self, user_id):

        user = self.get_user(user_id)

        if not user or not user.get('last_daily'):

            return 0

        

        try:

            last_daily = datetime.fromisoformat(user['last_daily'])

            next_daily = last_daily + timedelta(days=1)

            time_left = next_daily - datetime.now()

            return max(0, time_left.total_seconds())

        except:

            return 0