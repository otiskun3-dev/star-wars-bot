import discord
from discord.ext import commands, tasks
import aiosqlite
import datetime
import math
from collections import defaultdict
import random
import os


# Importar cartões TCG de um arquivo separado
# O código original tinha TCG_CARDS_DATABASE e funções relacionadas definidas diretamente em main.py
# O novo código os importa do módulo 'tcg_cards' e especifica o novo TCG_DB_PATH
from tcg_cards import (
    TCG_CARDS_DATABASE,
    get_card_by_id,
    get_cards_by_rarity,
    get_all_cards,
    get_all_card_ids,
    get_cards_by_rarity_and_variant,
    get_available_variant_cards,
    check_variant_availability,
    get_variant_limit,
    BOOSTER_DROP_RATES,
    VARIANT_DROP_RATES,
    VARIANT_LIMITS,
    BOOSTER_PRICE,
    CARDS_PER_BOOSTER
)

intents = discord.Intents.default()
intents.messages = True
intents.message_content = True

bot = commands.Bot(command_prefix='!', intents=intents, help_command=None)

# Separate database paths
DB_PATH = "starwars_rp.db"  # Main RP database
TCG_DB_PATH = "tcg_database.db"  # Separate TCG database

shop_items = [
    # (item_name, category, max_stock, user_limit, price, durability)
    ("E-11 Blaster Rifle", "Arma", 5, None, 500, 3),
    ("Pistolas Comuns", "Arma", 10, None, 100, 5),
    ("Pistolas Aprimoradas", "Arma", 6, None, 500, 3),
    ("Metralhadora Padrão", "Arma", 5, None, 1200, 3),
    ("Alpha Arc Metralhadora", "Arma", 4, None, 1500, 3),
    ("Sniper sem Mira", "Arma", 3, None, 3000, 2),
    ("Sniper com Mira", "Arma", 2, None, 3700, 2),
    ("Blaster Rifle com Lâmina", "Arma", 2, None, 2800, 3),
    ("Scatter Gun", "Arma", 4, None, 1700, 3),
    ("DP-23 Shotgun", "Arma", 2, None, 1700, 3),
    ("M-5 ARC Trooper Blaster", "Arma", 2, None, 3700, 3),
    ("Z-6 Rotary Blaster (Minigun)", "Arma", 2, 1, 5000, 2),
    ("Bazuca", "Arma", 2, 1, 5000, 0),
    ("DLT-19", "Arma", 2, None, 4000, 3),
    ("RT-97C Heavy Blaster Rifle", "Arma", 2, 1, 5000, 3),
    ("Blaster Rifle DC-17m", "Arma", 2, None, 3700, 3),
    ("DC-17m Interchangeable", "Arma", 1, None, 8000, 4),

    ("Healing Gun", "Suporte", 6, None, 1500, 2),
    ("Shield", "Suporte", 3, 1, 6500, 2),
    ("Electrostaff", "Suporte", 5, None, 1800, 5),
    ("Flamethrower", "Suporte", 2, 1, 3700, 3),
    ("Granada de Fragmentação", "Suporte", 10, 3, 750, 0),
    ("Granada de Fumaça", "Suporte", 10, 3, 750, 0),
    ("Granada de Luz", "Suporte", 8, 3, 800, 0),
    ("Granada de Veneno", "Suporte", 6, 2, 1000, 0),
    ("Morteiro", "Suporte", 2, None, 4500, 2),

    ("Drone de Reconhecimento", "Tático", 3, 1, 3500, 2),
    ("Rádio", "Tático", 10, None, 1250, 3),
    ("Jetpack", "Tático", 2, 1, 6000, 3),
    ("Modificações no capacete ou Droids", "Tático", 2, 1, 6000, 3),
    ("Comunicação cortada", "Tático", 4, None, 3500, 0),
    ("Camada de Camuflagem", "Tático", 2, 1, 7000, 2),
    ("Sorte da Força", "Tático", 2, 1, 5450, 0),
    ("Câmera de Vigilância", "Tático", 4, 1, 3500, 0),

    ("Combustível jetpack (1L)", "Extra", 8, 3, 1350, 0),
    ("Carteira de Especialista", "Extra", 2, 1, 4000, 6),
    ("Carteira de Piloto", "Extra", 2, 1, 5000, 3),
    ("Carteira de Especialista Médico", "Extra", 2, 1, 3700, 3),

    # Materiais (só podem ser vendidos, não comprados)
    ("Sucatas", "Material", 0, None, 100, 0),
    ("Cristal de Foco", "Material", 0, None, 350, 0),
    ("Dedlanita", "Material", 0, None, 600, 0),
    # Beskar removido

    # Itens Consumíveis (serão movidos para Ferramentas)
    # ("Broca Lvl 0", "Consumíveis", 999, None, 350, 3),
    # ("Broca Lvl 1", "Consumíveis", 999, None, 850, 6),
    # ("Broca Lvl 2", "Consumíveis", 999, None, 1500, 10),
    # ("Broca Lvl 3", "Consumíveis", 999, None, 2500, 15),
    # ("Broca Lvl 4", "Consumíveis", 999, None, 4000, 22),
    # ("Broca Lvl 5", "Consumíveis", 999, None, 6000, 30),
    # ("Broca Lvl 6", "Consumíveis", 999, None, 8500, 40),
    # ("Broca Lvl 7", "Consumíveis", 999, None, 12000, 55),

    # Ferramentas (brocas)
    ("Broca Lvl 0", "Ferramentas", 999, None, 350, 3),
    ("Broca Lvl 1", "Ferramentas", 999, None, 850, 6),
    ("Broca Lvl 2", "Ferramentas", 999, None, 1500, 10),
    ("Broca Lvl 3", "Ferramentas", 999, None, 2500, 15),
    ("Broca Lvl 4", "Ferramentas", 999, None, 4000, 22),
    ("Broca Lvl 5", "Ferramentas", 999, None, 6000, 30),
    ("Broca Lvl 6", "Ferramentas", 999, None, 8500, 40),
    ("Broca Lvl 7", "Ferramentas", 999, None, 12000, 55),
]

# ==========================
# FUNÇÕES AUXILIARES
# ==========================

def is_admin():
    async def predicate(ctx):
        return ctx.author.guild_permissions.administrator
    return commands.check(predicate)

def is_faction_manager():
    async def predicate(ctx):
        # Verificar se é admin
        if ctx.author.guild_permissions.administrator:
            return True

        # Verificar se tem roles específicas
        allowed_roles = ["Staff", "Líder", "Vice-Líder", "Lider", "Vice-Lider"]
        user_roles = [role.name for role in ctx.author.roles]

        return any(role in allowed_roles for role in user_roles)

    return commands.check(predicate)

# ==========================
# BANCO DE DADOS E INICIALIZAÇÃO
# ==========================

@bot.event
async def on_ready():
    print(f"Bot online como {bot.user}")
    await init_main_db()
    await init_tcg_db()
    if not restock_shop.is_running():
        restock_shop.start()

@bot.event
async def on_disconnect():
    print("Bot desconectado!")

@bot.event
async def on_resumed():
    print("Bot reconectado!")

@bot.event
async def on_error(event, *args, **kwargs):
    import traceback
    print(f"Erro no evento {event}:")
    traceback.print_exc()

async def init_main_db():
    """Inicializar database principal (RP)"""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                credits INTEGER DEFAULT 0,
                last_daily TEXT
            )
        ''')

        await db.execute('''
            CREATE TABLE IF NOT EXISTS presence_counter (
                user_id INTEGER PRIMARY KEY,
                total_presences INTEGER DEFAULT 0
            )
        ''')

        await db.execute('''
            CREATE TABLE IF NOT EXISTS inventory (
                inventory_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                item_name TEXT,
                category TEXT,
                durability INTEGER,
                repair_count INTEGER DEFAULT 0
            )
        ''')

        await db.execute('''
            CREATE TABLE IF NOT EXISTS weekly_tracking (
                user_id INTEGER,
                week TEXT,
                weapons_bought INTEGER DEFAULT 0,
                support_bought INTEGER DEFAULT 0,
                tactical_bought INTEGER DEFAULT 0,
                PRIMARY KEY (user_id, week)
            )
        ''')

        await db.execute('''
            CREATE TABLE IF NOT EXISTS shop_stock (
                item_name TEXT PRIMARY KEY,
                current_stock INTEGER,
                max_stock INTEGER,
                category TEXT,
                price INTEGER,
                durability INTEGER,
                user_limit INTEGER
            )
        ''')

        await db.execute('''
            CREATE TABLE IF NOT EXISTS profiles (
                user_id INTEGER PRIMARY KEY,
                bio TEXT DEFAULT '',
                title TEXT DEFAULT '',
                color INTEGER DEFAULT 0x00ff00,
                favorite_weapon TEXT DEFAULT '',
                faction TEXT DEFAULT ''
            )
        ''')

        await db.execute('''
            CREATE TABLE IF NOT EXISTS rankings (
                user_id INTEGER,
                rank_type TEXT,
                wins INTEGER DEFAULT 0,
                PRIMARY KEY (user_id, rank_type)
            )
        ''')

        await db.execute('''
            CREATE TABLE IF NOT EXISTS contraband_market (
                listing_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                item_name TEXT,
                category TEXT,
                durability INTEGER,
                original_price INTEGER,
                asking_price INTEGER,
                sucatas INTEGER DEFAULT 0,
                cristal_foco INTEGER DEFAULT 0,
                dedlanita INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        await db.execute('''
            CREATE TABLE IF NOT EXISTS materials (
                user_id INTEGER PRIMARY KEY,
                sucatas INTEGER DEFAULT 0,
                cristal_foco INTEGER DEFAULT 0,
                dedlanita INTEGER DEFAULT 0
            )
        ''')

        await db.execute('''
            CREATE TABLE IF NOT EXISTS mining_cooldown (
                user_id INTEGER PRIMARY KEY,
                last_mining TIMESTAMP
            )
        ''')

        await db.execute('''
            CREATE TABLE IF NOT EXISTS equipped_drills (
                user_id INTEGER PRIMARY KEY,
                inventory_id INTEGER,
                drill_name TEXT,
                FOREIGN KEY (inventory_id) REFERENCES inventory (inventory_id)
            )
        ''')

        await db.execute('''
            CREATE TABLE IF NOT EXISTS faction_treasury (
                faction_name TEXT PRIMARY KEY,
                credits INTEGER DEFAULT 0,
                sucatas INTEGER DEFAULT 0,
                cristal_foco INTEGER DEFAULT 0,
                dedlanita INTEGER DEFAULT 0
            )
        ''')

        await db.execute('''
            CREATE TABLE IF NOT EXISTS faction_inventory (
                inventory_id INTEGER PRIMARY KEY AUTOINCREMENT,
                faction_name TEXT,
                item_name TEXT,
                category TEXT,
                durability INTEGER,
                repair_count INTEGER DEFAULT 0
            )
        ''')

        # Verificar e adicionar itens faltantes no estoque
        for item in shop_items:
            # Certifique-se de que o Beskar não seja inserido
            if item[0] != "Beskar":
                cursor = await db.execute("SELECT COUNT(*) FROM shop_stock WHERE item_name = ?", (item[0],))
                exists = (await cursor.fetchone())[0]
                
                if exists == 0:
                    await db.execute('''
                        INSERT INTO shop_stock (item_name, current_stock, max_stock, category, price, durability, user_limit)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (item[0], item[2], item[2], item[1], item[4], item[5], item[3]))

        # Inicializar facções se vazias
        factions = ["República", "Império", "Separatistas", "Resistência", "Primeira Ordem", "Jedi", "Sith", "Mandalorianos", "Neutro"]
        for faction in factions:
            await db.execute('''
                INSERT OR IGNORE INTO faction_treasury (faction_name, credits, sucatas, cristal_foco, dedlanita)
                VALUES (?, 0, 0, 0, 0)
            ''', (faction,))

        await db.commit()

async def init_tcg_db():
    """Inicializar database TCG separada"""
    async with aiosqlite.connect(TCG_DB_PATH) as db:
        await db.execute('''
            CREATE TABLE IF NOT EXISTS tcg_collection (
                collection_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                card_id TEXT,
                quantity INTEGER DEFAULT 1,
                acquired_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, card_id)
            )
        ''')

        await db.execute('''
            CREATE TABLE IF NOT EXISTS tcg_trades (
                trade_id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender_id INTEGER,
                receiver_id INTEGER,
                sender_card_id TEXT,
                receiver_card_id TEXT,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        await db.execute('''
            CREATE TABLE IF NOT EXISTS tcg_sales (
                sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
                seller_id INTEGER,
                card_id TEXT,
                price_cg INTEGER,
                status TEXT DEFAULT 'available',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        await db.commit()


# ==========================
# HELPER FUNCTIONS FOR CG SYNC
# ==========================

async def add_credits_to_user(user_id, amount):
    """Adicionar créditos ao usuário no database principal"""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('''
            INSERT INTO users (user_id, credits) VALUES (?, ?)
            ON CONFLICT(user_id) DO UPDATE SET credits = credits + ?
        ''', (user_id, amount, amount))
        await db.commit()

async def remove_credits_from_user(user_id, amount):
    """Remover créditos do usuário no database principal"""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT credits FROM users WHERE user_id = ?", (user_id,))
        row = await cursor.fetchone()
        current_credits = row[0] if row else 0

        if current_credits >= amount:
            new_credits = current_credits - amount
            await db.execute("UPDATE users SET credits = ? WHERE user_id = ?", (new_credits, user_id))
            await db.commit()
            return True
        return False

async def get_user_credits(user_id):
    """Obter créditos do usuário"""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT credits FROM users WHERE user_id = ?", (user_id,))
        row = await cursor.fetchone()
        return row[0] if row else 0

# ==========================
# REABASTECER LOJA SEMANALMENTE
# ==========================

@tasks.loop(hours=168)
async def restock_shop():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE shop_stock SET current_stock = max_stock")
        await db.commit()
    print("🔄 Loja reabastecida automaticamente!")

# ==========================
# COMANDO DIÁRIO (presença)
# ==========================

@bot.command(name="presença")
async def presença(ctx):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT last_daily, credits FROM users WHERE user_id = ?", (ctx.author.id,))
        row = await cursor.fetchone()

        # Buscar total de presenças
        cursor = await db.execute("SELECT total_presences FROM presence_counter WHERE user_id = ?", (ctx.author.id,))
        presence_row = await cursor.fetchone()
        total_presences = presence_row[0] if presence_row else 0

        now = datetime.datetime.utcnow()
        can_claim = True

        if row:
            last_daily = row[0]
            credits = row[1]
            if last_daily:
                last_daily_dt = datetime.datetime.fromisoformat(last_daily)
                delta = now - last_daily_dt
                if delta.total_seconds() < 86400:
                    can_claim = False
                    time_left = 86400 - delta.total_seconds()
                    h, m = divmod(time_left // 60, 60)
                    await ctx.send(f"⏳ Você já marcou sua presença do treino de hoje. Aguarde {int(h)}h {int(m)}m para resgatar novamente.\n📊 **Total de presenças marcadas:** {total_presences}")
                    return
        else:
            credits = 0

        if can_claim:
            new_credits = credits + 100
            new_total_presences = total_presences + 1
            now_iso = now.isoformat()

            await db.execute('''
                INSERT INTO users (user_id, credits, last_daily)
                VALUES (?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET credits = excluded.credits, last_daily = excluded.last_daily
            ''', (ctx.author.id, new_credits, now_iso))

            await db.execute('''
                INSERT INTO presence_counter (user_id, total_presences)
                VALUES (?, ?)
                ON CONFLICT(user_id) DO UPDATE SET total_presences = excluded.total_presences
            ''', (ctx.author.id, new_total_presences))

            await db.commit()
            await ctx.send(f"🎉 Você resgatou 100 Créditos Galácticos! Seu saldo agora é {new_credits} CG.\n📊 **Total de presenças marcadas:** {new_total_presences}")

# ==========================
# VER SALDO
# ==========================

@bot.command(name="saldo")
async def saldo(ctx, member: discord.Member = None):
    target = member or ctx.author

    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT credits FROM users WHERE user_id = ?", (target.id,))
        row = await cursor.fetchone()
        credits = row[0] if row else 0

        # Buscar materiais
        cursor = await db.execute("SELECT sucatas, cristal_foco, dedlanita FROM materials WHERE user_id = ?", (target.id,))
        materials = await cursor.fetchone()

        if materials:
            sucatas, cristal_foco, dedlanita = materials
        else:
            sucatas, cristal_foco, dedlanita = 0, 0, 0

    if target == ctx.author:
        await ctx.send(f"💰 {target.name}, você tem {credits} Créditos Galácticos.\n"
                       f"🔧 Materiais: Sucatas: {sucatas}, Cristal de Foco: {cristal_foco}, Dedlanita: {dedlanita}")
    else:
        await ctx.send(f"💰 {target.name} possui {credits} Créditos Galácticos.\n"
                       f"🔧 Materiais: Sucatas: {sucatas}, Cristal de Foco: {cristal_foco}, Dedlanita: {dedlanita}")

# ==========================
# LOJA COM INTERAÇÃO (botões para categorias)
# ==========================

from discord.ui import View, Button

class ItemSelectionView(View):
    def __init__(self, ctx, matches, quantity):
        super().__init__(timeout=60)
        self.ctx = ctx
        self.matches = matches  # Lista de tuplas com dados dos itens
        self.quantity = quantity
        
        # Adicionar botões numerados baseado no número de matches (máximo 10)
        for i in range(min(len(matches), 10)):
            button = Button(
                label=str(i + 1),
                style=discord.ButtonStyle.primary,
                custom_id=f"select_{i}"
            )
            button.callback = self.create_callback(i)
            self.add_item(button)
            
        # Adicionar botão de cancelar
        cancel_button = Button(
            label="❌ Cancelar",
            style=discord.ButtonStyle.danger,
            custom_id="cancel"
        )
        cancel_button.callback = self.cancel_callback
        self.add_item(cancel_button)
    
    def create_callback(self, index):
        async def callback(interaction):
            if interaction.user.id != self.ctx.author.id:
                await interaction.response.send_message("Esta não é sua seleção!", ephemeral=True)
                return
            
            # Pegar o item selecionado
            selected_match = self.matches[index]
            stock, price, durability, user_limit, category, item_name = selected_match
            
            # Executar a lógica de compra
            await self.process_purchase(interaction, item_name, stock, price, durability, user_limit, category)
        
        return callback
    
    async def cancel_callback(self, interaction):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Esta não é sua seleção!", ephemeral=True)
            return
        
        embed = discord.Embed(
            title="❌ Compra Cancelada",
            description="A seleção foi cancelada.",
            color=0xff0000
        )
        await interaction.response.edit_message(embed=embed, view=None)
    
    async def process_purchase(self, interaction, item_name, stock, price, durability, user_limit, category):
        async with aiosqlite.connect(DB_PATH) as db:
            # Verificar se ainda há estoque (pode ter mudado)
            cursor = await db.execute("SELECT current_stock FROM shop_stock WHERE item_name = ?", (item_name,))
            current_stock_check = await cursor.fetchone()
            
            if not current_stock_check or current_stock_check[0] < self.quantity:
                embed = discord.Embed(
                    title="❌ Estoque Insuficiente",
                    description=f"O estoque de {item_name} mudou. Estoque atual: {current_stock_check[0] if current_stock_check else 0}",
                    color=0xff0000
                )
                await interaction.response.edit_message(embed=embed, view=None)
                return
            
            # Verificar materiais não podem ser comprados
            if category == "Material":
                embed = discord.Embed(
                    title="❌ Item Não Comprável",
                    description="Materiais não podem ser comprados diretamente! Use `!minerar` ou `!desmanchar` para obtê-los.",
                    color=0xff0000
                )
                await interaction.response.edit_message(embed=embed, view=None)
                return
            
            # Verificar limite por usuário
            if user_limit:
                cursor = await db.execute(
                    "SELECT COUNT(*) FROM inventory WHERE user_id = ? AND item_name = ?", (self.ctx.author.id, item_name))
                owned_q = await cursor.fetchone()
                owned_q = owned_q[0] if owned_q else 0

                if owned_q + self.quantity > user_limit:
                    embed = discord.Embed(
                        title="❌ Limite Excedido",
                        description=f"Limite de {user_limit} deste item por pessoa excedido!",
                        color=0xff0000
                    )
                    await interaction.response.edit_message(embed=embed, view=None)
                    return

            # Verificar limite semanal por categoria
            current_week = datetime.datetime.utcnow().strftime("%Y-%W")
            await db.execute('''
                INSERT INTO weekly_tracking(user_id, week) VALUES (?, ?)
                ON CONFLICT(user_id, week) DO NOTHING
            ''', (self.ctx.author.id, current_week))

            cursor = await db.execute('''
                SELECT weapons_bought, support_bought, tactical_bought FROM weekly_tracking WHERE user_id = ? AND week = ?
            ''', (self.ctx.author.id, current_week))
            weekly_data = await cursor.fetchone()
            weapons_bought, support_bought, tactical_bought = weekly_data or (0, 0, 0)

            if category == "Arma" and weapons_bought + self.quantity > 3:
                embed = discord.Embed(
                    title="❌ Limite Semanal Excedido",
                    description="Limite semanal de armas excedido (3 por semana)!",
                    color=0xff0000
                )
                await interaction.response.edit_message(embed=embed, view=None)
                return
            if category == "Suporte" and support_bought + self.quantity > 1:
                embed = discord.Embed(
                    title="❌ Limite Semanal Excedido",
                    description="Limite semanal de suporte excedido (1 por semana)!",
                    color=0xff0000
                )
                await interaction.response.edit_message(embed=embed, view=None)
                return
            if category == "Tático" and tactical_bought + self.quantity > 1:
                embed = discord.Embed(
                    title="❌ Limite Semanal Excedido",
                    description="Limite semanal de táticos excedido (1 por semana)!",
                    color=0xff0000
                )
                await interaction.response.edit_message(embed=embed, view=None)
                return

            # Verificar limites de inventário por categoria
            if category not in ["Ferramentas", "Ferramenta"]:
                cursor = await db.execute("SELECT item_name, category FROM inventory WHERE user_id = ?", (self.ctx.author.id,))
                inv_items = await cursor.fetchall()
                category_count = defaultdict(int)
                for i_name, i_cat in inv_items:
                    category_count[i_cat] += 1

                limits = {"Arma": 4, "Suporte": 2, "Tático": 1}
                if category_count[category] + self.quantity > limits.get(category, 999):
                    embed = discord.Embed(
                        title="❌ Limite de Inventário Excedido",
                        description=f"Limite de inventário excedido para categoria {category}!",
                        color=0xff0000
                    )
                    await interaction.response.edit_message(embed=embed, view=None)
                    return

            # Verificar créditos
            credits = await get_user_credits(self.ctx.author.id)
            total_cost = price * self.quantity

            if credits < total_cost:
                embed = discord.Embed(
                    title="❌ Créditos Insuficientes",
                    description=f"Você não tem créditos suficientes. Custo total: {total_cost} CG, você tem {credits} CG.",
                    color=0xff0000
                )
                await interaction.response.edit_message(embed=embed, view=None)
                return

            # Realizar compra
            new_credits = credits - total_cost
            await db.execute('''
                INSERT INTO users (user_id, credits) VALUES (?, ?)
                ON CONFLICT(user_id) DO UPDATE SET credits = ?
            ''', (self.ctx.author.id, new_credits, new_credits))

            # Atualizar estoque loja
            new_stock = current_stock_check[0] - self.quantity
            await db.execute("UPDATE shop_stock SET current_stock = ? WHERE item_name = ?", (new_stock, item_name))

            # Adicionar itens ao inventário
            for _ in range(self.quantity):
                await db.execute('''
                    INSERT INTO inventory (user_id, item_name, category, durability, repair_count)
                    VALUES (?, ?, ?, ?, 0)
                ''', (self.ctx.author.id, item_name, category, durability))

            # Atualizar tracking semanal
            if category == "Arma":
                await db.execute("UPDATE weekly_tracking SET weapons_bought = weapons_bought + ? WHERE user_id = ? AND week = ?", (self.quantity, self.ctx.author.id, current_week))
            elif category == "Suporte":
                await db.execute("UPDATE weekly_tracking SET support_bought = support_bought + ? WHERE user_id = ? AND week = ?", (self.quantity, self.ctx.author.id, current_week))
            elif category == "Tático":
                await db.execute("UPDATE weekly_tracking SET tactical_bought = tactical_bought + ? WHERE user_id = ? AND week = ?", (self.quantity, self.ctx.author.id, current_week))

            await db.commit()

            # Mensagem de sucesso
            embed = discord.Embed(
                title="✅ Compra Realizada!",
                description=f"Você comprou {self.quantity}x **{item_name}** por {total_cost} CG.\nSaldo restante: {new_credits} CG.",
                color=0x00ff00
            )
            
            embed.add_field(
                name="📦 Item Adquirido",
                value=f"**{item_name}**\nCategoria: {category}\nDurabilidade: {durability if durability > 0 else 'Uso único'}",
                inline=True
            )
            
            embed.add_field(
                name="💰 Transação",
                value=f"Quantidade: {self.quantity}x\nCusto total: {total_cost} CG\nNovo saldo: {new_credits} CG",
                inline=True
            )

            await interaction.response.edit_message(embed=embed, view=None)

class LojaView(View):
    def __init__(self, ctx):
        super().__init__(timeout=120)
        self.ctx = ctx
        self.current_category = None
        self.page = 1

    async def update_message(self, interaction=None, category=None, page=1):
        self.current_category = category if category else "todas"
        self.page = page

        # Buscar itens da categoria com paginação
        items_per_page = 6
        offset = (page - 1) * items_per_page

        query = """
            SELECT item_name, current_stock, max_stock, price, durability, user_limit
            FROM shop_stock
            {}
            ORDER BY item_name
            LIMIT ? OFFSET ?
        """
        count_query = "SELECT COUNT(*) FROM shop_stock {}"
        where_clause = ""
        params = []

        if self.current_category.lower() != "todas":
            where_clause = "WHERE LOWER(category) = ?"
            params.append(self.current_category.lower())

        async with aiosqlite.connect(DB_PATH) as db:
            # Contar total de itens
            cursor = await db.execute(count_query.format(where_clause), params)
            total_items = (await cursor.fetchone())[0]
            total_pages = max(1, math.ceil(total_items / items_per_page))

            # Ajustar página se inválida
            self.page = max(1, min(page, total_pages))
            offset = (self.page - 1) * items_per_page

            # Obter itens
            cursor = await db.execute(query.format(where_clause), params + [items_per_page, offset])
            items = await cursor.fetchall()

        embed = discord.Embed(
            title=f"🛒 Loja Star Wars - {self.current_category.capitalize()}",
            description=f"Página {self.page}/{total_pages}",
            color=0x00ff00
        )

        if not items:
            embed.description = "Nenhum item encontrado nesta categoria."
        else:
            for item in items:
                name, stock, max_stock, price, durability, user_limit = item
                status = "🟢 Disponível" if stock > 0 else "🔴 Esgotado"
                limit_info = f" | Máx: {user_limit}/pessoa" if user_limit else ""
                durability_info = f" | ⚡ {durability}" if durability > 0 else " | 🎯 Uso único"

                embed.add_field(
                    name=f"{status} {name} - {price} CG",
                    value=f"Estoque: {stock}/{max_stock}{limit_info}{durability_info}",
                    inline=False
                )

        embed.set_footer(text="Use os botões para navegar")

        if interaction:
            await interaction.response.edit_message(embed=embed, view=self)
        else:
            await self.ctx.send(embed=embed, view=self)

    @discord.ui.button(label="Todas", style=discord.ButtonStyle.secondary)
    async def todas_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Não foi você quem abriu a loja, utilize !loja e para de xeretar a dos outros.", ephemeral=True)
            return
        await self.update_message(interaction, "todas", 1)

    @discord.ui.button(label="Armas", style=discord.ButtonStyle.primary)
    async def armas_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Não foi você quem abriu a loja, utilize !loja e para de xeretar a dos outros.", ephemeral=True)
            return
        await self.update_message(interaction, "arma", 1)

    @discord.ui.button(label="Suporte", style=discord.ButtonStyle.success)
    async def suporte_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Não foi você quem abriu a loja, utilize !loja e para de xeretar a dos outros.", ephemeral=True)
            return
        await self.update_message(interaction, "suporte", 1)

    @discord.ui.button(label="Tático", style=discord.ButtonStyle.danger)
    async def tatico_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Não foi você quem abriu a loja, utilize !loja e para de xeretar a dos outros.", ephemeral=True)
            return
        await self.update_message(interaction, "tático", 1)

    @discord.ui.button(label="Extra", style=discord.ButtonStyle.primary)
    async def extra_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Não foi você quem abriu a loja, utilize !loja e para de xeretar a dos outros.", ephemeral=True)
            return
        await self.update_message(interaction, "extra", 1)

    @discord.ui.button(label="Ferramentas", style=discord.ButtonStyle.success)
    async def ferramentas_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Não foi você quem abriu a loja, utilize !loja e para de xeretar a dos outros.", ephemeral=True)
            return
        await self.update_message(interaction, "ferramentas", 1)

    # Botão de consumíveis removido conforme solicitado

    @discord.ui.button(label="<<", style=discord.ButtonStyle.secondary)
    async def prev_page(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Não foi você quem abriu a loja, utilize !loja e para de xeretar a dos outros.", ephemeral=True)
            return
        await self.update_message(interaction, self.current_category, max(1, self.page - 1))

    @discord.ui.button(label=">>", style=discord.ButtonStyle.secondary)
    async def next_page(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Não foi você quem abriu a loja, utilize !loja e para de xeretar a dos outros.", ephemeral=True)
            return

        # Calcular total de páginas
        items_per_page = 6
        query = "SELECT COUNT(*) FROM shop_stock {}"
        where_clause = ""
        params = []

        if self.current_category.lower() != "todas":
            where_clause = "WHERE LOWER(category) = ?"
            params.append(self.current_category.lower())

        async with aiosqlite.connect(DB_PATH) as db:
            cursor = await db.execute(query.format(where_clause), params)
            total_items = (await cursor.fetchone())[0]
            total_pages = max(1, math.ceil(total_items / items_per_page))

        await self.update_message(interaction, self.current_category, min(total_pages, self.page + 1))

@bot.command(name="loja")
async def loja(ctx):
    view = LojaView(ctx)
    await view.update_message(None)

# ==========================
# COMPRAR ITENS
# ==========================

@bot.command(name="comprar")
async def comprar(ctx, *, args: str):
    # args esperado: "<nome do item>" [quantidade]
    args_split = args.rsplit(" ", 1)
    try:
        quantity = int(args_split[-1])
        item_name = args_split[0]
    except ValueError:
        quantity = 1
        item_name = args

    item_name = item_name.strip()

    async with aiosqlite.connect(DB_PATH) as db:
        # Primeiro tentar busca exata
        cursor = await db.execute("SELECT current_stock, price, durability, user_limit, category FROM shop_stock WHERE item_name = ?", (item_name,))
        item = await cursor.fetchone()
        
        # Se não encontrou busca exata, tentar busca mais específica para brocas
        if not item:
            # Verificar se é uma busca por broca com número específico
            import re
            broca_match = re.search(r'broca.*?(\d+)', item_name.lower())
            if broca_match:
                broca_level = broca_match.group(1)
                exact_broca_name = f"Broca Lvl {broca_level}"
                cursor = await db.execute("SELECT current_stock, price, durability, user_limit, category FROM shop_stock WHERE item_name = ?", (exact_broca_name,))
                item = await cursor.fetchone()
                if item:
                    item_name = exact_broca_name

        # Se não encontrou, tentar busca parcial (case-insensitive)
        if not item:
            cursor = await db.execute("SELECT current_stock, price, durability, user_limit, category, item_name FROM shop_stock WHERE LOWER(item_name) LIKE LOWER(?)", (f"%{item_name}%",))
            partial_matches = await cursor.fetchall()
            
            if len(partial_matches) == 1:
                # Encontrou uma correspondência única
                item = partial_matches[0][:5]  # Pegar apenas os primeiros 5 campos
                item_name = partial_matches[0][5]  # Atualizar o nome correto
            elif len(partial_matches) > 1:
                # Múltiplas correspondências, mostrar seletor interativo
                view = ItemSelectionView(ctx, partial_matches, quantity)
                embed = discord.Embed(
                    title="🛒 Múltiplos Itens Encontrados",
                    description=f"Encontrei {len(partial_matches)} itens que correspondem a '{item_name}'. Selecione qual deseja comprar:",
                    color=0x00ff00
                )
                
                for i, match in enumerate(partial_matches[:10], 1):
                    stock, price, durability, user_limit, category, match_name = match
                    status = "🟢 Disponível" if stock > 0 else "🔴 Esgotado"
                    limit_info = f" | Máx: {user_limit}/pessoa" if user_limit else ""
                    durability_info = f" | ⚡ {durability}" if durability > 0 else " | 🎯 Uso único"
                    
                    embed.add_field(
                        name=f"{i}. {status} {match_name} - {price} CG",
                        value=f"Estoque: {stock} | Categoria: {category}{limit_info}{durability_info}",
                        inline=False
                    )
                
                embed.set_footer(text="Use os botões numerados para selecionar o item desejado")
                await ctx.send(embed=embed, view=view)
                return
            else:
                await ctx.send(f"❌ Item '{item_name}' não encontrado na loja! Use `!loja` para ver itens disponíveis.")
                return

        stock, price, durability, user_limit, category = item

        # Materiais não podem ser comprados diretamente
        if category == "Material":
            await ctx.send("❌ Materiais não podem ser comprados diretamente! Use `!minerar` ou `!desmanchar` para obtê-los.")
            return

        if stock < quantity:
            await ctx.send("❌ Estoque insuficiente!")
            return

        if user_limit:
            cursor = await db.execute(
                "SELECT COUNT(*) FROM inventory WHERE user_id = ? AND item_name = ?", (ctx.author.id, item_name))
            owned_q = await cursor.fetchone()
            owned_q = owned_q[0] if owned_q else 0

            if owned_q + quantity > user_limit:
                await ctx.send(f"❌ Limite de {user_limit} deste item por pessoa excedido!")
                return

        # Limite semanal por categoria
        current_week = datetime.datetime.utcnow().strftime("%Y-%W")
        await db.execute('''
            INSERT INTO weekly_tracking(user_id, week) VALUES (?, ?)
            ON CONFLICT(user_id, week) DO NOTHING
        ''', (ctx.author.id, current_week))

        cursor = await db.execute('''
            SELECT weapons_bought, support_bought, tactical_bought FROM weekly_tracking WHERE user_id = ? AND week = ?
        ''', (ctx.author.id, current_week))
        weekly_data = await cursor.fetchone()
        weapons_bought, support_bought, tactical_bought = weekly_data or (0, 0, 0)

        if category == "Arma" and weapons_bought + quantity > 3:
            await ctx.send("❌ Limite semanal de armas excedido (3 por semana)!")
            return
        if category == "Suporte" and support_bought + quantity > 1:
            await ctx.send("❌ Limite semanal de suporte excedido (1 por semana)!")
            return
        if category == "Tático" and tactical_bought + quantity > 1:
            await ctx.send("❌ Limite semanal de táticos excedido (1 por semana)!")
            return

        # Limites inventário por categoria (Ferramentas não têm limite de inventário, apenas limite de compra)
        if category not in ["Ferramentas", "Ferramenta"]: # Ajuste para a nova categoria
            cursor = await db.execute("SELECT item_name, category FROM inventory WHERE user_id = ?", (ctx.author.id,))
            inv_items = await cursor.fetchall()
            category_count = defaultdict(int)
            for i_name, i_cat in inv_items:
                category_count[i_cat] += 1

            limits = {"Arma": 4, "Suporte": 2, "Tático": 1}
            if category_count[category] + quantity > limits.get(category, 999):
                await ctx.send(f"❌ Limite de inventário excedido para categoria {category}!")
                return

        # Verificar créditos
        credits = await get_user_credits(ctx.author.id)
        total_cost = price * quantity

        if credits < total_cost:
            await ctx.send(f"❌ Você não tem créditos suficientes. Custo total: {total_cost} CG, você tem {credits} CG.")
            return

        # Tudo ok, realizar compra
        new_credits = credits - total_cost
        await db.execute('''
            INSERT INTO users (user_id, credits) VALUES (?, ?)
            ON CONFLICT(user_id) DO UPDATE SET credits = ?
        ''', (ctx.author.id, new_credits, new_credits))

        # Atualizar estoque loja
        new_stock = stock - quantity
        await db.execute("UPDATE shop_stock SET current_stock = ? WHERE item_name = ?", (new_stock, item_name))

        # Adicionar itens ao inventário individualmente
        for _ in range(quantity):
            await db.execute('''
                INSERT INTO inventory (user_id, item_name, category, durability, repair_count)
                VALUES (?, ?, ?, ?, 0)
            ''', (ctx.author.id, item_name, category, durability))

        # Atualizar tracking semanal
        if category == "Arma":
            await db.execute("UPDATE weekly_tracking SET weapons_bought = weapons_bought + ? WHERE user_id = ? AND week = ?", (quantity, ctx.author.id, current_week))
        elif category == "Suporte":
            await db.execute("UPDATE weekly_tracking SET support_bought = support_bought + ? WHERE user_id = ? AND week = ?", (quantity, ctx.author.id, current_week))
        elif category == "Tático":
            await db.execute("UPDATE weekly_tracking SET tactical_bought = tactical_bought + ? WHERE user_id = ? AND week = ?", (quantity, ctx.author.id, current_week))

        await db.commit()
        await ctx.send(f"✅ Você comprou {quantity}x {item_name} por {total_cost} CG. Saldo restante: {new_credits} CG.")

# ==========================
# MOSTRAR INVENTÁRIO
# ==========================

@bot.command(name="inventario")
async def inventario(ctx, member: discord.Member = None):
    target = member or ctx.author

    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT inventory_id, item_name, category, durability FROM inventory WHERE user_id = ? ORDER BY item_name", (target.id,))
        items = await cursor.fetchall()

        if not items:
            if target == ctx.author:
                await ctx.send("📦 Seu inventário está vazio.")
            else:
                await ctx.send(f"📦 O inventário de {target.name} está vazio.")
            return

        # Contar itens por categoria
        category_count = defaultdict(int)
        for inv_id, item_name, category, durability in items:
            category_count[category] += 1

        # Limite de Categoria
        limits = {"Arma": 4, "Suporte": 2, "Tático": 1, "Extra": 999, "Ferramentas": 999}

        embed = discord.Embed(
            title=f"📦 Inventário de {target.name}",
            color=0x00ff00
        )

        # Adicionar uso de slots
        usage_text = []
        for category in ["Arma", "Suporte", "Tático", "Extra", "Ferramentas"]:
            used = category_count.get(category, 0)
            max_slots = limits[category]
            if max_slots == 999:
                usage_text.append(f"**{category}**: {used}")
            else:
                usage_text.append(f"**{category}**: {used}/{max_slots}")

        embed.add_field(
            name="📊 Utilização de Slots",
            value=" | ".join(usage_text),
            inline=False
        )

        # Mostrar broca equipada se houver
        cursor = await db.execute("""
            SELECT e.drill_name, i.durability
            FROM equipped_drills e
            JOIN inventory i ON e.inventory_id = i.inventory_id
            WHERE e.user_id = ?
        """, (target.id,))
        equipped_drill = await cursor.fetchone()

        if equipped_drill:
            drill_name, drill_durability = equipped_drill
            embed.add_field(
                name="🔧 Broca Equipada",
                value=f"**{drill_name}** (Durabilidade: {drill_durability})",
                inline=False
            )

        # Agrupar itens por nome para melhor visualização
        grouped_items = defaultdict(list)
        for inv_id, item_name, category, durability in items:
            grouped_items[item_name].append((inv_id, category, durability))

        for item_name, item_list in grouped_items.items():
            total_items = len(item_list)
            if total_items == 1:
                inv_id, category, durability = item_list[0]
                dur_text = f"Durabilidade: {durability}" if durability > 0 else "Uso único"
                embed.add_field(name=f"{item_name}", value=f"Categoria: {category} | {dur_text} | ID: {inv_id}", inline=False)
            else:
                # Show summary for multiple items
                embed.add_field(name=f"{item_name} (x{total_items})", value=f"Categoria: {item_list[0][1]} | Use `!detalhes {item_name}` para ver todos", inline=False)

        await ctx.send(embed=embed)

# ==========================
# DETALHES DO ITEM
# ==========================

@bot.command(name="detalhes")
async def detalhes(ctx, *, item_name: str):
    item_name = item_name.strip()

    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT inventory_id, category, durability FROM inventory WHERE user_id = ? AND item_name = ? ORDER BY inventory_id", (ctx.author.id, item_name))
        items = await cursor.fetchall()

    if not items:
        await ctx.send("❌ Você não possui esse item no inventário.")
        return

    embed = discord.Embed(
        title=f"📋 Detalhes: {item_name}",
        description=f"Total: {len(items)} unidades",
        color=0x0099ff
    )

    for i, (inv_id, category, durability) in enumerate(items, 1):
        dur_text = f"Durabilidade: {durability}" if durability > 0 else "Uso único"
        embed.add_field(
            name=f"#{i} (ID: {inv_id})",
            value=f"Categoria: {category} | {dur_text}",
            inline=False
        )

    await ctx.send(embed=embed)

# ==========================
# !!!!!!!!PERIGO!!!!!!!!!!!
# ==========================

@bot.command(name="resetdb")
@commands.is_owner()  # Somente o dono do bot pode usar
async def reset_db(ctx):
    confirm_message = await ctx.send(
        "**⚠️ Tem certeza que deseja resetar a database?**\nDigite `CONFIRMAR` nos próximos 15 segundos para continuar."
    )

    def check(m):
        return m.author == ctx.author and m.channel == ctx.channel and m.content.upper() == "CONFIRMAR"

    try:
        await bot.wait_for("message", check=check, timeout=15.0)

        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute("DROP TABLE IF EXISTS users")
            await db.commit()
            await db.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    credits INTEGER DEFAULT 0,
                    daily TIMESTAMP,
                    itens TEXT
                )
            """)
            await db.commit()

        await ctx.send("✅ A database foi resetada com sucesso.")
    except asyncio.TimeoutError:
        await ctx.send("❌ Tempo esgotado. O reset foi cancelado.")

@bot.command(name="reset_tcg_geral")
@commands.is_owner()  # Somente o dono do bot pode usar
async def reset_tcg_geral(ctx):
    """Resetar completamente a database TCG (todas as coleções e vendas)"""
    confirm_message = await ctx.send(
        "**⚠️ Tem certeza que deseja resetar TODA a database de cartas TCG?**\n"
        "Isso irá apagar TODAS as coleções e vendas de TODOS os usuários!\n"
        "Digite `CONFIRMAR RESET TCG` nos próximos 20 segundos para continuar."
    )

    def check(m):
        return m.author == ctx.author and m.channel == ctx.channel and m.content.upper() == "CONFIRMAR RESET TCG"

    try:
        await bot.wait_for("message", check=check, timeout=20.0)

        async with aiosqlite.connect(TCG_DB_PATH) as tcg_db:
            # Dropar todas as tabelas TCG
            await tcg_db.execute("DROP TABLE IF EXISTS tcg_collection")
            await tcg_db.execute("DROP TABLE IF EXISTS tcg_trades")
            await tcg_db.execute("DROP TABLE IF EXISTS tcg_sales")
            await tcg_db.commit()

            # Recriar tabelas TCG vazias
            await tcg_db.execute('''
                CREATE TABLE IF NOT EXISTS tcg_collection (
                    collection_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    card_id TEXT,
                    quantity INTEGER DEFAULT 1,
                    acquired_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(user_id, card_id)
                )
            ''')

            await tcg_db.execute('''
                CREATE TABLE IF NOT EXISTS tcg_trades (
                    trade_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sender_id INTEGER,
                    receiver_id INTEGER,
                    sender_card_id TEXT,
                    receiver_card_id TEXT,
                    status TEXT DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            await tcg_db.execute('''
                CREATE TABLE IF NOT EXISTS tcg_sales (
                    sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    seller_id INTEGER,
                    card_id TEXT,
                    price_cg INTEGER,
                    status TEXT DEFAULT 'available',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            await tcg_db.commit()

        await ctx.send("✅ A database TCG foi completamente resetada. Todas as coleções, trocas e vendas foram apagadas.")
    except asyncio.TimeoutError:
        await ctx.send("❌ Tempo esgotado. O reset foi cancelado.")

@bot.command(name="reset_tcg_usuario")
@is_admin()
async def reset_tcg_usuario(ctx, member: discord.Member):
    """Resetar a coleção TCG de um usuário específico"""
    confirm_message = await ctx.send(
        f"**⚠️ Tem certeza que deseja resetar a coleção TCG de {member.name}?**\n"
        f"Isso irá apagar TODAS as cartas, trocas e vendas de {member.name}!\n"
        "Digite `CONFIRMAR RESET USUARIO` nos próximos 15 segundos para continuar."
    )

    def check(m):
        return m.author == ctx.author and m.channel == ctx.channel and m.content.upper() == "CONFIRMAR RESET USUARIO"

    try:
        await bot.wait_for("message", check=check, timeout=15.0)

        async with aiosqlite.connect(TCG_DB_PATH) as tcg_db:
            # Contar cartas antes do reset
            cursor = await tcg_db.execute("SELECT COUNT(*), COALESCE(SUM(quantity), 0) FROM tcg_collection WHERE user_id = ?", (member.id,))
            counts = await cursor.fetchone()
            unique_cards, total_cards = counts if counts else (0, 0)

            # Remover coleção do usuário
            await tcg_db.execute("DELETE FROM tcg_collection WHERE user_id = ?", (member.id,))

            # Cancelar todas as trocas pendentes envolvendo o usuário
            await tcg_db.execute("UPDATE tcg_trades SET status = 'cancelled' WHERE sender_id = ? OR receiver_id = ?", (member.id, member.id))

            # Remover todas as vendas do usuário
            await tcg_db.execute("DELETE FROM tcg_sales WHERE seller_id = ?", (member.id,))

            await tcg_db.commit()

        await ctx.send(f"✅ Coleção TCG de {member.name} foi resetada!\n"
                       f"📊 **Removido:** {unique_cards} tipos únicos ({total_cards} cartas no total)\n"
                       f"🔄 **Trocas canceladas** e **vendas removidas**")
    except asyncio.TimeoutError:
        await ctx.send("❌ Tempo esgotado. O reset foi cancelado.")

# ==========================
# USAR ITEM
# ==========================

@bot.command(name="usar")
async def usar(ctx, *args):
    if len(args) == 0:
        await ctx.send("❌ Uso: `!usar <item>` ou `!usar <item> <ID>`")
        return

    # Junte todos os argumentos, exceto o último, se for um número (ID)
    if len(args) >= 2:
        try:
            inventory_id = int(args[-1])
            item_name = " ".join(args[:-1]).strip()
        except ValueError:
            inventory_id = None
            item_name = " ".join(args).strip()
    else:
        inventory_id = None
        item_name = " ".join(args).strip()

    async with aiosqlite.connect(DB_PATH) as db:
        if inventory_id:
            cursor = await db.execute("SELECT inventory_id, item_name, durability FROM inventory WHERE user_id = ? AND item_name = ? AND inventory_id = ?", (ctx.author.id, item_name, inventory_id))
        else:
            cursor = await db.execute("SELECT inventory_id, item_name, durability FROM inventory WHERE user_id = ? AND item_name = ? ORDER BY inventory_id LIMIT 1", (ctx.author.id, item_name))

        item = await cursor.fetchone()

        if not item:
            # Tentar encontrar itens semelhantes se a correspondência exata falhar (case-insensitive)
            cursor = await db.execute("SELECT inventory_id, item_name, durability FROM inventory WHERE user_id = ? AND LOWER(item_name) LIKE LOWER(?) ORDER BY inventory_id LIMIT 1", (ctx.author.id, f"%{item_name}%"))
            item = await cursor.fetchone()

            if not item:
                await ctx.send(f"❌ Item '{item_name}' não encontrado no seu inventário. Use `!inventario` para ver seus itens.")
                return

        inventory_id, found_item_name, durability = item

        if durability == 0:
            # Uso único, remove o item
            await db.execute("DELETE FROM inventory WHERE inventory_id = ?", (inventory_id,))
            await db.commit()
            await ctx.send(f"✅ Você usou {found_item_name} (uso único). ID: {inventory_id}")
            return

        # Durabilidade > 0, diminui durabilidade em 1
        new_durability = durability - 1
        if new_durability <= 0:
            # Item quebrou, remover do inventário
            # await db.execute("DELETE FROM inventory WHERE inventory_id = ?", (inventory_id,))
            await db.execute("UPDATE inventory SET durability = 0 WHERE inventory_id = ?", (inventory_id,))
            await db.commit()
            await ctx.send(f"⚠️ Seu item {found_item_name} (ID: {inventory_id}) quebrou.")
            return
        else:
            await db.execute("UPDATE inventory SET durability = ? WHERE inventory_id = ?", (new_durability, inventory_id))
            await db.commit()
            await ctx.send(f"✅ Você usou {found_item_name} (ID: {inventory_id}). Durabilidade restante: {new_durability}.")

# ==========================
# REPARAR ITEM
# ==========================

@bot.command(name="reparar")
async def reparar(ctx, *args):
    if len(args) == 0:
        await ctx.send("❌ Uso: `!reparar <item>` ou `!reparar <item> <ID>`")
        return

    # Junte todos os argumentos, exceto o último, se for um número (ID)
    if len(args) >= 2:
        try:
            inventory_id = int(args[-1])
            item_name = " ".join(args[:-1]).strip()
        except ValueError:
            inventory_id = None
            item_name = " ".join(args).strip()
    else:
        inventory_id = None
        item_name = " ".join(args).strip()

    async with aiosqlite.connect(DB_PATH) as db:
        if inventory_id:
            cursor = await db.execute("SELECT inventory_id, item_name, durability, repair_count FROM inventory WHERE user_id = ? AND item_name = ? AND inventory_id = ?", (ctx.author.id, item_name, inventory_id))
        else:
            cursor = await db.execute("SELECT inventory_id, item_name, durability, repair_count FROM inventory WHERE user_id = ? AND item_name = ? ORDER BY inventory_id LIMIT 1", (ctx.author.id, item_name))

        item = await cursor.fetchone()

        if not item:
            # tentar encontrar itens semelhantes se a correspondência exata falhar (case-insensitive)
            if inventory_id:
                cursor = await db.execute("SELECT inventory_id, item_name, durability, repair_count FROM inventory WHERE user_id = ? AND LOWER(item_name) LIKE LOWER(?) AND inventory_id = ?", (ctx.author.id, f"%{item_name}%", inventory_id))
            else:
                cursor = await db.execute("SELECT inventory_id, item_name, durability, repair_count FROM inventory WHERE user_id = ? AND LOWER(item_name) LIKE LOWER(?) ORDER BY inventory_id LIMIT 1", (ctx.author.id, f"%{item_name}%"))

            item = await cursor.fetchone()

            if not item:
                if inventory_id:
                    await ctx.send(f"❌ Item '{item_name}' com ID {inventory_id} não encontrado no seu inventário.")
                else:
                    await ctx.send(f"❌ Item '{item_name}' não encontrado no seu inventário. Use `!inventario` para ver seus itens.")
                return

        inventory_id, found_item_name, durability, repair_count = item

        # Buscar dados originais do item na loja para durabilidade e preço
        cursor = await db.execute("SELECT durability, price FROM shop_stock WHERE item_name = ?", (found_item_name,))
        shop_data = await cursor.fetchone()

        if not shop_data:
            await ctx.send("❌ Dados do item na loja não encontrados, não pode reparar.")
            return

        max_dur, price = shop_data

        if max_dur == 0:
            await ctx.send("❌ Esse item não pode ser reparado (é de uso único).")
            return

        if durability >= max_dur:
            await ctx.send(f"❌ Esse item já está com durabilidade máxima ({durability}/{max_dur}), não precisa ser reparado.")
            return

        # Calcular custo de reparo: primeiro reparo = metade do preço, próximos reparos acumulam +25%
        base_cost = price * 0.5  # Primeiro reparo é metade do preço original
        cost = base_cost
        for i in range(repair_count):
            cost = cost * 1.25  # Cada reparo anterior adiciona 25% ao custo atual
        cost = int(cost)

        # Verificar saldo
        credits = await get_user_credits(ctx.author.id)

        if credits < cost:
            await ctx.send(f"❌ Você não tem créditos suficientes para reparar este item. Custo: {cost} CG, você tem: {credits} CG.")
            return

        # Pagar e reparar
        new_credits = credits - cost
        await db.execute("UPDATE users SET credits = ? WHERE user_id = ?", (new_credits, ctx.author.id))
        await db.execute("UPDATE inventory SET durability = ?, repair_count = repair_count + 1 WHERE inventory_id = ?", (max_dur, inventory_id))
        await db.commit()

        await ctx.send(f"🔧 Você reparou {found_item_name} (ID: {inventory_id}) por {cost} CG. Durabilidade restaurada para {max_dur}. Saldo restante: {new_credits} CG.")

# ==========================
# TRANSFERIR ITEM
# ==========================

@bot.command(name="transferir")
async def transferir(ctx, member: discord.Member, amount: int):
    if amount <= 0:
        await ctx.send("❌ Quantidade deve ser maior que zero.")
        return

    # Usar funções unificadas para gerenciar créditos
    success = await remove_credits_from_user(ctx.author.id, amount)
    if not success:
        await ctx.send("❌ Você não tem créditos suficientes para transferir.")
        return

    await add_credits_to_user(member.id, amount)

    # Obter novos saldos para confirmação
    sender_new_balance = await get_user_credits(ctx.author.id)
    # receiver_new_balance = await get_user_credits(member.id) # Not strictly needed for confirmation message

    await ctx.send(f"✅ Transferidos {amount} CG para {member.name}. Seu saldo restante: {sender_new_balance} CG.")

# ==========================
# DESCARTAR ITEM
# ==========================

@bot.command(name="descartar")
async def descartar(ctx, *args):
    if len(args) == 0:
        await ctx.send("❌ Uso: `!descartar <item>` ou `!descartar <item> <ID>`")
        return

    # descartar <item_name> - discard first item
    if len(args) == 1:
        item_name = args[0].strip()
        inventory_id = None
    # descartar <item_name> <inventory_id> - discard specific item
    elif len(args) == 2:
        item_name = args[0].strip()
        try:
            inventory_id = int(args[1])
        except ValueError:
            await ctx.send("❌ ID do item deve ser um número.")
            return
    else:
        await ctx.send("❌ Uso: `!descartar <item>` ou `!descartar <item> <ID>`")
        return

    async with aiosqlite.connect(DB_PATH) as db:
        if inventory_id:
            cursor = await db.execute("SELECT inventory_id FROM inventory WHERE user_id = ? AND item_name = ? AND inventory_id = ?", (ctx.author.id, item_name, inventory_id))
        else:
            cursor = await db.execute("SELECT inventory_id FROM inventory WHERE user_id = ? AND item_name = ? ORDER BY inventory_id LIMIT 1", (ctx.author.id, item_name))

        item = await cursor.fetchone()

        if not item:
            await ctx.send("❌ Item não encontrado no seu inventário.")
            return

        inventory_id = item[0]
        await db.execute("DELETE FROM inventory WHERE inventory_id = ?", (inventory_id,))
        await db.commit()

        await ctx.send(f"🗑️ Você descartou {item_name} (ID: {inventory_id}) do seu inventário.")

# ==========================
# SISTEMA DE PERFIL INTERATIVO
# ==========================

class ProfileView(View):
    def __init__(self, ctx, target):
        super().__init__(timeout=120)
        self.ctx = ctx
        self.target = target
        self.current_page = "main"

    async def update_profile(self, interaction=None):
        async with aiosqlite.connect(DB_PATH) as db:
            # Buscar dados do perfil
            cursor = await db.execute("SELECT bio, title, color, favorite_weapon, faction FROM profiles WHERE user_id = ?", (self.target.id,))
            profile_data = await cursor.fetchone()

            # Buscar dados do usuário
            credits = await get_user_credits(self.target.id)

            # Buscar rankings
            cursor = await db.execute("SELECT rank_type, wins FROM rankings WHERE user_id = ?", (self.target.id,))
            rankings_data = dict(await cursor.fetchall())

            # Contar itens no inventário por categoria
            cursor = await db.execute("SELECT category, COUNT(*) FROM inventory WHERE user_id = ? GROUP BY category", (self.target.id,))
            inventory_stats = dict(await cursor.fetchall())

        if profile_data:
            bio, title, color, favorite_weapon, faction = profile_data
        else:
            bio, title, color, favorite_weapon, faction = "", "", 0x00ff00, "", ""

        if self.current_page == "main":
            embed = discord.Embed(
                title=f"👤 Perfil de {self.target.display_name}",
                color=color if color else 0x00ff00
            )

            if self.target.avatar:
                embed.set_thumbnail(url=self.target.avatar.url)

            # Informações básicas
            info_lines = []
            if title:
                info_lines.append(f"🏷️ **Título:** {title}")
            if faction:
                info_lines.append(f"⭐ **Facção:** {faction}")
            info_lines.append(f"💰 **Créditos:** {credits} CG")
            if favorite_weapon:
                info_lines.append(f"⚔️ **Arma Favorita:** {favorite_weapon}")

            embed.add_field(name="📋 Informações", value="\n".join(info_lines), inline=False)

            if bio:
                embed.add_field(name="📜 Biografia", value=bio, inline=False)

            # Estatísticas do inventário
            inventory_text = []
            for category in ["Arma", "Suporte", "Tático", "Extra", "Ferramentas"]: # Atualizado para Ferramentas
                count = inventory_stats.get(category, 0)
                inventory_text.append(f"**{category}**: {count}")

            embed.add_field(name="🎒 Inventário", value=" | ".join(inventory_text), inline=False)

        elif self.current_page == "rankings":
            embed = discord.Embed(
                title=f"🏆 Rankings de {self.target.display_name}",
                color=color if color else 0x00ff00
            )

            if self.target.avatar:
                embed.set_thumbnail(url=self.target.avatar.url)

            rank_types = {
                "racing": "🏁 Corrida",
                "lightsaber": "⚔️ Duelo de Sabre",
                "sniper": "🎯 Duelo de Sniper",
                "blaster": "🔫 Duelo de Blaster"
            }

            for rank_key, rank_name in rank_types.items():
                wins = rankings_data.get(rank_key, 0)
                embed.add_field(name=rank_name, value=f"{wins} vitórias", inline=True)

        embed.set_footer(text=f"ID: {self.target.id}")

        if interaction:
            await interaction.response.edit_message(embed=embed, view=self)
        else:
            await self.ctx.send(embed=embed, view=self)

    @discord.ui.button(label="📋 Principal", style=discord.ButtonStyle.primary)
    async def main_page(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Este não é seu perfil!", ephemeral=True)
            return
        self.current_page = "main"
        await self.update_profile(interaction)

    @discord.ui.button(label="🏆 Rankings", style=discord.ButtonStyle.success)
    async def rankings_page(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Este não é seu perfil!", ephemeral=True)
            return
        self.current_page = "rankings"
        await self.update_profile(interaction)

    @discord.ui.button(label="🎨 Customizar", style=discord.ButtonStyle.secondary)
    async def customize_page(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id or self.target.id != self.ctx.author.id:
            await interaction.response.send_message("Você só pode customizar seu próprio perfil!", ephemeral=True)
            return

        customize_embed = discord.Embed(
            title="🎨 Customização do Perfil",
            description="Use os comandos abaixo para personalizar seu perfil:",
            color=0x00ff00
        )

        customize_embed.add_field(
            name="Comandos Disponíveis",
            value=(
                "`!setbio <texto>` - Definir biografia\n"
                "`!settitle <título>` - Definir título\n"
                "`!setfaction <facção>` - Definir facção (República, Império, etc.)\n"
                "`!setweapon <arma>` - Definir arma favorita\n"
                "`!setcolor <hex>` - Definir cor (ex: FF0000)"
            ),
            inline=False
        )

        await interaction.response.send_message(embed=customize_embed, ephemeral=True)

@bot.command(name="perfil")
async def perfil(ctx, member: discord.Member = None):
    target = member or ctx.author
    view = ProfileView(ctx, target)
    await view.update_profile()

@bot.command(name="setbio")
async def setbio(ctx, *, bio: str = ""):
    if len(bio) > 500:
        await ctx.send("❌ A biografia não pode ter mais de 500 caracteres.")
        return

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('''
            INSERT INTO profiles (user_id, bio) VALUES (?, ?)
            ON CONFLICT(user_id) DO UPDATE SET bio = excluded.bio
        ''', (ctx.author.id, bio))
        await db.commit()

    if bio:
        await ctx.send(f"✅ Biografia definida: {bio}")
    else:
        await ctx.send("✅ Biografia removida.")

@bot.command(name="settitle")
async def settitle(ctx, *, title: str = ""):
    if len(title) > 100:
        await ctx.send("❌ O título não pode ter mais de 100 caracteres.")
        return

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('''
            INSERT INTO profiles (user_id, title) VALUES (?, ?)
            ON CONFLICT(user_id) DO UPDATE SET title = excluded.title
        ''', (ctx.author.id, title))
        await db.commit()

    if title:
        await ctx.send(f"✅ Título definido: {title}")
    else:
        await ctx.send("✅ Título removido.")

@bot.command(name="setfaction")
async def setfaction(ctx, *, faction: str = ""):
    valid_factions = ["República", "Império", "Separatistas", "Resistência", "Primeira Ordem", "Jedi", "Sith", "Mandalorianos", "Neutro"]

    if faction and faction not in valid_factions:
        await ctx.send(f"❌ Facção inválida. Facções disponíveis: {', '.join(valid_factions)}")
        return

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('''
            INSERT INTO profiles (user_id, faction) VALUES (?, ?)
            ON CONFLICT(user_id) DO UPDATE SET faction = excluded.faction
        ''', (ctx.author.id, faction))
        await db.commit()

    if faction:
        await ctx.send(f"✅ Facção definida: {faction}")
    else:
        await ctx.send("✅ Facção removida.")

@bot.command(name="setweapon")
async def setweapon(ctx, *, weapon: str = ""):
    if len(weapon) > 100:
        await ctx.send("❌ O nome da arma não pode ter mais de 100 caracteres.")
        return

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('''
            INSERT INTO profiles (user_id, favorite_weapon) VALUES (?, ?)
            ON CONFLICT(user_id) DO UPDATE SET favorite_weapon = excluded.favorite_weapon
        ''', (ctx.author.id, weapon))
        await db.commit()

    if weapon:
        await ctx.send(f"✅ Arma favorita definida: {weapon}")
    else:
        await ctx.send("✅ Arma favorita removida.")

@bot.command(name="setcolor")
async def setcolor(ctx, color: str = ""):
    if not color:
        # Resetar para cor padrão
        color_value = 0x00ff00
    else:
        # Remover # se presente
        color = color.replace("#", "")

        # Verificar se é hexadecimal válido
        try:
            color_value = int(color, 16)
            if color_value < 0 or color_value > 0xFFFFFF:
                raise ValueError
        except ValueError:
            await ctx.send("❌ Cor inválida. Use formato hexadecimal (ex: FF0000 para vermelho, 0000FF para azul)")
            return

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('''
            INSERT INTO profiles (user_id, color) VALUES (?, ?)
            ON CONFLICT(user_id) DO UPDATE SET color = excluded.color
        ''', (ctx.author.id, color_value))
        await db.commit()

    await ctx.send(f"✅ Cor do perfil definida: #{color_value:06X}")

# ==========================
# SISTEMA DE RANKINGS
# ==========================

@bot.command(name="rankings")
async def rankings_leaderboard(ctx, rank_type: str = "all"):
    valid_types = {
        "corrida": "racing",
        "racing": "racing",
        "sabre": "lightsaber",
        "lightsaber": "lightsaber",
        "sniper": "sniper",
        "blaster": "blaster",
        "all": "all"
    }

    if rank_type.lower() not in valid_types:
        await ctx.send("❌ Tipo de ranking inválido. Use: corrida, sabre, sniper, blaster ou all")
        return

    rank_filter = valid_types[rank_type.lower()]

    async with aiosqlite.connect(DB_PATH) as db:
        if rank_filter == "all":
            # Mostrar todos os rankings
            embed = discord.Embed(
                title="🏆 Rankings Gerais",
                color=0x00ff00
            )

            rank_types = {
                "racing": "🏁 Corrida",
                "lightsaber": "⚔️ Duelo de Sabre",
                "sniper": "🎯 Duelo de Sniper",
                "blaster": "🔫 Duelo de Blaster"
            }

            for rank_key, rank_name in rank_types.items():
                cursor = await db.execute("""
                    SELECT user_id, wins FROM rankings
                    WHERE rank_type = ? AND wins > 0
                    ORDER BY wins DESC LIMIT 5
                """, (rank_key,))
                rows = await cursor.fetchall()

                if rows:
                    ranking_text = []
                    for i, (user_id, wins) in enumerate(rows, 1):
                        try:
                            user = await bot.fetch_user(user_id)
                            ranking_text.append(f"{i}. {user.name}: {wins} vitórias")
                        except:
                            ranking_text.append(f"{i}. Usuário desconhecido: {wins} vitórias")

                    embed.add_field(
                        name=rank_name,
                        value="\n".join(ranking_text),
                        inline=True
                    )
                else:
                    embed.add_field(
                        name=rank_name,
                        value="Nenhuma vitória registrada",
                        inline=True
                    )
        else:
            # Mostrar ranking específico
            rank_names = {
                "racing": "🏁 Ranking de Corrida",
                "lightsaber": "⚔️ Ranking de Duelo de Sabre",
                "sniper": "🎯 Ranking de Duelo de Sniper",
                "blaster": "🔫 Ranking de Duelo de Blaster"
            }

            cursor = await db.execute("""
                SELECT user_id, wins FROM rankings
                WHERE rank_type = ? AND wins > 0
                ORDER BY wins DESC LIMIT 10
            """, (rank_filter,))
            rows = await cursor.fetchall()

            embed = discord.Embed(
                title=rank_names[rank_filter],
                color=0x00ff00
            )

            if rows:
                for i, (user_id, wins) in enumerate(rows, 1):
                    try:
                        user = await bot.fetch_user(user_id)
                        embed.add_field(
                            name=f"{i}º Lugar",
                            value=f"{user.name}: {wins} vitórias",
                            inline=False
                        )
                    except:
                        embed.add_field(
                            name=f"{i}º Lugar",
                            value=f"Usuário desconhecido: {wins} vitórias",
                            inline=False
                        )
            else:
                embed.description = "Nenhuma vitória registrada ainda!"

        await ctx.send(embed=embed)

# ==========================
# SISTEMA DE MINERAÇÃO COM BROCAS
# ==========================

def get_drill_stats(drill_name):
    """Retorna as estatísticas da broca"""
    drill_stats = {
        "Broca Lvl 0": {
            "cooldown_hours": 24,
            "materials": ["sucatas"],
            "min_amount": 1,
            "max_amount": 3,
            "rates": {"sucatas": 1.0}
        },
        "Broca Lvl 1": {
            "cooldown_hours": 24,
            "materials": ["sucatas"],
            "min_amount": 2,
            "max_amount": 4,
            "rates": {"sucatas": 1.0}
        },
        "Broca Lvl 2": {
            "cooldown_hours": 20,
            "materials": ["sucatas", "cristal_foco"],
            "min_amount": 2,
            "max_amount": 5,
            "rates": {"sucatas": 0.8, "cristal_foco": 0.2}
        },
        "Broca Lvl 3": {
            "cooldown_hours": 20,
            "materials": ["sucatas", "cristal_foco"],
            "min_amount": 3,
            "max_amount": 6,
            "rates": {"sucatas": 0.75, "cristal_foco": 0.25}
        },
        "Broca Lvl 4": {
            "cooldown_hours": 18,
            "materials": ["sucatas", "cristal_foco", "dedlanita"],
            "min_amount": 3,
            "max_amount": 7,
            "rates": {"sucatas": 0.65, "cristal_foco": 0.25, "dedlanita": 0.1}
        },
        "Broca Lvl 5": {
            "cooldown_hours": 18,
            "materials": ["sucatas", "cristal_foco", "dedlanita"],
            "min_amount": 4,
            "max_amount": 8,
            "rates": {"sucatas": 0.6, "cristal_foco": 0.25, "dedlanita": 0.15}
        },
        "Broca Lvl 6": {
            "cooldown_hours": 16,
            "materials": ["sucatas", "cristal_foco", "dedlanita"],
            "min_amount": 4,
            "max_amount": 9,
            "rates": {"sucatas": 0.5, "cristal_foco": 0.35, "dedlanita": 0.15}
        },
        "Broca Lvl 7": {
            "cooldown_hours": 16,
            "materials": ["sucatas", "cristal_foco", "dedlanita"],
            "min_amount": 5,
            "max_amount": 12,
            "rates": {"sucatas": 0.45, "cristal_foco": 0.35, "dedlanita": 0.2}
        }
    }
    return drill_stats.get(drill_name)

class DrillSelectionView(View):
    def __init__(self, ctx, available_drills):
        super().__init__(timeout=60)
        self.ctx = ctx
        self.available_drills = available_drills  # Lista de tuplas (inventory_id, drill_name, durability)
        
        # Adicionar botões numerados baseado no número de brocas (máximo 10)
        for i in range(min(len(available_drills), 10)):
            button = Button(
                label=str(i + 1),
                style=discord.ButtonStyle.primary,
                custom_id=f"drill_{i}"
            )
            button.callback = self.create_callback(i)
            self.add_item(button)
            
        # Adicionar botão de cancelar
        cancel_button = Button(
            label="❌ Cancelar",
            style=discord.ButtonStyle.danger,
            custom_id="cancel"
        )
        cancel_button.callback = self.cancel_callback
        self.add_item(cancel_button)
    
    def create_callback(self, index):
        async def callback(interaction):
            if interaction.user.id != self.ctx.author.id:
                await interaction.response.send_message("Esta não é sua seleção!", ephemeral=True)
                return
            
            # Pegar a broca selecionada
            selected_drill = self.available_drills[index]
            inventory_id, drill_name, durability = selected_drill
            
            # Executar a lógica de equipar broca
            await self.process_equip(interaction, inventory_id, drill_name, durability)
        
        return callback
    
    async def cancel_callback(self, interaction):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Esta não é sua seleção!", ephemeral=True)
            return
        
        embed = discord.Embed(
            title="❌ Equipar Broca Cancelado",
            description="A seleção foi cancelada.",
            color=0xff0000
        )
        await interaction.response.edit_message(embed=embed, view=None)
    
    async def process_equip(self, interaction, inventory_id, drill_name, durability):
        async with aiosqlite.connect(DB_PATH) as db:
            drill_stats = get_drill_stats(drill_name)

            if not drill_stats:
                embed = discord.Embed(
                    title="❌ Erro",
                    description="Broca não reconhecida.",
                    color=0xff0000
                )
                await interaction.response.edit_message(embed=embed, view=None)
                return

            # Verificar se já tem uma broca equipada
            cursor = await db.execute("SELECT inventory_id, drill_name FROM equipped_drills WHERE user_id = ?", (self.ctx.author.id,))
            current_equipped = await cursor.fetchone()

            if current_equipped:
                current_id, current_name = current_equipped
                # Atualizar para a nova broca
                await db.execute("UPDATE equipped_drills SET inventory_id = ?, drill_name = ? WHERE user_id = ?", (inventory_id, drill_name, self.ctx.author.id))
                description = f"🔧 Broca trocada! **{current_name}** foi desequipada e **{drill_name}** está agora equipada (Durabilidade: {durability})."
            else:
                # Equipar primeira broca
                await db.execute("INSERT INTO equipped_drills (user_id, inventory_id, drill_name) VALUES (?, ?, ?)", (self.ctx.author.id, inventory_id, drill_name))
                description = f"🔧 **{drill_name}** foi equipada! (Durabilidade: {durability})"

            await db.commit()

            # Mensagem de sucesso
            embed = discord.Embed(
                title="✅ Broca Equipada!",
                description=description,
                color=0x00ff00
            )
            
            embed.add_field(
                name="📊 Estatísticas da Broca",
                value=f"**Cooldown:** {drill_stats['cooldown_hours']}h\n**Rendimento:** {drill_stats['min_amount']}-{drill_stats['max_amount']} itens",
                inline=True
            )
            
            materials_text = ", ".join([mat.replace("_", " ").title() for mat in drill_stats["materials"]])
            embed.add_field(
                name="🔧 Materiais Obtidos",
                value=materials_text,
                inline=True
            )

            await interaction.response.edit_message(embed=embed, view=None)

@bot.command(name="equiparbroca")
async def equipar_broca(ctx, *, drill_name: str = None):
    """Equipar uma broca para usar na mineração - se não especificar o nome, mostra seleção interativa"""
    async with aiosqlite.connect(DB_PATH) as db:
        if drill_name:
            # Método antigo: equipar broca específica por nome
            cursor = await db.execute("SELECT inventory_id, durability FROM inventory WHERE user_id = ? AND item_name = ? AND durability > 0 ORDER BY inventory_id LIMIT 1", (ctx.author.id, drill_name))
            drill = await cursor.fetchone()

            if not drill:
                await ctx.send(f"❌ Você não possui '{drill_name}' ou ela está quebrada.")
                return

            inventory_id, durability = drill
            drill_stats = get_drill_stats(drill_name)

            if not drill_stats:
                await ctx.send("❌ Broca não reconhecida. Brocas disponíveis: Broca Lvl 0 até Broca Lvl 7")
                return

            # Verificar se já tem uma broca equipada
            cursor = await db.execute("SELECT inventory_id, drill_name FROM equipped_drills WHERE user_id = ?", (ctx.author.id,))
            current_equipped = await cursor.fetchone()

            if current_equipped:
                current_id, current_name = current_equipped
                # Atualizar para a nova broca
                await db.execute("UPDATE equipped_drills SET inventory_id = ?, drill_name = ? WHERE user_id = ?", (inventory_id, drill_name, ctx.author.id))
                await ctx.send(f"🔧 Broca trocada! **{current_name}** foi desequipada e **{drill_name}** está agora equipada (Durabilidade: {durability}).")
            else:
                # Equipar primeira broca
                await db.execute("INSERT INTO equipped_drills (user_id, inventory_id, drill_name) VALUES (?, ?, ?)", (ctx.author.id, inventory_id, drill_name))
                await ctx.send(f"🔧 **{drill_name}** foi equipada! (Durabilidade: {durability})")

            await db.commit()
        else:
            # Novo método: seleção interativa
            cursor = await db.execute("""
                SELECT inventory_id, item_name, durability 
                FROM inventory 
                WHERE user_id = ? AND category = 'Ferramentas' AND item_name LIKE 'Broca Lvl%' AND durability > 0
                ORDER BY item_name
            """, (ctx.author.id,))
            available_drills = await cursor.fetchall()

            if not available_drills:
                await ctx.send("❌ **Você não possui nenhuma broca funcional!**\n" +
                              "🛒 Compre uma broca na loja usando `!loja` → categoria Ferramentas\n" +
                              "🔧 Ou repare uma broca quebrada usando `!reparar <nome da broca>`")
                return

            if len(available_drills) == 1:
                # Se só tem uma broca, equipar automaticamente
                inventory_id, drill_name, durability = available_drills[0]
                drill_stats = get_drill_stats(drill_name)

                # Verificar se já tem uma broca equipada
                cursor = await db.execute("SELECT inventory_id, drill_name FROM equipped_drills WHERE user_id = ?", (ctx.author.id,))
                current_equipped = await cursor.fetchone()

                if current_equipped:
                    current_id, current_name = current_equipped
                    await db.execute("UPDATE equipped_drills SET inventory_id = ?, drill_name = ? WHERE user_id = ?", (inventory_id, drill_name, ctx.author.id))
                    await ctx.send(f"🔧 Broca trocada! **{current_name}** foi desequipada e **{drill_name}** está agora equipada (Durabilidade: {durability}).")
                else:
                    await db.execute("INSERT INTO equipped_drills (user_id, inventory_id, drill_name) VALUES (?, ?, ?)", (ctx.author.id, inventory_id, drill_name))
                    await ctx.send(f"🔧 **{drill_name}** foi equipada! (Durabilidade: {durability})")

                await db.commit()
            else:
                # Múltiplas brocas, mostrar seleção interativa
                view = DrillSelectionView(ctx, available_drills)
                embed = discord.Embed(
                    title="🔧 Selecionar Broca para Equipar",
                    description=f"Você possui {len(available_drills)} brocas funcionais. Selecione qual deseja equipar:",
                    color=0x00ff00
                )
                
                for i, (inventory_id, drill_name, durability) in enumerate(available_drills[:10], 1):
                    drill_stats = get_drill_stats(drill_name)
                    if drill_stats:
                        materials_text = ", ".join([mat.replace("_", " ").title() for mat in drill_stats["materials"]])
                        embed.add_field(
                            name=f"{i}. {drill_name}",
                            value=f"Durabilidade: {durability} | Cooldown: {drill_stats['cooldown_hours']}h\nMateriais: {materials_text} | ID: {inventory_id}",
                            inline=False
                        )
                
                embed.set_footer(text="Use os botões numerados para selecionar a broca desejada")
                await ctx.send(embed=embed, view=view)

@bot.command(name="broca_equipada")
async def broca_equipada(ctx):
    """Ver qual broca está equipada"""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("""
            SELECT e.drill_name, i.durability FROM equipped_drills e JOIN inventory i ON e.inventory_id = i.inventory_id WHERE e.user_id = ?
        """, (ctx.author.id,))
        equipped = await cursor.fetchone()

        if not equipped:
            await ctx.send("❌ Você não tem nenhuma broca equipada. Use `!equiparbroca <nome>` para equipar uma.")
            return

        drill_name, durability = equipped
        drill_stats = get_drill_stats(drill_name)

        embed = discord.Embed(
            title="🔧 Broca Equipada",
            color=0x8B4513
        )

        embed.add_field(
            name="⛏️ Equipamento Atual",
            value=f"**{drill_name}**\nDurabilidade: {durability}",
            inline=True
        )

        if drill_stats:
            materials_text = ", ".join([mat.replace("_", " ").title() for mat in drill_stats["materials"]])
            embed.add_field(
                name="📊 Estatísticas",
                value=f"**Cooldown:** {drill_stats['cooldown_hours']}h\n**Materiais:** {materials_text}\n**Rendimento:** {drill_stats['min_amount']}-{drill_stats['max_amount']} itens",
                inline=True
            )

        embed.set_footer(text="Use !minerar para usar a broca equipada")
        await ctx.send(embed=embed)

@bot.command(name="minerar")
async def minerar(ctx, *, drill_name: str = None):
    async with aiosqlite.connect(DB_PATH) as db:
        # Sistema atualizado: SEMPRE requer uma broca mínima (Broca Lvl 0)
        if not drill_name:
            # Verificar se tem broca equipada
            cursor = await db.execute("""
                SELECT e.inventory_id, i.durability, e.drill_name
                FROM equipped_drills e
                JOIN inventory i ON e.inventory_id = i.inventory_id
                WHERE e.user_id = ? AND i.durability > 0
            """, (ctx.author.id,))
            equipped_drill = await cursor.fetchone()

            if not equipped_drill:
                await ctx.send("❌ **Para minerar, você precisa ter pelo menos uma Broca Lvl 0!**\n" +
                              "🛒 Compre uma broca na loja usando `!loja` → categoria Ferramentas\n" +
                              "🔧 Depois use `!equiparbroca <nome>` para equipá-la\n" +
                              "⛏️ Ou use `!minerar <nome da broca>` diretamente")
                return

            inventory_id, durability, drill_name = equipped_drill
        else:
            # Usar broca específica fornecida
            cursor = await db.execute("SELECT inventory_id, durability FROM inventory WHERE user_id = ? AND item_name = ? AND durability > 0 ORDER BY inventory_id LIMIT 1", (ctx.author.id, drill_name))
            drill = await cursor.fetchone()

            if not drill:
                await ctx.send(f"❌ Você não possui '{drill_name}' ou ela está quebrada.\n" +
                              "🛒 Compre uma nova na loja ou repare a existente!")
                return

            inventory_id, durability = drill

        drill_stats = get_drill_stats(drill_name)

        if not drill_stats:
            await ctx.send("❌ Broca não reconhecida. Brocas disponíveis: Broca Lvl 0 até Broca Lvl 7")
            return

        # Verificar cooldown específico da broca
        cooldown_seconds = drill_stats["cooldown_hours"] * 3600
        cursor = await db.execute("SELECT last_mining FROM mining_cooldown WHERE user_id = ?", (ctx.author.id,))
        cooldown_data = await cursor.fetchone()

        now = datetime.datetime.utcnow()

        if cooldown_data:
            last_mining = datetime.datetime.fromisoformat(cooldown_data[0])
            time_diff = now - last_mining

            if time_diff.total_seconds() < cooldown_seconds:
                hours_left = (cooldown_seconds - time_diff.total_seconds()) / 3600
                await ctx.send(f"⏳ Aguarde {hours_left:.1f} horas para minerar novamente com esta broca.")
                return

        # Usar broca (reduzir durabilidade)
        new_durability = durability - 1
        if new_durability <= 0:
            await db.execute("UPDATE inventory SET durability = 0 WHERE inventory_id = ?", (inventory_id,))
            # Remover broca equipada se ela quebrou
            await db.execute("DELETE FROM equipped_drills WHERE inventory_id = ?", (inventory_id,))
            drill_broken = True
        else:
            await db.execute("UPDATE inventory SET durability = ? WHERE inventory_id = ?", (new_durability, inventory_id))
            drill_broken = False

        # Gerar materiais baseado nas estatísticas da broca
        total_items = random.randint(drill_stats["min_amount"], drill_stats["max_amount"])
        found_materials = {"sucatas": 0, "cristal_foco": 0, "dedlanita": 0}

        for _ in range(total_items):
            rand = random.random()
            cumulative = 0
            for material in drill_stats["materials"]:
                cumulative += drill_stats["rates"][material]
                if rand <= cumulative:
                    found_materials[material] += 1
                    break

        # Atualizar materiais do usuário
        await db.execute('''
            INSERT INTO materials (user_id, sucatas, cristal_foco, dedlanita)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                sucatas = sucatas + excluded.sucatas,
                cristal_foco = cristal_foco + excluded.cristal_foco,
                dedlanita = dedlanita + excluded.dedlanita
        ''', (ctx.author.id,
              found_materials["sucatas"],
              found_materials["cristal_foco"],
              found_materials["dedlanita"]))

        # Atualizar cooldown
        await db.execute('''
            INSERT INTO mining_cooldown (user_id, last_mining) VALUES (?, ?)
            ON CONFLICT(user_id) DO UPDATE SET last_mining = excluded.last_mining
        ''', (ctx.author.id, now.isoformat()))

        await db.commit()

        # Mostrar resultados
        results = []
        material_names = {
            "sucatas": "Sucatas",
            "cristal_foco": "Cristal de Foco",
            "dedlanita": "Dedlanita"
        }

        for material, amount in found_materials.items():
            if amount > 0:
                results.append(f"{amount}x {material_names[material]}")

        embed = discord.Embed(
            title=f"⛏️ Mineração com {drill_name}",
            description=f"Você encontrou {total_items} itens: {', '.join(results)}",
            color=0x8B4513
        )

        if drill_broken:
            embed.add_field(
                name="⚠️ Equipamento",
                value=f"{drill_name} quebrou após o uso e foi desequipada!",
                inline=True
            )
        else:
            status_text = f"{drill_name} - Durabilidade: {new_durability}"
            embed.add_field(
                name="🔧 Equipamento",
                value=status_text,
                inline=True
            )

        embed.set_footer(text=f"Próxima mineração em {drill_stats['cooldown_hours']} horas")
        await ctx.send(embed=embed)

# ==========================
# SISTEMA DE DESMANCHE
# ==========================

@bot.command(name="desmanchar")
async def desmanchar(ctx, *args):
    if len(args) == 0:
        await ctx.send("❌ Uso: `!desmanchar <item>` ou `!desmanchar <item> <ID>`")
        return

    # Parse arguments
    if len(args) >= 2:
        try:
            inventory_id = int(args[-1])
            item_name = " ".join(args[:-1]).strip()
        except ValueError:
            inventory_id = None
            item_name = " ".join(args).strip()
    else:
        inventory_id = None
        item_name = " ".join(args).strip()

    async with aiosqlite.connect(DB_PATH) as db:
        # Encontrar item
        if inventory_id:
            cursor = await db.execute("SELECT inventory_id, item_name, durability FROM inventory WHERE user_id = ? AND item_name = ? AND inventory_id = ?", (ctx.author.id, item_name, inventory_id))
        else:
            cursor = await db.execute("SELECT inventory_id, item_name, durability FROM inventory WHERE user_id = ? AND item_name = ? ORDER BY inventory_id LIMIT 1", (ctx.author.id, item_name))

        item = await cursor.fetchone()

        if not item:
            # Try to find similar items
            if inventory_id:
                cursor = await db.execute("SELECT inventory_id, item_name, durability FROM inventory WHERE user_id = ? AND item_name LIKE ? AND inventory_id = ?", (ctx.author.id, f"%{item_name}%", inventory_id))
            else:
                cursor = await db.execute("SELECT inventory_id, item_name, durability FROM inventory WHERE user_id = ? AND item_name LIKE ? ORDER BY inventory_id LIMIT 1", (ctx.author.id, f"%{item_name}%"))

            item = await cursor.fetchone()

            if not item:
                await ctx.send(f"❌ Item '{item_name}' não encontrado no seu inventário.")
                return

        inventory_id, found_item_name, durability = item

        # Só pode desmanchar itens com durabilidade reduzida
        if durability > 0:
            await ctx.send("❌ Só é possível desmanchar itens quebrados (durabilidade 0)!")
            return

        # Buscar preço original
        cursor = await db.execute("SELECT price FROM shop_stock WHERE item_name = ?", (found_item_name,))
        price_data = await cursor.fetchone()

        if not price_data:
            await ctx.send("❌ Dados do item não encontrados.")
            return

        original_price = price_data[0]

        # Calcular materiais baseado no preço
        materials_gained = {}

        # Sucatas sempre ganhas (baseado no preço)
        materials_gained["sucatas"] = max(1, original_price // 200)

        # Cristal de Foco para itens mais caros
        if original_price >= 2000:
            materials_gained["cristal_foco"] = max(1, original_price // 1000)

        # Dedlanita para itens muito caros
        if original_price >= 3500:
            materials_gained["dedlanita"] = max(1, original_price // 2500)

        # Remover item do inventário
        await db.execute("DELETE FROM inventory WHERE inventory_id = ?", (inventory_id,))

        # Adicionar materiais
        await db.execute('''
            INSERT INTO materials (user_id, sucatas, cristal_foco, dedlanita)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                sucatas = sucatas + excluded.sucatas,
                cristal_foco = cristal_foco + excluded.cristal_foco,
                dedlanita = dedlanita + excluded.dedlanita
        ''', (ctx.author.id,
              materials_gained.get("sucatas", 0),
              materials_gained.get("cristal_foco", 0),
              materials_gained.get("dedlanita", 0)))

        await db.commit()

        # Mostrar resultados
        results = []
        for material, amount in materials_gained.items():
            if amount > 0:
                material_names = {
                    "sucatas": "Sucatas",
                    "cristal_foco": "Cristal de Foco",
                    "dedlanita": "Dedlanita"
                }
                results.append(f"{amount}x {material_names[material]}")

        embed = discord.Embed(
            title="🔧 Item Desmanchado!",
            description=f"Você desmanchou {found_item_name} e obteve: {', '.join(results)}",
            color=0x8B4513
        )

        await ctx.send(embed=embed)

# ==========================
# MERCADO NEGRO - VENDER
# ==========================

@bot.command(name="contrabando_vender")
async def contrabando_vender(ctx, *args):
    if len(args) < 3:
        await ctx.send("❌ Uso: `!contrabando_vender <item> <sucatas> <cristal> [dedlanita] [ID]`")
        return

    # Parse argumentos
    try:
        if len(args) == 4:  # item, sucatas, cristal, dedlanita
            item_name, sucatas_str, cristal_str, dedlanita_str = args
            sucatas = int(sucatas_str)
            cristal_foco = int(cristal_str)
            dedlanita = int(dedlanita_str)
            inventory_id = None
        elif len(args) == 5:  # item, sucatas, cristal, dedlanita, ID
            item_name, sucatas_str, cristal_str, dedlanita_str, id_str = args
            sucatas = int(sucatas_str)
            cristal_foco = int(cristal_str)
            dedlanita = int(dedlanita_str)
            inventory_id = int(id_str)
        else:  # item, sucatas, cristal (sem dedlanita)
            item_name, sucatas_str, cristal_str = args[:3]
            sucatas = int(sucatas_str)
            cristal_foco = int(cristal_str)
            dedlanita = 0
            inventory_id = None
    except ValueError:
        await ctx.send("❌ Valores de materiais devem ser números inteiros.")
        return

    async with aiosqlite.connect(DB_PATH) as db:
        # Encontrar item no inventário
        if inventory_id:
            cursor = await db.execute("SELECT inventory_id, item_name, durability FROM inventory WHERE user_id = ? AND item_name = ? AND inventory_id = ?", (ctx.author.id, item_name, inventory_id))
        else:
            cursor = await db.execute("SELECT inventory_id, item_name, durability FROM inventory WHERE user_id = ? AND item_name = ? ORDER BY inventory_id LIMIT 1", (ctx.author.id, item_name))

        item = await cursor.fetchone()

        if not item:
            await ctx.send(f"❌ Item '{item_name}' não encontrado no seu inventário.")
            return

        inventory_id, found_item_name, durability = item

        # Só pode contrabandear itens com durabilidade reduzida
        cursor = await db.execute("SELECT durability, price FROM shop_stock WHERE item_name = ?", (found_item_name,))
        shop_data = await cursor.fetchone()

        if not shop_data:
            await ctx.send("❌ Dados do item não encontrados.")
            return

        max_durability, original_price = shop_data

        if max_durability > 0 and durability >= max_durability:
            await ctx.send("❌ Só é possível contrabandear equipamentos com durabilidade já reduzida!")
            return

        # Verificar regras de valor
        if original_price >= 2000 and cristal_foco == 0:
            await ctx.send("❌ Itens acima de 2000 CG devem incluir Cristal de Foco no preço!")
            return

        if original_price >= 3500 and dedlanita == 0:
            await ctx.send("❌ Itens acima de 3500 CG devem incluir Dedlanita no preço!")
            return

        # Verificar valor mínimo (30% do preço original)
        min_value = original_price * 0.3
        total_value = (sucatas * 100) + (cristal_foco * 350) + (dedlanita * 600)

        if total_value < min_value:
            await ctx.send(f"❌ Preço muito baixo! Valor mínimo: {min_value:.0f} CG (equivalente em materiais)")
            return

        # Remover item do inventário
        await db.execute("DELETE FROM inventory WHERE inventory_id = ?", (inventory_id,))

        # Adicionar ao mercado negro
        cursor = await db.execute("SELECT category FROM shop_stock WHERE item_name = ?", (found_item_name,))
        category = (await cursor.fetchone())[0]

        await db.execute('''
            INSERT INTO contraband_market (user_id, item_name, category, durability, original_price, asking_price, sucatas, cristal_foco, dedlanita)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (ctx.author.id, found_item_name, category, durability, original_price, int(total_value), sucatas, cristal_foco, dedlanita))

        await db.commit()

        embed = discord.Embed(
            title="🖤 Item Listado no Mercado Negro!",
            description=f"**{found_item_name}** foi listado por:",
            color=0x2F2F2F
        )

        price_details = []
        if sucatas > 0:
            price_details.append(f"{sucatas}x Sucatas")
        if cristal_foco > 0:
            price_details.append(f"{cristal_foco}x Cristal")
        if dedlanita > 0:
            price_details.append(f"{dedlanita}x Dedlanita")

        embed.add_field(
            name="💰 Preço Pedido",
            value=" + ".join(price_details),
            inline=False
        )

        embed.add_field(
            name="⚡ Durabilidade",
            value=f"{durability}/{max_durability}" if max_durability > 0 else "Uso único",
            inline=True
        )

        embed.add_field(
            name="💎 Valor Total",
            value=f"{int(total_value)} CG equivalente",
            inline=True
        )

        await ctx.send(embed=embed)

# ==========================
# MERCADO NEGRO - VER ITENS
# ==========================

@bot.command(name="mercado_negro")
async def mercado_negro(ctx, category: str = "todas"):
    async with aiosqlite.connect(DB_PATH) as db:
        if category.lower() == "todas":
            cursor = await db.execute('''
                SELECT listing_id, item_name, category, durability, original_price, sucatas, cristal_foco, dedlanita, user_id
                FROM contraband_market ORDER BY created_at DESC LIMIT 10
            ''')
        else:
            cursor = await db.execute('''
                SELECT listing_id, item_name, category, durability, original_price, sucatas, cristal_foco, dedlanita, user_id
                FROM contraband_market WHERE LOWER(category) = ? ORDER BY created_at DESC LIMIT 10
            ''', (category.lower(),))

        items = await cursor.fetchall()

    if not items:
        await ctx.send("🖤 Nenhum item disponível no mercado negro.")
        return

    embed = discord.Embed(
        title="🖤 Mercado Negro",
        description="Itens contrabandeados disponíveis:",
        color=0x2F2F2F
    )

    for listing_id, item_name, cat, durability, original_price, sucatas, cristal_foco, dedlanita, seller_id in items:
        try:
            seller = await bot.fetch_user(seller_id)
            seller_name = seller.name
        except:
            seller_name = "Desconhecido"

        price_parts = []
        if sucatas > 0:
            price_parts.append(f"{sucatas} Sucatas")
        if cristal_foco > 0:
            price_parts.append(f"{cristal_foco} Cristal")
        if dedlanita > 0:
            price_parts.append(f"{dedlanita} Dedlanita")

        # Buscar durabilidade máxima
        cursor = await db.execute("SELECT durability FROM shop_stock WHERE item_name = ?", (item_name,))
        shop_data = await cursor.fetchone()
        max_dur = shop_data[0] if shop_data else 0

        dur_text = f"{durability}/{max_dur}" if max_dur > 0 else "Uso único"

        embed.add_field(
            name=f"ID {listing_id}: {item_name}",
            value=f"**Preço:** {' + '.join(price_parts)}\n**Durabilidade:** {dur_text}\n**Vendedor:** {seller_name}",
            inline=False
        )

    embed.set_footer(text="Use !contrabando_comprar <ID> para comprar")
    await ctx.send(embed=embed)

# ==========================
# MERCADO NEGRO - COMPRAR
# ==========================

@bot.command(name="contrabando_comprar")
async def contrabando_comprar(ctx, listing_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        # Buscar item no mercado
        cursor = await db.execute('''
            SELECT user_id, item_name, category, durability, sucatas, cristal_foco, dedlanita
            FROM contraband_market WHERE listing_id = ?
        ''', (listing_id,))
        listing = await cursor.fetchone()

        if not listing:
            await ctx.send("❌ Item não encontrado no mercado negro.")
            return

        seller_id, item_name, category, durability, req_sucatas, req_cristal, req_dedlanita = listing

        if seller_id == ctx.author.id:
            await ctx.send("❌ Você não pode comprar seu próprio item!")
            return

        # Verificar se comprador tem materiais suficientes
        cursor = await db.execute("SELECT sucatas, cristal_foco, dedlanita FROM materials WHERE user_id = ?", (ctx.author.id,))
        buyer_materials = await cursor.fetchone()

        if not buyer_materials:
            buyer_sucatas, buyer_cristal, buyer_dedlanita = 0, 0, 0
        else:
            buyer_sucatas, buyer_cristal, buyer_dedlanita = buyer_materials

        if (buyer_sucatas < req_sucatas or
            buyer_cristal < req_cristal or
            buyer_dedlanita < req_dedlanita):
            await ctx.send(f"❌ Materiais insuficientes! Você precisa de: {req_sucatas} Sucatas, {req_cristal} Cristal de Foco, {req_dedlanita} Dedlanita")
            return

        # Realizar transação
        # Remover materiais do comprador
        await db.execute('''
            UPDATE materials SET
                sucatas = sucatas - ?,
                cristal_foco = cristal_foco - ?,
                dedlanita = dedlanita - ?
            WHERE user_id = ?
        ''', (req_sucatas, req_cristal, req_dedlanita, ctx.author.id))

        # Adicionar materiais ao vendedor
        await db.execute('''
            INSERT INTO materials (user_id, sucatas, cristal_foco, dedlanita)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                sucatas = sucatas + excluded.sucatas,
                cristal_foco = cristal_foco + excluded.cristal_foco,
                dedlanita = dedlanita + excluded.dedlanita
        ''', (seller_id, req_sucatas, req_cristal, req_dedlanita))

        # Adicionar item ao inventário do comprador
        await db.execute('''
            INSERT INTO inventory (user_id, item_name, category, durability, repair_count)
            VALUES (?, ?, ?, ?, 0)
        ''', (ctx.author.id, item_name, category, durability))

        # Remover item do mercado
        await db.execute("DELETE FROM contraband_market WHERE listing_id = ?", (listing_id,))

        await db.commit()

        embed = discord.Embed(
            title="🖤 Compra no Mercado Negro Realizada!",
            description=f"Você adquiriu **{item_name}** com sucesso!",
            color=0x2F2F2F
        )

        price_paid = []
        if req_sucatas > 0:
            price_paid.append(f"{req_sucatas}x Sucatas")
        if req_cristal > 0:
            price_paid.append(f"{req_cristal}x Cristal de Foco")
        if req_dedlanita > 0:
            price_paid.append(f"{req_dedlanita}x Dedlanita")

        embed.add_field(
            name="💰 Preço Pago",
            value=" + ".join(price_paid),
            inline=False
        )

        # Buscar durabilidade máxima
        cursor = await db.execute("SELECT durability FROM shop_stock WHERE item_name = ?", (item_name,))
        shop_data = await cursor.fetchone()
        max_dur = shop_data[0] if shop_data else 0

        embed.add_field(
            name="⚡ Durabilidade",
            value=f"{durability}/{max_dur}" if max_dur > 0 else "Uso único",
            inline=True
        )

        await ctx.send(embed=embed)

# ==========================
# VENDER MATERIAIS NA LOJA
# ==========================
# Mapeia nomes de materiais para colunas do DB e preços
material_data = {
    "sucata": {"db_col": "sucatas", "price": 100, "display_name": "Sucata"},
    "sucatas": {"db_col": "sucatas", "price": 100, "display_name": "Sucata"},
    "cristal": {"db_col": "cristal_foco", "price": 350, "display_name": "Cristal de Foco"},
    "cristal de foco": {"db_col": "cristal_foco", "price": 350, "display_name": "Cristal de Foco"},
    "dedlanita": {"db_col": "dedlanita", "price": 600, "display_name": "Dedlanita"},
}

@bot.command(name="vender_material")
async def vender_material(ctx, material_name: str, quantity: int = 1):
    """Vende materiais do seu saldo por créditos."""
    material_name_lower = material_name.lower().strip()

    if material_name_lower not in material_data:
        await ctx.send(f"❌ Material '{material_name}' desconhecido. Tente: Sucata, Cristal de Foco, ou Dedlanita.")
        return

    if not isinstance(quantity, int) or quantity <= 0:
        await ctx.send("❌ A quantidade deve ser um número inteiro positivo.")
        return

    material_info = material_data[material_name_lower]
    db_column = material_info["db_col"]
    price_per_unit = material_info["price"]
    display_name = material_info["display_name"]

    async with aiosqlite.connect(DB_PATH) as db:
        # 1. Verificar o saldo de material do usuário na tabela 'materials'
        cursor = await db.execute(f"SELECT {db_column} FROM materials WHERE user_id = ?", (ctx.author.id,))
        row = await cursor.fetchone()

        current_amount = row[0] if row else 0

        if current_amount < quantity:
            await ctx.send(f"❌ Você não tem material suficiente. Você tem {current_amount}x {display_name}, mas tentou vender {quantity}.")
            return

        # 2. Calcular o valor total da venda
        total_sale_value = quantity * price_per_unit

        # 3. Atualizar a tabela de materiais, subtraindo a quantidade vendida
        new_material_amount = current_amount - quantity
        await db.execute(f"UPDATE materials SET {db_column} = ? WHERE user_id = ?", (new_material_amount, ctx.author.id))

        # 4. Atualizar os créditos do usuário na tabela 'users'
        await db.execute('''
            INSERT INTO users (user_id, credits) VALUES (?, ?)
            ON CONFLICT(user_id) DO UPDATE SET credits = credits + ?
        ''', (ctx.author.id, total_sale_value, total_sale_value))

        await db.commit()

        # 5. Obter o novo saldo de créditos para exibir na mensagem
        new_credits_balance = await get_user_credits(ctx.author.id)

        await ctx.send(f"✅ Você vendeu {quantity}x {display_name} por {total_sale_value} CG. Seu novo saldo é {new_credits_balance} CG.")

@vender_material.error
async def vender_material_error(ctx, error):
    if isinstance(error, commands.BadArgument):
        await ctx.send("❌ Uso incorreto. Formato: `!vender_material <nome_do_material> [quantidade]`\nA quantidade deve ser um número.")
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("❌ Por favor, especifique o material a ser vendido. Formato: `!vender_material <nome_do_material> [quantidade]`")
    else:
        print(f"Erro inesperado no comando vender_material: {error}")
        await ctx.send(" ocorreu um erro ao processar o comando. Por favor, contate um administrador.")
# ==========================
# COMANDOS ADMINISTRATIVOS
# ==========================

@bot.command(name="addcg")
@is_admin()
async def addcg(ctx, member: discord.Member, amount: int):
    if amount <= 0:
        await ctx.send("❌ Quantidade deve ser maior que zero.")
        return

    await add_credits_to_user(member.id, amount)
    new_credits = await get_user_credits(member.id)
    await ctx.send(f"✅ Adicionados {amount} CG para {member.name}. Novo saldo: {new_credits} CG.")

@bot.command(name="removercg")
@is_admin()
async def removercg(ctx, member: discord.Member, amount: int):
    if amount <= 0:
        await ctx.send("❌ Quantidade deve ser maior que zero.")
        return

    success = await remove_credits_from_user(member.id, amount)
    if not success:
        current_credits = await get_user_credits(member.id)
        await ctx.send(f"❌ {member.name} possui apenas {current_credits} CG.")
        return

    new_credits = await get_user_credits(member.id)
    await ctx.send(f"✅ Removidos {amount} CG de {member.name}. Novo saldo: {new_credits} CG.")

@bot.command(name="additem")
@is_admin()
async def additem(ctx, member: discord.Member, *, args: str):
    # args esperado: "<nome do item>" [quantidade]
    args_split = args.rsplit(" ", 1)
    try:
        quantity = int(args_split[-1])
        item_name = args_split[0]
    except ValueError:
        quantity = 1
        item_name = args

    item_name = item_name.strip()

    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT category, durability FROM shop_stock WHERE item_name = ?", (item_name,))
        item_data = await cursor.fetchone()

        if not item_data:
            await ctx.send("❌ Item não encontrado na loja.")
            return

        category, durability = item_data

        # Add items individually without worrying about unique constraints
        added_count = 0
        for _ in range(quantity):
            try:
                await db.execute('''
                    INSERT INTO inventory (user_id, item_name, category, durability, repair_count)
                    VALUES (?, ?, ?, ?, 0)
                ''', (member.id, item_name, category, durability))
                added_count += 1
            except Exception as e:
                # Skip this iteration if there's an error
                print(f"Error adding item: {e}") # Log the error for debugging
                continue

        await db.commit()

    await ctx.send(f"✅ Adicionados {added_count}x {item_name} para {member.name}.")

@bot.command(name="removeritem")
@is_admin()
async def removeritem(ctx, member: discord.Member, *, args: str):
    # args esperado: "<nome do item>" [quantidade]
    args_split = args.rsplit(" ", 1)
    try:
        quantity = int(args_split[-1])
        item_name = args_split[0]
    except ValueError:
        quantity = 1
        item_name = args

    item_name = item_name.strip()

    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT inventory_id FROM inventory WHERE user_id = ? AND item_name = ?", (member.id, item_name))
        items = await cursor.fetchall()

        if not items:
            await ctx.send(f"❌ {member.name} não possui esse item.")
            return

        # Remove up to 'quantity' items
        removed_count = 0
        for i in range(min(quantity, len(items))):
            inventory_id = items[i][0]
            await db.execute("DELETE FROM inventory WHERE inventory_id = ?", (inventory_id,))
            removed_count += 1

        await db.commit()
        await ctx.send(f"✅ Removidos {removed_count}x {item_name} do inventário de {member.name}.")

# ==========================
# COMANDOS DE RANKING (STAFF)
# ==========================

@bot.command(name="addvitoria")
@is_admin()
async def add_vitoria(ctx, member: discord.Member, rank_type: str, victories: int = 1):
    rank_types = {
        "corrida": "racing",
        "racing": "racing",
        "sabre": "lightsaber",
        "lightsaber": "lightsaber",
        "sniper": "sniper",
        "blaster": "blaster"
    }

    if rank_type.lower() not in rank_types:
        await ctx.send("❌ Tipo de ranking inválido. Use: corrida, sabre, sniper, blaster")
        return

    if victories <= 0:
        await ctx.send("❌ Número de vitórias deve ser maior que zero.")
        return

    db_rank_type = rank_types[rank_type.lower()]

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('''
            INSERT INTO rankings (user_id, rank_type, wins) VALUES (?, ?, ?)
            ON CONFLICT(user_id, rank_type) DO UPDATE SET wins = wins + excluded.wins
        ''', (member.id, db_rank_type, victories))
        await db.commit()

        # Buscar total atualizado
        cursor = await db.execute("SELECT wins FROM rankings WHERE user_id = ? AND rank_type = ?", (member.id, db_rank_type))
        row = await cursor.fetchone()
        total_wins = row[0] if row else 0

    rank_display = {
        "racing": "🏁 Corrida",
        "lightsaber": "⚔️ Duelo de Sabre",
        "sniper": "🎯 Duelo de Sniper",
        "blaster": "🔫 Duelo de Blaster"
    }

    await ctx.send(f"✅ Adicionadas {victories} vitórias em {rank_display[db_rank_type]} para {member.name}. Total: {total_wins} vitórias.")

@bot.command(name="removervitoria")
@is_admin()
async def remover_vitoria(ctx, member: discord.Member, rank_type: str, victories: int = 1):
    rank_types = {
        "corrida": "racing",
        "racing": "racing",
        "sabre": "lightsaber",
        "lightsaber": "lightsaber",
        "sniper": "sniper",
        "blaster": "blaster"
    }

    if rank_type.lower() not in rank_types:
        await ctx.send("❌ Tipo de ranking inválido. Use: corrida, sabre, sniper, blaster")
        return

    if victories <= 0:
        await ctx.send("❌ Número de vitórias deve ser maior que zero.")
        return

    db_rank_type = rank_types[rank_type.lower()]

    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT wins FROM rankings WHERE user_id = ? AND rank_type = ?", (member.id, db_rank_type))
        row = await cursor.fetchone()
        current_wins = row[0] if row else 0

        if current_wins == 0:
            await ctx.send(f"❌ {member.name} não possui vitórias em {rank_type} para remover.")
            return

        new_wins = max(0, current_wins - victories)
        await db.execute('''
            UPDATE rankings SET wins = ? WHERE user_id = ? AND rank_type = ?
        ''', (new_wins, member.id, db_rank_type))
        await db.commit()

    rank_display = {
        "racing": "🏁 Corrida",
        "lightsaber": "⚔️ Duelo de Sabre",
        "sniper": "🎯 Duelo de Sniper",
        "blaster": "🔫 Duelo de Blaster"
    }

    await ctx.send(f"✅ Removidas {victories} vitórias em {rank_display[db_rank_type]} de {member.name}. Total: {new_wins} vitórias.")

# ==========================
# VENDER ITENS
# ==========================

@bot.command(name="vender")
async def vender(ctx, *args):
    if len(args) == 0:
        await ctx.send("❌ Uso: `!vender <item>` ou `!vender <item> <ID>`")
        return

    # Join all arguments except the last one if it's a number (ID)
    if len(args) >= 2:
        try:
            inventory_id = int(args[-1])
            item_name = " ".join(args[:-1]).strip()
        except ValueError:
            inventory_id = None
            item_name = " ".join(args).strip()
    else:
        inventory_id = None
        item_name = " ".join(args).strip()

    async with aiosqlite.connect(DB_PATH) as db:
        if inventory_id:
            cursor = await db.execute("SELECT inventory_id, item_name, durability FROM inventory WHERE user_id = ? AND item_name = ? AND inventory_id = ?", (ctx.author.id, item_name, inventory_id))
        else:
            cursor = await db.execute("SELECT inventory_id, item_name, durability FROM inventory WHERE user_id = ? AND item_name = ? ORDER BY inventory_id LIMIT 1", (ctx.author.id, item_name))

        item = await cursor.fetchone()

        if not item:
            # Try to find similar items if exact match fails (case-insensitive)
            if inventory_id:
                cursor = await db.execute("SELECT inventory_id, item_name, durability FROM inventory WHERE user_id = ? AND LOWER(item_name) LIKE LOWER(?) AND inventory_id = ?", (ctx.author.id, f"%{item_name}%", inventory_id))
            else:
                cursor = await db.execute("SELECT inventory_id, item_name, durability FROM inventory WHERE user_id = ? AND LOWER(item_name) LIKE LOWER(?) ORDER BY inventory_id LIMIT 1", (ctx.author.id, f"%{item_name}%"))

            item = await cursor.fetchone()

            if not item:
                if inventory_id:
                    await ctx.send(f"❌ Item '{item_name}' com ID {inventory_id} não encontrado no seu inventário.")
                else:
                    await ctx.send(f"❌ Item '{item_name}' não encontrado no seu inventário. Use `!inventario` para ver seus itens.")
                return

        inventory_id, found_item_name, durability = item

        # Verificar se item está quebrado ou com durabilidade reduzida
        cursor = await db.execute("SELECT durability FROM shop_stock WHERE item_name = ?", (found_item_name,))
        shop_data = await cursor.fetchone()

        if not shop_data:
            await ctx.send("❌ Dados do item na loja não encontrados.")
            return

        max_durability = shop_data[0]

        # Verificar se item está quebrado ou com durabilidade reduzida
        if durability <= 0:
            await ctx.send("❌ Esse item está quebrado e não pode ser vendido.")
            return
        elif max_durability > 0 and durability < max_durability:
            await ctx.send("❌ Esse item tem durabilidade reduzida e não pode ser vendido. Use `!reparar` para restaurá-lo primeiro.")
            return

        cursor = await db.execute("SELECT price FROM shop_stock WHERE item_name = ?", (found_item_name,))
        price_row = await cursor.fetchone()

        if not price_row:
            await ctx.send("❌ Preço do item não encontrado.")
            return

        price = price_row[0]
        earnings = price

        await db.execute("DELETE FROM inventory WHERE inventory_id = ?", (inventory_id,))

        # Adicionar earnings ao saldo do usuário
        await add_credits_to_user(ctx.author.id, earnings)

        await db.commit()

        new_credits = await get_user_credits(ctx.author.id)
        await ctx.send(f"✅ Vendido {found_item_name} (ID: {inventory_id}) por {earnings} CG. Saldo: {new_credits} CG.")

# ==========================
# RANKING
# ==========================

@bot.command(name="ranking")
async def ranking(ctx):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT user_id, credits FROM users ORDER BY credits DESC LIMIT 10")
        rows = await cursor.fetchall()

    embed = discord.Embed(
        title="🏆 Ranking dos usuários mais ricos",
        color=0x00ff00
    )

    for i, (user_id, credits) in enumerate(rows, start=1):
        try:
            user = await bot.fetch_user(user_id)
            embed.add_field(name=f"{i}. {user.name}", value=f"{credits} CG", inline=False)
        except:
            embed.add_field(name=f"{i}. Usuário Desconhecido", value=f"{credits} CG", inline=False)


    await ctx.send(embed=embed)

# ==========================
# AJUDA COM INTERFACE INTERATIVA
# ==========================

class AjudaView(View):
    def __init__(self, ctx):
        super().__init__(timeout=120)
        self.ctx = ctx
        self.current_category = "main"

    async def update_help_message(self, interaction=None):
        if self.current_category == "main":
            embed = discord.Embed(
                title="📚 Ajuda do Bot Star Wars RP",
                description="Selecione uma categoria para ver os comandos específicos:",
                color=0x00ff00
            )

            embed.add_field(
                name="📋 Categorias Disponíveis",
                value=(
                    "💰 **Economia** - Comandos de créditos e saldo\n"
                    "🛒 **Loja & Inventário** - Compras, vendas e itens\n"
                    "👤 **Perfil** - Customização do seu perfil\n"
                    "🏆 **Rankings** - Competições e classificações\n"
                    "🖤 **Contrabando** - Mineração e mercado negro\n"
                    "🎴 **TCG** - Trading Card Game\n"
                    "💰 **Mercado Cartas** - Compra e venda de cartas\n"
                    "⚙️ **Utilitários** - Comandos úteis gerais\n"
                    "🔧 **Staff** - Comandos administrativos\n"
                    "🏛️ **Facções** - Sistema de facções"
                ),
                inline=False
            )

        elif self.current_category == "economia":
            embed = discord.Embed(title="💰 Economia", color=0x00ff00)
            embed.add_field(
                name="Comandos Disponíveis:",
                value=(
                    "`!presença` - Resgate 100 CG do seu treino\n"
                    "`!saldo [@usuário]` - Ver créditos galácticos\n"
                    "`!transferir @usuário <quantidade>` - Transferir créditos\n"
                    "`!ranking` - Ver ranking dos mais ricos"
                ),
                inline=False
            )

        elif self.current_category == "loja":
            embed = discord.Embed(title="🛒 Loja & Inventário", color=0x00ff00)
            embed.add_field(
                name="Comandos Disponíveis:",
                value=(
                    "`!loja` - Abre a loja com categorias interativas\n"
                    "`!comprar <item> [quantidade]` - Comprar item na loja\n"
                    "`!inventario [@usuário]` - Ver itens no inventário\n"
                    "`!detalhes <item>` - Ver detalhes de um item específico\n"
                    "`!usar <item> [ID]` - Usar um item do inventário\n"
                    "`!reparar <item> [ID]` - Reparar um item quebrado\n"
                    "`!vender <item> [ID]` - Vender um item do inventário\n"
                    "`!descartar <item> [ID]` - Descartar um item"
                ),
                inline=False
            )

        elif self.current_category == "perfil":
            embed = discord.Embed(title="👤 Perfil & Customização", color=0x00ff00)
            embed.add_field(
                name="Comandos Disponíveis:",
                value=(
                    "`!perfil [@usuário]` - Ver perfil interativo personalizado\n"
                    "`!setbio <texto>` - Definir biografia do perfil\n"
                    "`!settitle <título>` - Definir título do perfil\n"
                    "`!setfaction <facção>` - Definir facção\n"
                    "`!setweapon <arma>` - Definir arma favorita\n"
                    "`!setcolor <hex>` - Definir cor do perfil (ex: FF0000)"
                ),
                inline=False
            )

        elif self.current_category == "rankings":
            embed = discord.Embed(title="🏆 Rankings de Competições", color=0x00ff00)
            embed.add_field(
                name="Comandos Disponíveis:",
                value=(
                    "`!rankings [tipo]` - Ver rankings de competições\n"
                    "**Tipos disponíveis:** corrida, sabre, sniper, blaster, all"
                ),
                inline=False
            )

        elif self.current_category == "contrabando":
            embed = discord.Embed(title="🖤 Sistema de Contrabando & Mineração", color=0x00ff00)
            embed.add_field(
                name="Comandos de Mineração:",
                value=(
                    "`!minerar [broca]` - Minerar materiais (usa broca equipada se não especificar)\n"
                    "`!equiparbroca <nome>` - Equipar uma broca para uso automático\n"
                    "`!broca_equipada` - Ver qual broca está equipada\n"
                    "`!desmanchar <item> [ID]` - Desmanchar itens quebrados por materiais"
                ),
                inline=False
            )
            embed.add_field(
                name="Comandos de Mercado:",
                value=(
                    "`!mercado_negro [categoria]` - Ver mercado negro\n"
                    "`!contrabando_vender <item> <sucatas> <cristal> [dedlanita] [ID]` - Vender no mercado negro\n"
                    "`!contrabando_comprar <ID>` - Comprar do mercado negro\n"
                    "`!vender_material <material> <quantidade>` - Vender materiais na loja oficial"
                ),
                inline=False
            )

        elif self.current_category == "tcg":
            embed = discord.Embed(title="🎴 TCG Star Wars Unlimited", color=0x00ff00)
            embed.add_field(
                name="Comandos Disponíveis:",
                value=(
                    "`!booster [quantidade]` - Comprar 1-50 booster packs (450 CG cada)\n"
                    "`!colecao [@usuário]` - Ver coleção de cartas (mostra IDs)\n"
                    "`!carta <nome ou ID>` - Ver detalhes de uma carta específica\n"
                    "`!trocar @usuário <meu_ID> <ID_dele>` - Propor troca usando IDs\n"
                    "`!aceitar_troca` - Aceitar última proposta recebida\n"
                    "`!rejeitar_troca` - Rejeitar última proposta recebida\n"
                    "`!minhas_trocas` - Ver suas propostas pendentes"
                ),
                inline=False
            )
        elif self.current_category == "mercado_cartas":
            embed = discord.Embed(title="💰 Mercado de Cartas", color=0x00ff00)
            embed.add_field(
                name="Comandos Disponíveis:",
                value=(
                    "`!vender_carta <preço> <ID_carta>` - Colocar carta à venda usando ID\n"
                    "`!mercado_cartas [raridade]` - Ver cartas à venda (mostra nomes + IDs)\n"
                    "`!comprar_carta <Sale_ID>` - Comprar carta de outro jogador\n"
                    "`!minhas_vendas` - Ver suas cartas à venda\n"
                    "`!cancelar_venda <Sale_ID>` - Cancelar uma venda"
                ),
                inline=False
            )

        elif self.current_category == "staff":
            embed = discord.Embed(title="🔧 Comandos Staff", color=0x00ff00)
            embed.add_field(
                name="Gestão de Usuários:",
                value=(
                    "`!addcg @usuário <quantidade>` - Adicionar créditos\n"
                    "`!removercg @usuário <quantidade>` - Remover créditos\n"
                    "`!additem @usuário <item> [qtd]` - Adicionar item ao inventário\n"
                    "`!removeritem @usuário <item> [qtd]` - Remover item do inventário"
                ),
                inline=False
            )
            embed.add_field(
                name="Sistema de Rankings:",
                value=(
                    "`!addvitoria @usuário <tipo> [qtd]` - Adicionar vitórias (corrida, sabre, sniper, blaster)\n"
                    "`!removervitoria @usuário <tipo> [qtd]` - Remover vitórias"
                ),
                inline=False
            )
            embed.add_field(
                name="Administração Avançada:",
                value=(
                    "`!resetdb` - Resetar database principal (OWNER)\n"
                    "`!reset_tcg_geral` - Resetar TODA database TCG (OWNER)\n"
                    "`!reset_tcg_usuario @usuário` - Resetar TCG de um usuário específico"
                ),
                inline=False
            )

        elif self.current_category == "utilitarios":
            embed = discord.Embed(title="⚙️ Comandos Utilitários", color=0x00ff00)
            embed.add_field(
                name="Comandos Gerais:",
                value=(
                    "`!ranking` - Ver ranking dos usuários mais ricos\n"
                    "`!usar <item> [ID]` - Usar um item do inventário\n"
                    "`!vender <item> [ID]` - Vender item de volta para a loja\n"
                    "`!reparar <item> [ID]` - Reparar um item quebrado\n"
                    "`!descartar <item> [ID]` - Descartar um item permanentemente"
                ),
                inline=False
            )

        elif self.current_category == "faccoes":
            embed = discord.Embed(title="🏛️ Sistema de Facção", color=0x00ff00)
            embed.add_field(
                name="Visualização (Todos):",
                value=(
                    "`!saldo_faccao [facção]` - Ver saldo de uma facção\n"
                    "`!inventario_faccao [facção]` - Ver inventário de uma facção"
                ),
                inline=False
            )
            embed.add_field(
                name="Gestão (Staff/Líder/Vice-Líder):",
                value=(
                    "`!add_cg_faccao <facção> <qtd>` - Adicionar CG à facção\n"
                    "`!add_material_faccao <facção> <material> <qtd>` - Adicionar material\n"
                    "`!add_item_faccao <facção> <item> [qtd]` - Adicionar item\n"
                    "`!remover_cg_faccao <facção> <qtd>` - Remover CG da facção\n"
                    "`!remover_material_faccao <facção> <material> <qtd>` - Remover material\n"
                    "`!remover_item_faccao <facção> <item> [qtd|ID]` - Remover item"
                ),
                inline=False
            )

        embed.set_footer(text="BOT DESENVOLVIDO POR: @OtisKun e está em estado BETA")

        if interaction:
            await interaction.response.edit_message(embed=embed, view=self)
        else:
            await self.ctx.send(embed=embed, view=self)

    @discord.ui.button(label="🏠 Menu Principal", style=discord.ButtonStyle.secondary, row=0)
    async def main_menu(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Este não é seu menu de ajuda!", ephemeral=True)
            return
        self.current_category = "main"
        await self.update_help_message(interaction)

    @discord.ui.button(label="💰 Economia", style=discord.ButtonStyle.primary, row=0)
    async def economia_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Este não é seu menu de ajuda!", ephemeral=True)
            return
        self.current_category = "economia"
        await self.update_help_message(interaction)

    @discord.ui.button(label="🛒 Loja", style=discord.ButtonStyle.primary, row=0)
    async def loja_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Este não é seu menu de ajuda!", ephemeral=True)
            return
        self.current_category = "loja"
        await self.update_help_message(interaction)

    @discord.ui.button(label="👤 Perfil", style=discord.ButtonStyle.primary, row=0)
    async def perfil_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Este não é seu menu de ajuda!", ephemeral=True)
            return
        self.current_category = "perfil"
        await self.update_help_message(interaction)

    @discord.ui.button(label="🏆 Rankings", style=discord.ButtonStyle.success, row=1)
    async def rankings_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Este não é seu menu de ajuda!", ephemeral=True)
            return
        self.current_category = "rankings"
        await self.update_help_message(interaction)

    @discord.ui.button(label="🖤 Contrabando", style=discord.ButtonStyle.success, row=1)
    async def contrabando_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Este não é seu menu de ajuda!", ephemeral=True)
            return
        self.current_category = "contrabando"
        await self.update_help_message(interaction)

    @discord.ui.button(label="🎴 TCG", style=discord.ButtonStyle.success, row=1)
    async def tcg_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Este não é seu menu de ajuda!", ephemeral=True)
            return
        self.current_category = "tcg"
        await self.update_help_message(interaction)

    @discord.ui.button(label="💰 Mercado Cartas", style=discord.ButtonStyle.success, row=1)
    async def mercado_cartas_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Este não é seu menu de ajuda!", ephemeral=True)
            return
        self.current_category = "mercado_cartas"
        await self.update_help_message(interaction)

    @discord.ui.button(label="🔧 Staff", style=discord.ButtonStyle.danger, row=2)
    async def staff_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Este não é seu menu de ajuda!", ephemeral=True)
            return
        self.current_category = "staff"
        await self.update_help_message(interaction)

    @discord.ui.button(label="⚙️ Utilitários", style=discord.ButtonStyle.secondary, row=2)
    async def utilitarios_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Este não é seu menu de ajuda!", ephemeral=True)
            return
        self.current_category = "utilitarios"
        await self.update_help_message(interaction)

    @discord.ui.button(label="🏛️ Facções", style=discord.ButtonStyle.danger, row=2)
    async def faccoes_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Este não é seu menu de ajuda!", ephemeral=True)
            return
        self.current_category = "faccoes"
        await self.update_help_message(interaction)

@bot.command(name="ajuda")
async def ajuda(ctx):
    view = AjudaView(ctx)
    await view.update_help_message()

# ==========================
# SISTEMA DE FACÇÃO
# ==========================

@bot.command(name="saldo_faccao")
async def saldo_faccao(ctx, faction_name: str = None):
    """Ver saldo e materiais de uma facção"""
    valid_factions = ["República", "Império", "Separatistas", "Resistência", "Primeira Ordem", "Jedi", "Sith", "Mandalorianos", "Neutro"]

    if not faction_name:
        embed = discord.Embed(
            title="🏛️ Facções Disponíveis",
            description="Use `!saldo_faccao <nome>` para ver o saldo de uma facção específica:",
            color=0x00ff00
        )
        embed.add_field(
            name="Facções:",
            value="\n".join(valid_factions),
            inline=False
        )
        await ctx.send(embed=embed)
        return

    if faction_name not in valid_factions:
        await ctx.send(f"❌ Facção inválida. Facções disponíveis: {', '.join(valid_factions)}")
        return

    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT credits, sucatas, cristal_foco, dedlanita FROM faction_treasury WHERE faction_name = ?", (faction_name,))
        row = await cursor.fetchone()

        if row:
            credits, sucatas, cristal_foco, dedlanita = row
        else:
            credits, sucatas, cristal_foco, dedlanita = 0, 0, 0, 0

    embed = discord.Embed(
        title=f"🏛️ Tesouro da {faction_name}",
        color=0x00ff00
    )

    embed.add_field(
        name="💰 Créditos Galácticos",
        value=f"{credits} CG",
        inline=True
    )

    embed.add_field(
        name="🔧 Materiais",
        value=f"Sucatas: {sucatas}\nCristal de Foco: {cristal_foco}\nDedlanita: {dedlanita}",
        inline=True
    )

    await ctx.send(embed=embed)

@bot.command(name="inventario_faccao")
async def inventario_faccao(ctx, faction_name: str = None):
    """Ver inventário de uma facção"""
    valid_factions = ["República", "Império", "Separatistas", "Resistência", "Primeira Ordem", "Jedi", "Sith", "Mandalorianos", "Neutro"]

    if not faction_name:
        embed = discord.Embed(
            title="🏛️ Facções Disponíveis",
            description="Use `!inventario_faccao <nome>` para ver o inventário de uma facção específica:",
            color=0x00ff00
        )
        embed.add_field(
            name="Facções:",
            value="\n".join(valid_factions),
            inline=False
        )
        await ctx.send(embed=embed)
        return

    if faction_name not in valid_factions:
        await ctx.send(f"❌ Facção inválida. Facções disponíveis: {', '.join(valid_factions)}")
        return

    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT inventory_id, item_name, category, durability FROM faction_inventory WHERE faction_name = ? ORDER BY item_name", (faction_name,))
        items = await cursor.fetchall()

    if not items:
        await ctx.send(f"📦 O inventário da facção {faction_name} está vazio.")
        return

    # Count items by category
    category_count = defaultdict(int)
    for inv_id, item_name, category, durability in items:
        category_count[category] += 1

    embed = discord.Embed(
        title=f"📦 Inventário da {faction_name}",
        color=0x00ff00
    )

    # Add category usage summary
    usage_text = []
    for category in ["Arma", "Suporte", "Tático", "Extra"]: # Sem Ferramentas aqui pois não é slot limitado
        used = category_count.get(category, 0)
        usage_text.append(f"**{category}**: {used}")

    embed.add_field(
        name="📊 Itens por Categoria",
        value=" | ".join(usage_text),
        inline=False
    )

    # Group items by name for better display
    grouped_items = defaultdict(list)
    for inv_id, item_name, category, durability in items:
        grouped_items[item_name].append((inv_id, category, durability))

    for item_name, item_list in grouped_items.items():
        total_items = len(item_list)
        if total_items == 1:
            inv_id, category, durability = item_list[0]
            dur_text = f"Durabilidade: {durability}" if durability > 0 else "Uso único"
            embed.add_field(name=f"{item_name}", value=f"Categoria: {category} | {dur_text} | ID: {inv_id}", inline=False)
        else:
            # Show summary for multiple items
            embed.add_field(name=f"{item_name} (x{total_items})", value=f"Categoria: {item_list[0][1]} | IDs variados", inline=False)

    await ctx.send(embed=embed)

@bot.command(name="add_cg_faccao")
@is_faction_manager()
async def add_cg_faccao(ctx, faction_name: str, amount: int):
    """Adicionar créditos ao tesouro de uma facção"""
    valid_factions = ["República", "Império", "Separatistas", "Resistência", "Primeira Ordem", "Jedi", "Sith", "Mandalorianos", "Neutro"]

    if faction_name not in valid_factions:
        await ctx.send(f"❌ Facção inválida. Facções disponíveis: {', '.join(valid_factions)}")
        return

    if amount <= 0:
        await ctx.send("❌ Quantidade deve ser maior que zero.")
        return

    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT credits FROM faction_treasury WHERE faction_name = ?", (faction_name,))
        row = await cursor.fetchone()
        current_credits = row[0] if row else 0

        new_credits = current_credits + amount
        await db.execute("UPDATE faction_treasury SET credits = ? WHERE faction_name = ?", (new_credits, faction_name))
        await db.commit()

    await ctx.send(f"✅ Adicionados {amount} CG ao tesouro da {faction_name}. Novo saldo: {new_credits} CG.")

@bot.command(name="add_material_faccao")
@is_faction_manager()
async def add_material_faccao(ctx, faction_name: str, material_type: str, amount: int):
    """Adicionar materiais ao tesouro de uma facção"""
    valid_factions = ["República", "Império", "Separatistas", "Resistência", "Primeira Ordem", "Jedi", "Sith", "Mandalorianos", "Neutro"]
    valid_materials = {"sucata": "sucatas", "sucatas": "sucatas", "cristal": "cristal_foco", "cristal_foco": "cristal_foco", "dedlanita": "dedlanita"}

    if faction_name not in valid_factions:
        await ctx.send(f"❌ Facção inválida. Facções disponíveis: {', '.join(valid_factions)}")
        return

    material_type_lower = material_type.lower()
    if material_type_lower not in valid_materials:
        await ctx.send("❌ Material inválido. Use: sucata, cristal_foco, ou dedlanita")
        return

    if amount <= 0:
        await ctx.send("❌ Quantidade deve ser maior que zero.")
        return

    db_column = valid_materials[material_type_lower]

    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(f"SELECT {db_column} FROM faction_treasury WHERE faction_name = ?", (faction_name,))
        row = await cursor.fetchone()
        current_amount = row[0] if row else 0

        new_amount = current_amount + amount
        await db.execute(f"UPDATE faction_treasury SET {db_column} = ? WHERE faction_name = ?", (new_amount, faction_name))
        await db.commit()

    material_names = {"sucatas": "Sucatas", "cristal_foco": "Cristal de Foco", "dedlanita": "Dedlanita"}
    display_name = material_names[db_column]

    await ctx.send(f"✅ Adicionados {amount}x {display_name} ao tesouro da {faction_name}. Novo total: {new_amount}")

@bot.command(name="add_item_faccao")
@is_faction_manager()
async def add_item_faccao(ctx, faction_name: str, *, args: str):
    """Adicionar item ao inventário de uma facção"""
    valid_factions = ["República", "Império", "Separatistas", "Resistência", "Primeira Ordem", "Jedi", "Sith", "Mandalorianos", "Neutro"]

    if faction_name not in valid_factions:
        await ctx.send(f"❌ Facção inválida. Facções disponíveis: {', '.join(valid_factions)}")
        return

    # Parse arguments: item_name [quantity]
    args_split = args.rsplit(" ", 1)
    try:
        quantity = int(args_split[-1])
        item_name = args_split[0]
    except ValueError:
        quantity = 1
        item_name = args

    item_name = item_name.strip()

    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT category, durability FROM shop_stock WHERE item_name = ?", (item_name,))
        item_data = await cursor.fetchone()

        if not item_data:
            await ctx.send("❌ Item não encontrado na loja.")
            return

        category, durability = item_data

        # Add items to faction inventory
        for _ in range(quantity):
            await db.execute('''
                INSERT INTO faction_inventory (faction_name, item_name, category, durability, repair_count)
                VALUES (?, ?, ?, ?, 0)
            ''', (faction_name, item_name, category, durability))

        await db.commit()

    await ctx.send(f"✅ Adicionados {quantity}x {item_name} ao inventário da {faction_name}.")

@bot.command(name="remover_cg_faccao")
@is_faction_manager()
async def remover_cg_faccao(ctx, faction_name: str, amount: int):
    """Remover créditos do tesouro de uma facção"""
    valid_factions = ["República", "Império", "Separatistas", "Resistência", "Primeira Ordem", "Jedi", "Sith", "Mandalorianos", "Neutro"]

    if faction_name not in valid_factions:
        await ctx.send(f"❌ Facção inválida. Facções disponíveis: {', '.join(valid_factions)}")
        return

    if amount <= 0:
        await ctx.send("❌ Quantidade deve ser maior que zero.")
        return

    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT credits FROM faction_treasury WHERE faction_name = ?", (faction_name,))
        row = await cursor.fetchone()
        current_credits = row[0] if row else 0

        if current_credits < amount:
            await ctx.send(f"❌ A facção {faction_name} possui apenas {current_credits} CG.")
            return

        new_credits = current_credits - amount
        await db.execute("UPDATE faction_treasury SET credits = ? WHERE faction_name = ?", (new_credits, faction_name))
        await db.commit()

    await ctx.send(f"✅ Removidos {amount} CG do tesouro da {faction_name}. Novo saldo: {new_credits} CG.")

@bot.command(name="remover_material_faccao")
@is_faction_manager()
async def remover_material_faccao(ctx, faction_name: str, material_type: str, amount: int):
    """Remover materiais do tesouro de uma facção"""
    valid_factions = ["República", "Império", "Separatistas", "Resistência", "Primeira Ordem", "Jedi", "Sith", "Mandalorianos", "Neutro"]
    valid_materials = {"sucata": "sucatas", "sucatas": "sucatas", "cristal": "cristal_foco", "cristal_foco": "cristal_foco", "dedlanita": "dedlanita"}

    if faction_name not in valid_factions:
        await ctx.send(f"❌ Facção inválida. Facções disponíveis: {', '.join(valid_factions)}")
        return

    material_type_lower = material_type.lower()
    if material_type_lower not in valid_materials:
        await ctx.send("❌ Material inválido. Use: sucata, cristal_foco, ou dedlanita")
        return

    if amount <= 0:
        await ctx.send("❌ Quantidade deve ser maior que zero.")
        return

    db_column = valid_materials[material_type_lower]

    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(f"SELECT {db_column} FROM faction_treasury WHERE faction_name = ?", (faction_name,))
        row = await cursor.fetchone()
        current_amount = row[0] if row else 0

        if current_amount < amount:
            material_names = {"sucatas": "Sucatas", "cristal_foco": "Cristal de Foco", "dedlanita": "Dedlanita"}
            display_name = material_names[db_column]
            await ctx.send(f"❌ A facção {faction_name} possui apenas {current_amount}x {display_name}.")
            return

        new_amount = current_amount - amount
        await db.execute(f"UPDATE faction_treasury SET {db_column} = ? WHERE faction_name = ?", (new_amount, faction_name))
        await db.commit()

    material_names = {"sucatas": "Sucatas", "cristal_foco": "Cristal de Foco", "dedlanita": "Dedlanita"}
    display_name = material_names[db_column]

    await ctx.send(f"✅ Removidos {amount}x {display_name} do tesouro da {faction_name}. Novo total: {new_amount}")

@bot.command(name="remover_item_faccao")
@is_faction_manager()
async def remover_item_faccao(ctx, faction_name: str, *, args: str):
    """Remover item do inventário de uma facção"""
    valid_factions = ["República", "Império", "Separatistas", "Resistência", "Primeira Ordem", "Jedi", "Sith", "Mandalorianos", "Neutro"]

    if faction_name not in valid_factions:
        await ctx.send(f"❌ Facção inválida. Facções disponíveis: {', '.join(valid_factions)}")
        return

    # Parse arguments: item_name [quantity] or item_name [ID]
    args_split = args.rsplit(" ", 1)
    try:
        last_arg = int(args_split[-1])
        item_name = args_split[0]

        # Check if it's an ID by checking if item exists with this ID
        async with aiosqlite.connect(DB_PATH) as db:
            cursor = await db.execute("SELECT inventory_id FROM faction_inventory WHERE faction_name = ? AND inventory_id = ?", (faction_name, last_arg))
            if await cursor.fetchone():
                # It's an ID
                inventory_id = last_arg
                quantity = None
            else:
                # It's a quantity
                quantity = last_arg
                inventory_id = None
    except ValueError:
        quantity = 1
        item_name = args
        inventory_id = None

    item_name = item_name.strip()

    async with aiosqlite.connect(DB_PATH) as db:
        if inventory_id:
            # Remove specific item by ID
            cursor = await db.execute("SELECT item_name FROM faction_inventory WHERE faction_name = ? AND inventory_id = ?", (faction_name, inventory_id))
            item_row = await cursor.fetchone()

            if not item_row:
                await ctx.send(f"❌ Item com ID {inventory_id} não encontrado no inventário da {faction_name}.")
                return

            await db.execute("DELETE FROM faction_inventory WHERE inventory_id = ?", (inventory_id,))
            await db.commit()

            await ctx.send(f"✅ Item {item_row[0]} (ID: {inventory_id}) removido do inventário da {faction_name}.")
        else:
            # Remove by name and quantity
            cursor = await db.execute("SELECT inventory_id FROM faction_inventory WHERE faction_name = ? AND item_name = ?", (faction_name, item_name))
            items = await cursor.fetchall()

            if not items:
                await ctx.send(f"❌ A facção {faction_name} não possui o item {item_name}.")
                return

            # Remove up to 'quantity' items
            removed_count = 0
            for i in range(min(quantity, len(items))):
                inventory_id = items[i][0]
                await db.execute("DELETE FROM faction_inventory WHERE inventory_id = ?", (inventory_id,))
                removed_count += 1

            await db.commit()
            await ctx.send(f"✅ Removidos {removed_count}x {item_name} do inventário da {faction_name}.")

# ==========================
# SISTEMA TCG - COMANDOS
# ==========================

class BoosterCarousel(View):
    def __init__(self, ctx, pulled_cards):
        super().__init__(timeout=300)
        self.ctx = ctx
        self.pulled_cards = pulled_cards
        self.current_card = 0
        self.total_cards = len(pulled_cards)

    async def update_display(self, interaction=None):
        card_id, is_new, previous_qty = self.pulled_cards[self.current_card]
        card_data = get_card_by_id(card_id)

        if not card_data:
            return

        rarity_colors = {
            "Common": 0x808080,     # Cinza
            "Uncommon": 0x00ff00,   # Verde
            "Rare": 0x0099ff,       # Azul
            "Legendary": 0xff6600   # Laranja
        }

        rarity_emoji = {
            "Common": "⚪",
            "Uncommon": "🟢",
            "Rare": "🔵",
            "Legendary": "🟠"
        }

        # Emojis para variações
        variant_emoji = {
            "Standard": "",
            "Foil": "✨",
            "Hyperspace": "🌟",
            "Showcase": "💎"
        }

        # Título com emoji de variação
        variant_emoji_text = variant_emoji.get(card_data.get('variant', 'Standard'), '')
        title = f"🎴 Carta {self.current_card + 1}/{self.total_cards}: {variant_emoji_text}{card_data['name']}{variant_emoji_text}"
        
        embed = discord.Embed(
            title=title,
            color=rarity_colors[card_data['rarity']]
        )

        # Informações da carta
        variant_text = f" | **{card_data.get('variant', 'Standard')}**" if card_data.get('variant', 'Standard') != 'Standard' else ""
        embed.add_field(
            name="📋 Informações",
            value=f"{rarity_emoji[card_data['rarity']]} **{card_data['rarity']}** | **{card_data['type']}**{variant_text}\n**ID:** {card_id}\n**Set:** {card_data['set']}",
            inline=True
        )

        # Stats da carta
        stats_text = f"**Custo:** {card_data['cost']}"
        if card_data['power'] > 0 or card_data['hp'] > 0:
            stats_text += f"\n**Poder:** {card_data['power']} | **HP:** {card_data['hp']}"

        embed.add_field(
            name="⚡ Estatísticas",
            value=stats_text,
            inline=True
        )

        # Status da carta
        if is_new:
            status_text = "🆕 **Nova carta!**"
        else:
            status_text = f"🔄 **Repetida!**\nTotal: {previous_qty + 1}x"

        embed.add_field(
            name="📊 Status",
            value=status_text,
            inline=True
        )

        # Descrição da carta
        if card_data.get('description'):
            description = card_data['description']
            if len(description) > 1024:
                description = description[:1020] + "..."
            embed.add_field(
                name="📜 Descrição",
                value=description,
                inline=False
            )

        # Traits
        if card_data.get('traits'):
            embed.add_field(
                name="🏷️ Traits",
                value=" • ".join(card_data['traits']),
                inline=False
            )

        embed.set_footer(text="Use os botões para navegar pelas cartas")

        if interaction:
            await interaction.response.edit_message(embed=embed, view=self)
        else:
            await self.ctx.send(embed=embed, view=self)

    @discord.ui.button(label="◀️ Anterior", style=discord.ButtonStyle.secondary)
    async def prev_card(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Este não é seu booster!", ephemeral=True)
            return

        self.current_card = (self.current_card - 1) % self.total_cards
        await self.update_display(interaction)

    @discord.ui.button(label="▶️ Próximo", style=discord.ButtonStyle.secondary)
    async def next_card(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Este não é seu booster!", ephemeral=True)
            return

        self.current_card = (self.current_card + 1) % self.total_cards
        await self.update_display(interaction)

    @discord.ui.button(label="📋 Resumo", style=discord.ButtonStyle.primary)
    async def show_summary(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Este não é seu booster!", ephemeral=True)
            return

        # Criar resumo das cartas
        rarity_counts = {"Common": 0, "Uncommon": 0, "Rare": 0, "Legendary": 0}
        rarity_emoji = {"Common": "⚪", "Uncommon": "🟢", "Rare": "🔵", "Legendary": "🟠"}

        new_cards = 0
        repeated_cards = 0

        for card_id, is_new, _ in self.pulled_cards:
            card_data = get_card_by_id(card_id)
            if card_data:
                rarity_counts[card_data['rarity']] += 1
                if is_new:
                    new_cards += 1
                else:
                    repeated_cards += 1

        embed = discord.Embed(
            title="📊 Resumo do Booster",
            color=0x00ff00
        )

        # Stats por raridade
        rarity_stats = []
        for rarity, count in rarity_counts.items():
            if count > 0:
                rarity_stats.append(f"{rarity_emoji[rarity]} {count}")

        embed.add_field(
            name="🎯 Por Raridade",
            value="\n".join(rarity_stats) if rarity_stats else "Nenhuma carta",
            inline=True
        )

        embed.add_field(
            name="📈 Novas vs Repetidas",
            value=f"🆕 Novas: {new_cards}\n🔄 Repetidas: {repeated_cards}",
            inline=True
        )

        await interaction.response.send_message(embed=embed, ephemeral=True)

@bot.command(name="booster")
async def comprar_booster(ctx, quantidade: int = 1):
    """Comprar um ou múltiplos booster packs de cartas do Star Wars Unlimited"""

    if quantidade <= 0 or quantidade > 50:
        await ctx.send("❌ Você deve comprar entre 1 e 50 boosters.")
        return

    total_cost = BOOSTER_PRICE * quantidade

    # Verificar créditos usando função unificada
    user_credits = await get_user_credits(ctx.author.id)
    if user_credits < total_cost:
        await ctx.send(f"❌ Você não tem créditos suficientes! Precisa de {total_cost} CG, você tem {user_credits} CG.")
        return

    # Descontar créditos
    success = await remove_credits_from_user(ctx.author.id, total_cost)
    if not success:
        await ctx.send("❌ Erro ao processar pagamento. Tente novamente.")
        return

    # Gerar cartas para todos os boosters
    all_pulled_cards = []

    # Contar cartas variantes existentes por raridade
    async def get_variant_counts():
        variant_counts = {"Common": 0, "Uncommon": 0, "Rare": 0, "Legendary": 0}
        async with aiosqlite.connect(TCG_DB_PATH) as db:
            cursor = await db.execute('''
                SELECT card_id, quantity FROM tcg_collection WHERE user_id = ?
            ''', (ctx.author.id,))
            collection = await cursor.fetchall()
            
            for card_id, quantity in collection:
                card_data = get_card_by_id(card_id)
                if card_data and card_data.get('variant', 'Standard') != 'Standard':
                    rarity = card_data['rarity']
                    variant_counts[rarity] += quantity
        return variant_counts

    # Obter contagens atuais de cartas variantes
    current_variant_counts = await get_variant_counts()

    async with aiosqlite.connect(TCG_DB_PATH) as tcg_db:
        for booster_num in range(quantidade):
            for _ in range(CARDS_PER_BOOSTER):
                # Determinar raridade baseada na probabilidade
                rand = random.random()
                cumulative_prob = 0
                selected_rarity = "Common"  # Default

                for rarity, prob in BOOSTER_DROP_RATES.items():
                    cumulative_prob += prob
                    if rand <= cumulative_prob:
                        selected_rarity = rarity
                        break

                # Determinar variação baseada na probabilidade e limites
                variant_rand = random.random()
                variant_cumulative_prob = 0
                selected_variant = "Standard"  # Default

                # Verificar quais variações estão disponíveis para esta raridade
                available_variants = []
                for variant, prob in VARIANT_DROP_RATES.items():
                    if variant == "Standard" or check_variant_availability(selected_rarity, variant, current_variant_counts[selected_rarity]):
                        available_variants.append((variant, prob))

                # Se não há variações especiais disponíveis, forçar Standard
                if not any(v[0] != "Standard" for v in available_variants):
                    selected_variant = "Standard"
                else:
                    # Recalcular probabilidades baseadas nas variações disponíveis
                    total_prob = sum(prob for _, prob in available_variants)
                    normalized_probs = [(variant, prob/total_prob) for variant, prob in available_variants]
                    
                    for variant, prob in normalized_probs:
                        variant_cumulative_prob += prob
                        if variant_rand <= variant_cumulative_prob:
                            selected_variant = variant
                            break

                # Selecionar carta aleatória da raridade e variação escolhidas
                available_cards = get_available_variant_cards(selected_rarity, selected_variant, current_variant_counts[selected_rarity])
                
                # Se não houver cartas da variação específica, buscar cartas da raridade com qualquer variação
                if not available_cards:
                    available_cards = get_cards_by_rarity(selected_rarity)
                
                if available_cards:
                    selected_card_data = random.choice(available_cards)

                    # Obter ID da carta
                    selected_card_id = None
                    for card_id in get_all_card_ids():
                        if get_card_by_id(card_id) == selected_card_data:
                            selected_card_id = card_id
                            break

                    if not selected_card_id:
                        continue

                    # Verificar se já possui a carta na coleção TCG
                    cursor = await tcg_db.execute('''
                        SELECT collection_id, quantity FROM tcg_collection
                        WHERE user_id = ? AND card_id = ?
                    ''', (ctx.author.id, selected_card_id))
                    existing = await cursor.fetchone()

                    is_new = existing is None
                    previous_qty = existing[1] if existing else 0

                    # Adicionar à coleção TCG
                    if existing:
                        await tcg_db.execute('''
                            UPDATE tcg_collection SET quantity = quantity + 1
                            WHERE user_id = ? AND card_id = ?
                        ''', (ctx.author.id, selected_card_id))
                    else:
                        await tcg_db.execute('''
                            INSERT INTO tcg_collection (user_id, card_id, quantity)
                            VALUES (?, ?, 1)
                        ''', (ctx.author.id, selected_card_id))

                    # Atualizar contagem de cartas variantes se necessário
                    if selected_card_data.get('variant', 'Standard') != 'Standard':
                        current_variant_counts[selected_rarity] += 1

                    all_pulled_cards.append((selected_card_id, is_new, previous_qty))

        await tcg_db.commit()

    # Obter saldo atualizado
    new_credits = await get_user_credits(ctx.author.id)

    # Mostrar resultado
    if quantidade == 1:
        # Para 1 booster, usar carrossel interativo
        await ctx.send(f"🎴 **Booster Pack aberto!** Você gastou {total_cost} CG e puxou {CARDS_PER_BOOSTER} cartas:")
        carousel = BoosterCarousel(ctx, all_pulled_cards)
        await carousel.update_display()
    else:
        # Para múltiplos boosters, mostrar resumo
        card_summary = {}
        rarity_counts = {"Common": 0, "Uncommon": 0, "Rare": 0, "Legendary": 0}
        new_cards = 0
        repeated_cards = 0

        for card_id, is_new, _ in all_pulled_cards:
            card_data = get_card_by_id(card_id)
            if card_data:
                card_name = card_data['name']
                rarity = card_data['rarity']

                rarity_counts[rarity] += 1
                if is_new:
                    new_cards += 1
                else:
                    repeated_cards += 1

                if card_name in card_summary:
                    card_summary[card_name] += 1
                else:
                    card_summary[card_name] = 1

        embed = discord.Embed(
            title=f"🎴 {quantidade} Booster Packs Abertos!",
            description=f"Você gastou {total_cost} CG e puxou {len(all_pulled_cards)} cartas:",
            color=0x00ff00
        )

        # Estatísticas por raridade
        rarity_emoji = {"Common": "⚪", "Uncommon": "🟢", "Rare": "🔵", "Legendary": "🟠"}
        rarity_stats = []
        for rarity, count in rarity_counts.items():
            if count > 0:
                rarity_stats.append(f"{rarity_emoji[rarity]} {count}")

        embed.add_field(
            name="📊 Por Raridade",
            value="\n".join(rarity_stats) if rarity_stats else "Nenhuma carta",
            inline=True
        )

        embed.add_field(
            name="📈 Novas vs Repetidas",
            value=f"🆕 Novas: {new_cards}\n🔄 Repetidas: {repeated_cards}",
            inline=True
        )

        # Cartas variantes obtidas
        variant_cards = []
        for card_id, is_new, previous_qty in all_pulled_cards:
            card_data = get_card_by_id(card_id)
            if card_data and card_data.get('variant', 'Standard') != 'Standard':
                variant_emoji = {
                    "Foil": "✨",
                    "Hyperspace": "🌟", 
                    "Showcase": "💎"
                }
                emoji = variant_emoji.get(card_data.get('variant', 'Standard'), '')
                variant_cards.append(f"{emoji} **{card_data['name']}** ({card_data.get('variant', 'Standard')})")

        if variant_cards:
            embed.add_field(
                name="✨ Cartas Variantes Obtidas",
                value="\n".join(variant_cards),
                inline=False
            )

        # Top cartas obtidas
        top_cards = sorted(card_summary.items(), key=lambda x: x[1], reverse=True)[:10]
        cards_text = []
        for card_name, qty in top_cards:
            qty_text = f" (x{qty})" if qty > 1 else ""
            cards_text.append(f"• {card_name}{qty_text}")

        embed.add_field(
            name="🃏 Cartas Mais Obtidas",
            value="\n".join(cards_text[:10]) if cards_text else "Nenhuma",
            inline=False
        )

        embed.set_footer(text=f"Saldo restante: {new_credits} CG | Use !colecao para ver sua coleção")
        await ctx.send(embed=embed)

@bot.command(name="limites_variantes")
async def ver_limites_variantes(ctx):
    """Ver os limites de cartas variantes por raridade"""
    
    # Contar cartas variantes atuais
    async with aiosqlite.connect(TCG_DB_PATH) as db:
        cursor = await db.execute('''
            SELECT card_id, quantity FROM tcg_collection WHERE user_id = ?
        ''', (ctx.author.id,))
        collection = await cursor.fetchall()
        
        variant_counts = {"Common": 0, "Uncommon": 0, "Rare": 0, "Legendary": 0}
        
        for card_id, quantity in collection:
            card_data = get_card_by_id(card_id)
            if card_data and card_data.get('variant', 'Standard') != 'Standard':
                rarity = card_data['rarity']
                variant_counts[rarity] += quantity

    embed = discord.Embed(
        title="📊 Limites de Cartas Variantes",
        description="Limites de cartas variantes por raridade:",
        color=0x00ff00
    )

    rarity_emoji = {"Common": "⚪", "Uncommon": "🟢", "Rare": "🔵", "Legendary": "🟠"}
    
    for rarity in ["Common", "Uncommon", "Rare", "Legendary"]:
        current = variant_counts[rarity]
        limit = get_variant_limit(rarity)
        percentage = (current / limit * 100) if limit > 0 else 0
        
        status_emoji = "✅" if current < limit else "❌"
        progress_bar = "█" * int(percentage / 10) + "░" * (10 - int(percentage / 10))
        
        embed.add_field(
            name=f"{rarity_emoji[rarity]} {rarity}",
            value=f"{status_emoji} {current}/{limit} ({percentage:.1f}%)\n`{progress_bar}`",
            inline=True
        )

    embed.set_footer(text="Use !booster para tentar obter mais cartas variantes!")
    await ctx.send(embed=embed)

class ColecaoView(View):
    def __init__(self, ctx, target, cards):
        super().__init__(timeout=120)
        self.ctx = ctx
        self.target = target
        self.cards = cards # List of (card_id, quantity) tuples
        self.current_page = 1
        self.cards_per_page = 6
        self.total_pages = max(1, math.ceil(len(cards) / self.cards_per_page))
        self.current_filter = "Todas"

    async def update_message(self, interaction=None):
        # Filtrar cartas baseado no filtro atual
        if self.current_filter == "Todas":
            filtered_cards = self.cards
        else:
            filtered_cards = []
            for card_id, quantity in self.cards:
                card_data = get_card_by_id(card_id)
                if card_data and card_data['rarity'] == self.current_filter:
                    filtered_cards.append((card_id, quantity))

        # Recalcular páginas baseado no filtro
        self.total_pages = max(1, math.ceil(len(filtered_cards) / self.cards_per_page))
        self.current_page = min(self.current_page, self.total_pages)

        # Calcular índices da página atual
        start_idx = (self.current_page - 1) * self.cards_per_page
        end_idx = start_idx + self.cards_per_page
        page_cards = filtered_cards[start_idx:end_idx]

        # Contar cartas por raridade (todas as cartas, não só da página)
        rarity_counts = {"Common": 0, "Uncommon": 0, "Rare": 0, "Legendary": 0}
        total_cards = 0

        for card_id, quantity in self.cards:
            card_data = get_card_by_id(card_id)
            if card_data:
                rarity = card_data['rarity']
                rarity_counts[rarity] += quantity
                total_cards += quantity

        rarity_emojis = {"Common": "⚪", "Uncommon": "🟢", "Rare": "🔵", "Legendary": "🟠"}
        rarity_stats = []

        for rarity, count in rarity_counts.items():
            if count > 0:
                rarity_stats.append(f"{rarity_emojis[rarity]} {count}")

        embed = discord.Embed(
            title=f"🎴 Coleção de {self.target.name}",
            description=f"**Total:** {total_cards} cartas | **Únicos:** {len(self.cards)} tipos",
            color=0x00ff00
        )

        embed.add_field(
            name="📊 Por Raridade",
            value=" | ".join(rarity_stats) if rarity_stats else "Nenhuma carta",
            inline=False
        )

        embed.add_field(
            name=f"🔍 Filtro: {self.current_filter}",
            value=f"Página {self.current_page}/{self.total_pages} | {len(filtered_cards)} cartas",
            inline=False
        )

        # Adicionar cartas da página atual
        if page_cards:
            cards_text = []
            for card_id, quantity in page_cards:
                card_data = get_card_by_id(card_id)
                if card_data:
                    emoji = rarity_emojis[card_data['rarity']]
                    qty_text = f" (x{quantity})" if quantity > 1 else ""
                    stats_text = f" | {card_data['power']}⚔️{card_data['hp']}❤️" if card_data['power'] > 0 or card_data['hp'] > 0 else ""
                    cards_text.append(f"{emoji} **{card_data['name']}**{qty_text} - {card_data['cost']}⭐{stats_text}\n`ID: {card_id}`")

            embed.add_field(
                name="📋 Cartas nesta página:",
                value="\n\n".join(cards_text),
                inline=False
            )
        else:
            embed.add_field(
                name="📋 Cartas:",
                value="Nenhuma carta encontrada com este filtro.",
                inline=False
            )

        embed.set_footer(text="Use os botões para navegar | !carta <nome ou ID> para ver detalhes")

        if interaction:
            await interaction.response.edit_message(embed=embed, view=self)
        else:
            await self.ctx.send(embed=embed, view=self)

    @discord.ui.button(label="Todas", style=discord.ButtonStyle.secondary)
    async def todas_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Esta não é sua coleção!", ephemeral=True)
            return
        self.current_filter = "Todas"
        self.current_page = 1
        await self.update_message(interaction)

    @discord.ui.button(label="⚪ Common", style=discord.ButtonStyle.secondary)
    async def common_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Esta não é sua coleção!", ephemeral=True)
            return
        self.current_filter = "Common"
        self.current_page = 1
        await self.update_message(interaction)

    @discord.ui.button(label="🟢 Uncommon", style=discord.ButtonStyle.success)
    async def uncommon_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Esta não é sua coleção!", ephemeral=True)
            return
        self.current_filter = "Uncommon"
        self.current_page = 1
        await self.update_message(interaction)

    @discord.ui.button(label="🔵 Rare", style=discord.ButtonStyle.primary)
    async def rare_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Esta não é sua coleção!", ephemeral=True)
            return
        self.current_filter = "Rare"
        self.current_page = 1
        await self.update_message(interaction)

    @discord.ui.button(label="🟠 Legendary", style=discord.ButtonStyle.danger)
    async def legendary_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Esta não é sua coleção!", ephemeral=True)
            return
        self.current_filter = "Legendary"
        self.current_page = 1
        await self.update_message(interaction)

    @discord.ui.button(label="◀️", style=discord.ButtonStyle.secondary, row=1)
    async def prev_page(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Esta não é sua coleção!", ephemeral=True)
            return
        self.current_page = max(1, self.current_page - 1)
        await self.update_message(interaction)

    @discord.ui.button(label="▶️", style=discord.ButtonStyle.secondary, row=1)
    async def next_page(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Esta não é sua coleção!", ephemeral=True)
            return
        self.current_page = min(self.total_pages, self.current_page + 1)
        await self.update_message(interaction)

@bot.command(name="colecao")
async def ver_colecao(ctx, member: discord.Member = None):
    """Ver sua coleção de cartas TCG"""
    target = member or ctx.author

    async with aiosqlite.connect(TCG_DB_PATH) as tcg_db:
        cursor = await tcg_db.execute('''
            SELECT card_id, quantity FROM tcg_collection
            WHERE user_id = ?
            ORDER BY card_id ASC
        ''', (target.id,))
        cards_data = await cursor.fetchall()

    if not cards_data:
        if target == ctx.author:
            await ctx.send("📦 Sua coleção está vazia. Use `!booster` para comprar seu primeiro booster!")
        else:
            await ctx.send(f"📦 A coleção de {target.name} está vazia.")
        return

    # Ordenar por raridade
    sorted_cards = []
    rarity_order = {"Legendary": 1, "Rare": 2, "Uncommon": 3, "Common": 4}

    for card_id, quantity in cards_data:
        card_data = get_card_by_id(card_id)
        if card_data:
            rarity_value = rarity_order.get(card_data['rarity'], 5)
            sorted_cards.append((rarity_value, card_id, quantity))

    sorted_cards.sort(key=lambda x: (x[0], x[1]))  # Ordenar por raridade e depois por ID
    final_cards = [(card_id, quantity) for _, card_id, quantity in sorted_cards]

    view = ColecaoView(ctx, target, final_cards)
    await view.update_message()


@bot.command(name="trocar")
async def trocar_carta(ctx, member: discord.Member, minha_carta_id: str, *, carta_dele_id: str):
    """Propor uma troca de cartas usando IDs"""
    if member.id == ctx.author.id:
        await ctx.send("❌ Você não pode trocar cartas consigo mesmo!")
        return

    # Verificar se os IDs são válidos
    minha_carta_data = get_card_by_id(minha_carta_id.upper())
    carta_dele_data = get_card_by_id(carta_dele_id.upper())

    if not minha_carta_data:
        await ctx.send(f"❌ ID da carta '{minha_carta_id}' não encontrado.")
        return

    if not carta_dele_data:
        await ctx.send(f"❌ ID da carta '{carta_dele_id}' não encontrado.")
        return

    async with aiosqlite.connect(TCG_DB_PATH) as tcg_db:
        # Verificar se o usuário tem a carta que quer trocar
        cursor = await tcg_db.execute('''
            SELECT quantity FROM tcg_collection
            WHERE user_id = ? AND card_id = ?
        ''', (ctx.author.id, minha_carta_id.upper()))
        sender_card_data_in_collection = await cursor.fetchone()

        if not sender_card_data_in_collection or sender_card_data_in_collection[0] <= 0:
            await ctx.send(f"❌ Você não possui a carta '{minha_carta_data['name']}' (ID: {minha_carta_id.upper()}) em sua coleção.")
            return

        # Verificar se o outro jogador tem a carta desejada
        cursor = await tcg_db.execute('''
            SELECT quantity FROM tcg_collection
            WHERE user_id = ? AND card_id = ?
        ''', (member.id, carta_dele_id.upper()))
        receiver_card_data_in_collection = await cursor.fetchone()

        if not receiver_card_data_in_collection or receiver_card_data_in_collection[0] <= 0:
            await ctx.send(f"❌ {member.name} não possui a carta '{carta_dele_data['name']}' (ID: {carta_dele_id.upper()}) em sua coleção.")
            return

        # Criar proposta de troca
        await tcg_db.execute('''
            INSERT INTO tcg_trades (sender_id, receiver_id, sender_card_id, receiver_card_id)
            VALUES (?, ?, ?, ?)
        ''', (ctx.author.id, member.id, minha_carta_id.upper(), carta_dele_id.upper()))
        await tcg_db.commit()

        embed = discord.Embed(
            title="🔄 Proposta de Troca",
            description=f"{ctx.author.mention} quer trocar com {member.mention}",
            color=0x00ff00
        )

        embed.add_field(
            name=f"🔄 {ctx.author.name} oferece:",
            value=f"**{minha_carta_data['name']}**\n`ID: {minha_carta_id.upper()}`",
            inline=True
        )

        embed.add_field(
            name=f"🔄 {member.name} dá:",
            value=f"**{carta_dele_data['name']}**\n`ID: {carta_dele_id.upper()}`",
            inline=True
        )

        embed.set_footer(text=f"{member.name}, use !aceitar_troca ou !rejeitar_troca para responder")

        await ctx.send(embed=embed)

@bot.command(name="aceitar_troca")
async def aceitar_troca(ctx):
    """Aceitar a última proposta de troca recebida"""
    async with aiosqlite.connect(TCG_DB_PATH) as tcg_db:
        # Buscar troca pendente mais recente
        cursor = await tcg_db.execute('''
            SELECT trade_id, sender_id, sender_card_id, receiver_card_id
            FROM tcg_trades
            WHERE receiver_id = ? AND status = 'pending'
            ORDER BY created_at DESC LIMIT 1
        ''', (ctx.author.id,))
        trade = await cursor.fetchone()

        if not trade:
            await ctx.send("❌ Você não tem nenhuma proposta de troca pendente.")
            return

        trade_id, sender_id, sender_card_id, receiver_card_id = trade

        # Verificar se ambos ainda têm as cartas
        cursor = await tcg_db.execute('''
            SELECT quantity FROM tcg_collection
            WHERE user_id = ? AND card_id = ?
        ''', (sender_id, sender_card_id))
        sender_card_data = await cursor.fetchone()

        cursor = await tcg_db.execute('''
            SELECT quantity FROM tcg_collection
            WHERE user_id = ? AND card_id = ?
        ''', (ctx.author.id, receiver_card_id))
        receiver_card_data = await cursor.fetchone()

        if not sender_card_data or sender_card_data[0] <= 0 or not receiver_card_data or receiver_card_data[0] <= 0:
            await ctx.send("❌ Uma das cartas não está mais disponível. A troca foi cancelada.")
            await tcg_db.execute("UPDATE tcg_trades SET status = 'cancelled' WHERE trade_id = ?", (trade_id,))
            await tcg_db.commit()
            return

        # Realizar a troca
        # Remover carta do remetente
        if sender_card_data[0] > 1:
            await tcg_db.execute('''
                UPDATE tcg_collection SET quantity = quantity - 1
                WHERE user_id = ? AND card_id = ?
            ''', (sender_id, sender_card_id))
        else:
            await tcg_db.execute('''
                DELETE FROM tcg_collection WHERE user_id = ? AND card_id = ?
            ''', (sender_id, sender_card_id))

        # Remover carta do receptor
        if receiver_card_data[0] > 1:
            await tcg_db.execute('''
                UPDATE tcg_collection SET quantity = quantity - 1
                WHERE user_id = ? AND card_id = ?
            ''', (ctx.author.id, receiver_card_id))
        else:
            await tcg_db.execute('''
                DELETE FROM tcg_collection WHERE user_id = ? AND card_id = ?
            ''', (ctx.author.id, receiver_card_id))

        # Adicionar carta do remetente ao receptor
        cursor = await tcg_db.execute('''
            SELECT quantity FROM tcg_collection
            WHERE user_id = ? AND card_id = ?
        ''', (ctx.author.id, sender_card_id))
        existing_sender_card_for_receiver = await cursor.fetchone()

        if existing_sender_card_for_receiver:
            await tcg_db.execute('''
                UPDATE tcg_collection SET quantity = quantity + 1
                WHERE user_id = ? AND card_id = ?
            ''', (ctx.author.id, sender_card_id))
        else:
            await tcg_db.execute('''
                INSERT INTO tcg_collection (user_id, card_id, quantity)
                VALUES (?, ?, 1)
            ''', (ctx.author.id, sender_card_id))

        # Adicionar carta do receptor ao remetente
        cursor = await tcg_db.execute('''
            SELECT quantity FROM tcg_collection
            WHERE user_id = ? AND card_id = ?
        ''', (sender_id, receiver_card_id))
        existing_receiver_card_for_sender = await cursor.fetchone()

        if existing_receiver_card_for_sender:
            await tcg_db.execute('''
                UPDATE tcg_collection SET quantity = quantity + 1
                WHERE user_id = ? AND card_id = ?
            ''', (sender_id, receiver_card_id))
        else:
            await tcg_db.execute('''
                INSERT INTO tcg_collection (user_id, card_id, quantity)
                VALUES (?, ?, 1)
            ''', (sender_id, receiver_card_id))

        # Marcar troca como concluída
        await tcg_db.execute("UPDATE tcg_trades SET status = 'completed' WHERE trade_id = ?", (trade_id,))
        await tcg_db.commit()

        # Notificar ambos os jogadores
        sender_user = await bot.fetch_user(sender_id)
        sender_card_data = get_card_by_id(sender_card_id)
        receiver_card_data = get_card_by_id(receiver_card_id)

        embed = discord.Embed(
            title="✅ Troca Realizada!",
            description="A troca foi concluída com sucesso!",
            color=0x00ff00
        )

        embed.add_field(
            name=f"🔄 {sender_user.name} recebeu:",
            value=f"**{receiver_card_data['name']}**\n`ID: {receiver_card_id}`",
            inline=True
        )

        embed.add_field(
            name=f"🔄 {ctx.author.name} recebeu:",
            value=f"**{sender_card_data['name']}**\n`ID: {sender_card_id}`",
            inline=True
        )

        await ctx.send(embed=embed)

@bot.command(name="rejeitar_troca")
async def rejeitar_troca(ctx):
    """Rejeitar a última proposta de troca recebida"""
    async with aiosqlite.connect(TCG_DB_PATH) as tcg_db:
        cursor = await tcg_db.execute('''
            SELECT trade_id, sender_id, sender_card_id, receiver_card_id
            FROM tcg_trades
            WHERE receiver_id = ? AND status = 'pending'
            ORDER BY created_at DESC LIMIT 1
        ''', (ctx.author.id,))
        trade = await cursor.fetchone()

        if not trade:
            await ctx.send("❌ Você não tem nenhuma proposta de troca pendente.")
            return

        trade_id, sender_id, sender_card_id, receiver_card_id = trade

        await tcg_db.execute("UPDATE tcg_trades SET status = 'rejected' WHERE trade_id = ?", (trade_id,))
        await tcg_db.commit()

        sender_user = await bot.fetch_user(sender_id)
        sender_card_data = get_card_by_id(sender_card_id)
        receiver_card_data = get_card_by_id(receiver_card_id)

        await ctx.send(f"❌ Você rejeitou a proposta de troca de {sender_user.name} ({sender_card_data['name']} por {receiver_card_data['name']}).")

@bot.command(name="vender_carta")
async def vender_carta(ctx, price: int, *, card_id: str):
    """Colocar uma carta à venda para outros jogadores por CG usando ID"""
    if price <= 0:
        await ctx.send("❌ O preço deve ser maior que zero.")
        return

    # Verificar se o ID da carta é válido
    card_data = get_card_by_id(card_id.upper())
    if not card_data:
        await ctx.send(f"❌ ID da carta '{card_id}' não encontrado.")
        return

    async with aiosqlite.connect(TCG_DB_PATH) as tcg_db:
        # Verificar se o usuário tem a carta
        cursor = await tcg_db.execute('''
            SELECT quantity FROM tcg_collection
            WHERE user_id = ? AND card_id = ?
        ''', (ctx.author.id, card_id.upper()))
        collection_data = await cursor.fetchone()

        if not collection_data or collection_data[0] <= 0:
            await ctx.send(f"❌ Você não possui a carta '{card_data['name']}' (ID: {card_id.upper()}) em sua coleção.")
            return

        quantity = collection_data[0]

        # Remover uma carta da coleção
        if quantity > 1:
            await tcg_db.execute('''
                UPDATE tcg_collection SET quantity = quantity - 1
                WHERE user_id = ? AND card_id = ?
            ''', (ctx.author.id, card_id.upper()))
        else:
            await tcg_db.execute('''
                DELETE FROM tcg_collection WHERE user_id = ? AND card_id = ?
            ''', (ctx.author.id, card_id.upper()))

        # Adicionar à lista de vendas
        await tcg_db.execute('''
            INSERT INTO tcg_sales (seller_id, card_id, price_cg)
            VALUES (?, ?, ?)
        ''', (ctx.author.id, card_id.upper(), price))

        await tcg_db.commit()

    card_data = get_card_by_id(card_id)
    rarity_emoji = {"Common": "⚪", "Uncommon": "🟢", "Rare": "🔵", "Legendary": "🟠"}

    embed = discord.Embed(
        title="💰 Carta Colocada à Venda!",
        description=f"{rarity_emoji.get(card_data['rarity'], '❓')} **{card_data['name']}** foi listada por **{price} CG**",
        color=0x00ff00
    )

    embed.add_field(
        name="📊 Detalhes",
        value=f"**ID:** {card_id.upper()}\n**Raridade:** {card_data['rarity']}\n**Vendedor:** {ctx.author.name}",
        inline=False
    )

    embed.set_footer(text="Use !mercado_cartas para ver todas as cartas à venda")

    await ctx.send(embed=embed)

class MercadoCartasView(View):
    def __init__(self, ctx):
        super().__init__(timeout=120)
        self.ctx = ctx
        self.current_rarity = None
        self.page = 1

    async def update_message(self, interaction=None, rarity=None, page=1):
        self.current_rarity = rarity if rarity else "todas"
        self.page = page

        # Buscar cartas com paginação
        items_per_page = 6
        offset = (page - 1) * items_per_page

        async with aiosqlite.connect(TCG_DB_PATH) as tcg_db:
            if self.current_rarity.lower() == "todas":
                cursor = await tcg_db.execute("""
                    SELECT sale_id, seller_id, card_id, price_cg, created_at
                    FROM tcg_sales
                    WHERE status = 'available'
                    ORDER BY created_at DESC
                    LIMIT ? OFFSET ?
                """, (items_per_page, offset))
                sales = await cursor.fetchall()

                # Contar total
                cursor = await tcg_db.execute("SELECT COUNT(*) FROM tcg_sales WHERE status = 'available'")
                total_items = (await cursor.fetchone())[0]
            else:
                # Buscar IDs de cartas da raridade específica
                matching_card_ids = []
                for card_id in get_all_card_ids():
                    card_data = get_card_by_id(card_id)
                    if card_data and card_data['rarity'].lower() == self.current_rarity.lower():
                        matching_card_ids.append(card_id)

                if matching_card_ids:
                    placeholders = ','.join('?' * len(matching_card_ids))
                    cursor = await tcg_db.execute(f"""
                        SELECT sale_id, seller_id, card_id, price_cg, created_at
                        FROM tcg_sales
                        WHERE status = 'available' AND card_id IN ({placeholders})
                        ORDER BY created_at DESC
                        LIMIT ? OFFSET ?
                    """, matching_card_ids + [items_per_page, offset])
                    sales = await cursor.fetchall()

                    cursor = await tcg_db.execute(f"SELECT COUNT(*) FROM tcg_sales WHERE status = 'available' AND card_id IN ({placeholders})", matching_card_ids)
                    total_items = (await cursor.fetchone())[0]
                else:
                    sales = []
                    total_items = 0

        total_pages = max(1, math.ceil(total_items / items_per_page))

        # Ajustar página se inválida
        self.page = max(1, min(page, total_pages))

        embed = discord.Embed(
            title=f"🛒 Mercado de Cartas - {self.current_rarity.capitalize()}",
            description=f"Página {self.page}/{total_pages}",
            color=0x00ff00
        )

        if not sales:
            embed.description = "Nenhuma carta encontrada nesta categoria."
        else:
            rarity_emoji = {"common": "⚪", "uncommon": "🟢", "rare": "🔵", "legendary": "🟠"}

            for sale_id, seller_id, card_id, price_cg, created_at in sales:
                try:
                    seller = await bot.fetch_user(seller_id)
                    seller_name = seller.name
                except:
                    seller_name = "Usuário desconhecido"

                card_data = get_card_by_id(card_id)
                if card_data:
                    emoji = rarity_emoji.get(card_data['rarity'], '❓')
                    status = "🟢 Disponível"

                    embed.add_field(
                        name=f"{status} {emoji} {card_data['name']} - {price_cg} CG",
                        value=f"**ID:** {card_id} | **Vendedor:** {seller_name} | **Raridade:** {card_data['rarity']}\n**Sale ID:** {sale_id}",
                        inline=False
                    )

        embed.set_footer(text="Use !comprar_carta <Sale ID> para comprar")

        if interaction:
            await interaction.response.edit_message(embed=embed, view=self)
        else:
            await self.ctx.send(embed=embed, view=self)

    @discord.ui.button(label="Todas", style=discord.ButtonStyle.secondary)
    async def todas_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Não foi você quem abriu o mercado.", ephemeral=True)
            return
        await self.update_message(interaction, "todas", 1)

    @discord.ui.button(label="⚪ Common", style=discord.ButtonStyle.secondary)
    async def common_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Não foi você quem abriu o mercado.", ephemeral=True)
            return
        await self.update_message(interaction, "common", 1)

    @discord.ui.button(label="🟢 Uncommon", style=discord.ButtonStyle.success)
    async def uncommon_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Não foi você quem abriu o mercado.", ephemeral=True)
            return
        await self.update_message(interaction, "uncommon", 1)

    @discord.ui.button(label="🔵 Rare", style=discord.ButtonStyle.primary)
    async def rare_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Não foi você quem abriu o mercado.", ephemeral=True)
            return
        await self.update_message(interaction, "rare", 1)

    @discord.ui.button(label="🟠 Legendary", style=discord.ButtonStyle.danger)
    async def legendary_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Não foi você quem abriu o mercado.", ephemeral=True)
            return
        await self.update_message(interaction, "legendary", 1)

    @discord.ui.button(label="<<", style=discord.ButtonStyle.secondary, row=1)
    async def prev_page(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Não foi você quem abriu o mercado.", ephemeral=True)
            return
        await self.update_message(interaction, self.current_rarity, max(1, self.page - 1))

    @discord.ui.button(label=">>", style=discord.ButtonStyle.secondary, row=1)
    async def next_page(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Não foi você quem abriu o mercado.", ephemeral=True)
            return

        # Calcular total de páginas
        items_per_page = 6

        async with aiosqlite.connect(TCG_DB_PATH) as tcg_db:
            if self.current_rarity.lower() == "todas":
                cursor = await tcg_db.execute("SELECT COUNT(*) FROM tcg_sales WHERE status = 'available'")
                total_items = (await cursor.fetchone())[0]
            else:
                matching_card_ids = []
                for card_id in get_all_card_ids():
                    card_data = get_card_by_id(card_id)
                    if card_data and card_data['rarity'].lower() == self.current_rarity.lower():
                        matching_card_ids.append(card_id)

                if matching_card_ids:
                    placeholders = ','.join('?' * len(matching_card_ids))
                    cursor = await tcg_db.execute(f"SELECT COUNT(*) FROM tcg_sales WHERE status = 'available' AND card_id IN ({placeholders})", matching_card_ids)
                    total_items = (await cursor.fetchone())[0]
                else:
                    total_items = 0

        total_pages = max(1, math.ceil(total_items / items_per_page))

        await self.update_message(interaction, self.current_rarity, min(total_pages, self.page + 1))

@bot.command(name="mercado_cartas")
async def mercado_cartas(ctx):
    """Ver cartas à venda de outros jogadores"""
    view = MercadoCartasView(ctx)
    await view.update_message(None)

@bot.command(name="comprar_carta")
async def comprar_carta(ctx, sale_id: int):
    """Comprar uma carta de outro jogador"""
    async with aiosqlite.connect(TCG_DB_PATH) as tcg_db:
        # Buscar venda
        cursor = await tcg_db.execute('''
            SELECT seller_id, card_id, price_cg
            FROM tcg_sales
            WHERE sale_id = ? AND status = 'available'
        ''', (sale_id,))
        sale_data = await cursor.fetchone()

        if not sale_data:
            await ctx.send("❌ Venda não encontrada ou já finalizada.")
            return

        seller_id, card_id, price_cg = sale_data

        if seller_id == ctx.author.id:
            await ctx.send("❌ Você não pode comprar sua própria carta!")
            return

        # Verificar créditos do comprador usando função unificada
        buyer_credits = await get_user_credits(ctx.author.id)
        if buyer_credits < price_cg:
            await ctx.send(f"❌ Você não tem créditos suficientes! Precisa de {price_cg} CG, você tem {buyer_credits} CG.")
            return

        # Realizar transação
        # Remover créditos do comprador
        success = await remove_credits_from_user(ctx.author.id, price_cg)
        if not success:
            await ctx.send("❌ Erro ao processar pagamento.")
            return

        # Adicionar créditos ao vendedor
        await add_credits_to_user(seller_id, price_cg)

        # Adicionar carta ao comprador
        cursor = await tcg_db.execute('''
            SELECT quantity FROM tcg_collection
            WHERE user_id = ? AND card_id = ?
        ''', (ctx.author.id, card_id))
        existing_card = await cursor.fetchone()

        if existing_card:
            await tcg_db.execute('''
                UPDATE tcg_collection SET quantity = quantity + 1
                WHERE user_id = ? AND card_id = ?
            ''', (ctx.author.id, card_id))
        else:
            await tcg_db.execute('''
                INSERT INTO tcg_collection (user_id, card_id, quantity)
                VALUES (?, ?, 1)
            ''', (ctx.author.id, card_id))

        # Marcar venda como concluída
        await tcg_db.execute("UPDATE tcg_sales SET status = 'sold' WHERE sale_id = ?", (sale_id,))

        await tcg_db.commit()

    # Obter novo saldo
    new_buyer_credits = await get_user_credits(ctx.author.id)

    # Notificar comprador
    card_data = get_card_by_id(card_id)
    rarity_emoji = {"Common": "⚪", "Uncommon": "🟢", "Rare": "🔵", "Legendary": "🟠"}
    seller_user = await bot.fetch_user(seller_id)

    embed = discord.Embed(
        title="✅ Compra Realizada!",
        description=f"Você comprou {rarity_emoji.get(card_data['rarity'], '❓')} **{card_data['name']}** por **{price_cg} CG**",
        color=0x00ff00
    )

    embed.add_field(
        name="💰 Transação",
        value=f"**ID da Carta:** {card_id}\n**Vendedor:** {seller_user.name if hasattr(seller_user, 'name') else 'Desconhecido'}\n**Seu novo saldo:** {new_buyer_credits} CG",
        inline=False
    )

    await ctx.send(embed=embed)

@bot.command(name="minhas_vendas")
async def minhas_vendas(ctx):
    """Ver suas cartas à venda"""
    async with aiosqlite.connect(TCG_DB_PATH) as tcg_db:
        cursor = await tcg_db.execute('''
            SELECT sale_id, card_id, price_cg, created_at
            FROM tcg_sales
            WHERE seller_id = ? AND status = 'available'
            ORDER BY created_at DESC
        ''', (ctx.author.id,))
        sales = await cursor.fetchall()

    if not sales:
        await ctx.send("📭 Você não tem cartas à venda no momento.")
        return

    rarity_emoji = {"Common": "⚪", "Uncommon": "🟢", "Rare": "🔵", "Legendary": "🟠"}

    embed = discord.Embed(
        title="💰 Suas Cartas à Venda",
        color=0x00ff00
    )

    sales_text = []
    for sale_id, card_id, price_cg, created_at in sales:
        card_data = get_card_by_id(card_id)
        if card_data:
            emoji = rarity_emoji.get(card_data['rarity'], '❓')
            sales_text.append(f"**Sale ID {sale_id}**: {emoji} **{card_data['name']}** - {price_cg} CG\n`Card ID: {card_id}`")

    embed.add_field(
        name="🛒 Suas Listagens",
        value='\n\n'.join(sales_text) if sales_text else "Nenhuma carta à venda",
        inline=False
    )

    embed.set_footer(text="Use !cancelar_venda <Sale ID> para remover uma listagem")

    await ctx.send(embed=embed)

@bot.command(name="cancelar_venda")
async def cancelar_venda(ctx, sale_id: int):
    """Cancelar uma venda e devolver a carta"""
    async with aiosqlite.connect(TCG_DB_PATH) as tcg_db:
        # Verificar se a venda existe e pertence ao usuário
        cursor = await tcg_db.execute('''
            SELECT card_id FROM tcg_sales
            WHERE sale_id = ? AND seller_id = ? AND status = 'available'
        ''', (sale_id, ctx.author.id))
        sale_data = await cursor.fetchone()

        if not sale_data:
            await ctx.send("❌ Venda não encontrada ou você não é o dono desta listagem.")
            return

        card_id = sale_data[0]

        # Devolver carta ao jogador
        cursor = await tcg_db.execute('''
            SELECT quantity FROM tcg_collection
            WHERE user_id = ? AND card_id = ?
        ''', (ctx.author.id, card_id))
        existing_card = await cursor.fetchone()

        if existing_card:
            await tcg_db.execute('''
                UPDATE tcg_collection SET quantity = quantity + 1
                WHERE user_id = ? AND card_id = ?
            ''', (ctx.author.id, card_id))
        else:
            await tcg_db.execute('''
                INSERT INTO tcg_collection (user_id, card_id, quantity)
                VALUES (?, ?, 1)
            ''', (ctx.author.id, card_id))

        # Remover venda
        await tcg_db.execute("DELETE FROM tcg_sales WHERE sale_id = ?", (sale_id,))

        await tcg_db.commit()

    card_data = get_card_by_id(card_id)
    rarity_emoji = {"Common": "⚪", "Uncommon": "🟢", "Rare": "🔵", "Legendary": "🟠"}

    await ctx.send(f"✅ Venda cancelada! {rarity_emoji.get(card_data['rarity'], '❓')} **{card_data['name']}** (ID: {card_id}) foi devolvida à sua coleção.")

@bot.command(name="minhas_trocas")
async def minhas_trocas(ctx):
    """Ver suas propostas de troca pendentes"""
    async with aiosqlite.connect(TCG_DB_PATH) as tcg_db:
        # Trocas enviadas
        cursor = await tcg_db.execute('''
            SELECT receiver_id, sender_card_id, receiver_card_id, created_at
            FROM tcg_trades
            WHERE sender_id = ? AND status = 'pending'
            ORDER BY created_at DESC
        ''', (ctx.author.id,))
        sent_trades = await cursor.fetchall()

        # Trocas recebidas
        cursor = await tcg_db.execute('''
            SELECT sender_id, sender_card_id, receiver_card_id, created_at
            FROM tcg_trades
            WHERE receiver_id = ? AND status = 'pending'
            ORDER BY created_at DESC
        ''', (ctx.author.id,))
        received_trades = await cursor.fetchall()

    if not sent_trades and not received_trades:
        await ctx.send("📭 Você não tem propostas de troca pendentes.")
        return

    embed = discord.Embed(
        title="🔄 Suas Propostas de Troca",
        color=0x00ff00
    )

    if sent_trades:
        sent_text = []
        for receiver_id, sender_card_id, receiver_card_id, created_at in sent_trades:
            try:
                receiver = await bot.fetch_user(receiver_id)
                sender_card_data = get_card_by_id(sender_card_id)
                receiver_card_data = get_card_by_id(receiver_card_id)
                sent_text.append(f"Para {receiver.name}: **{sender_card_data['name']}** ({sender_card_id}) por **{receiver_card_data['name']}** ({receiver_card_id})")
            except:
                sent_text.append(f"Para usuário desconhecido: {sender_card_id} por {receiver_card_id}")

        embed.add_field(
            name="📤 Enviadas (aguardando resposta)",
            value="\n".join(sent_text[:5]),
            inline=False
        )

    if received_trades:
        received_text = []
        for sender_id, sender_card_id, receiver_card_id, created_at in received_trades:
            try:
                sender = await bot.fetch_user(sender_id)
                sender_card_data = get_card_by_id(sender_card_id)
                receiver_card_data = get_card_by_id(receiver_card_id)
                received_text.append(f"De {sender.name}: **{sender_card_data['name']}** ({sender_card_id}) por **{receiver_card_data['name']}** ({receiver_card_id})")
            except:
                received_text.append(f"De usuário desconhecido: {sender_card_id} por {receiver_card_id}")

        embed.add_field(
            name="📥 Recebidas (use !aceitar_troca ou !rejeitar_troca)",
            value="\n".join(received_text[:5]),
            inline=False
        )

    await ctx.send(embed=embed)

@bot.command(name="carta")
async def ver_carta(ctx, *, search_term: str):
    """Ver detalhes de uma carta específica por nome ou ID"""
    search_term = search_term.strip().upper()

    # Primeiro, tentar buscar por ID exato
    card_data = get_card_by_id(search_term)
    found_card_id = search_term

    # Se não encontrou por ID, buscar por nome
    if not card_data:
        for card_id in get_all_card_ids():
            card = get_card_by_id(card_id)
            if card and search_term.lower() in card['name'].lower():
                card_data = card
                found_card_id = card_id
                break

    if not card_data:
        await ctx.send(f"❌ Carta '{search_term}' não encontrada. Use nome ou ID da carta.")
        return

    # Verificar se o usuário possui esta carta
    async with aiosqlite.connect(TCG_DB_PATH) as tcg_db:
        cursor = await tcg_db.execute('''
            SELECT quantity FROM tcg_collection
            WHERE user_id = ? AND card_id = ?
        ''', (ctx.author.id, found_card_id))
        collection_data = await cursor.fetchone()

        user_quantity = collection_data[0] if collection_data else 0

    # Cores por raridade
    rarity_colors = {
        "Common": 0x808080,     # Cinza
        "Uncommon": 0x00ff00,   # Verde
        "Rare": 0x0099ff,       # Azul
        "Legendary": 0xff6600   # Laranja
    }

    rarity_emoji = {
        "Common": "⚪",
        "Uncommon": "🟢",
        "Rare": "🔵",
        "Legendary": "🟠"
    }

    embed = discord.Embed(
        title=f"{rarity_emoji.get(card_data['rarity'], '❓')} {card_data['name']}",
        color=rarity_colors.get(card_data['rarity'], 0x808080)
    )

    # Informações básicas
    embed.add_field(
        name="📋 Informações",
        value=f"**ID:** {found_card_id}\n**Raridade:** {card_data['rarity']}\n**Tipo:** {card_data['type']}\n**Set:** {card_data['set']}\n**Variante:** {card_data.get('variant', 'Standard')}",
        inline=True
    )

    # Estatísticas
    stats_text = f"**Custo:** {card_data['cost']}⭐"
    if card_data['power'] > 0 or card_data['hp'] > 0:
        stats_text += f"\n**Poder:** {card_data['power']}⚔️\n**HP:** {card_data['hp']}❤️"

    embed.add_field(
        name="⚡ Estatísticas",
        value=stats_text,
        inline=True
    )

    # Sua posse
    embed.add_field(
        name="📦 Sua Coleção",
        value=f"Você possui: **{user_quantity}x**" if user_quantity > 0 else "❌ Você não possui esta carta",
        inline=True
    )

    # Traits
    if card_data.get('traits'):
        embed.add_field(
            name="🏷️ Traits",
            value=" • ".join(card_data['traits']),
            inline=False
        )

    # Descrição da carta
    if card_data.get('description'):
            description = card_data['description']
            if len(description) > 1024:
                description = description[:1020] + "..."
            embed.add_field(
                name="📜 Descrição",
                value=description,
                inline=False
            )

    await ctx.send(embed=embed)

# ==========================
# RODAR BOT
# ==========================

import asyncio

async def main():
    try:
        await bot.start("MTM5NzgyMjY1NDQ3OTczMjc3Ng.GMvNyB.ZuFzCycHRIjkykwKKSB1EQMeTPpFJKzWremvXU")
    except Exception as e:
        print(f"Erro ao iniciar o bot: {e}")
        await asyncio.sleep(5)
        print("Tentando reconectar...")
        await main()

if __name__ == "__main__":
    asyncio.run(main())