import discord
from discord.ext import commands, tasks
import aiosqlite
import datetime
import math
from collections import defaultdict

intents = discord.Intents.default()
intents.messages = True
intents.message_content = True

bot = commands.Bot(command_prefix='!', intents=intents, help_command=None)

DB_PATH = "starwars_rp.db"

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
]

# ==========================
# SISTEMA TCG STAR WARS UNLIMITED - REFORMULADO
# ==========================

# Base de dados completa de cartas com IDs únicos baseados nos Card Numbers oficiais
TCG_CARDS_DATABASE = {
    # === COMMON CARDS ===
    "SOR_001": {
        "name": "Stormtrooper",
        "set": "Spark of Rebellion",
        "type": "Unit",
        "traits": ["Imperial", "Trooper"],
        "cost": 2,
        "power": 2,
        "hp": 2,
        "rarity": "Common",
        "variant": "Standard",
        "image_url": "https://starwarsunlimited.com/api/cards/SOR/001.png",
        "description": "When Played: You may search your deck for up to 2 Stormtrooper units, reveal them, and draw them. \n\nWhile building the Empire's ranks, quantity is valued over quality."
    },
    "SOR_002": {
        "name": "Clone Trooper",
        "set": "Spark of Rebellion",
        "type": "Unit",
        "traits": ["Clone", "Trooper"],
        "cost": 2,
        "power": 2,
        "hp": 2,
        "rarity": "Common",
        "variant": "Standard",
        "image_url": "https://starwarsunlimited.com/api/cards/SOR/002.png",
        "description": "When Played: Ready a resource.\n\n\"We're just clones, sir. We're meant to be expendable.\""
    },
    "SOR_003": {
        "name": "B1 Battle Droid",
        "set": "Spark of Rebellion",
        "type": "Unit",
        "traits": ["Droid", "Trooper"],
        "cost": 1,
        "power": 1,
        "hp": 1,
        "rarity": "Common",
        "variant": "Standard",
        "image_url": "https://starwarsunlimited.com/api/cards/SOR/003.png",
        "description": "Overwhelm (When attacking an enemy unit, deal excess damage to the opponent's base.)\n\n\"Roger, roger.\""
    },
    "SOR_004": {
        "name": "Rebel Trooper",
        "set": "Spark of Rebellion",
        "type": "Unit",
        "traits": ["Rebel", "Trooper"],
        "cost": 2,
        "power": 2,
        "hp": 2,
        "rarity": "Common",
        "variant": "Standard",
        "image_url": "https://starwarsunlimited.com/api/cards/SOR/004.png",
        "description": "When Played: Give a Shield token to another friendly unit.\n\nThey fight not for power, but for hope."
    },
    "SOR_005": {
        "name": "First Order Stormtrooper",
        "set": "Spark of Rebellion",
        "type": "Unit",
        "traits": ["First Order", "Trooper"],
        "cost": 2,
        "power": 2,
        "hp": 2,
        "rarity": "Common",
        "variant": "Standard",
        "image_url": "https://starwarsunlimited.com/api/cards/SOR/005.png",
        "description": "Sentinel (Units in this arena can't attack your base unless they defeat this unit first.)\n\n\"We are the First Order.\""
    },
    "SOR_120": {
        "name": "Repair",
        "set": "Spark of Rebellion",
        "type": "Event",
        "traits": ["Cunning"],
        "cost": 1,
        "power": 0,
        "hp": 0,
        "rarity": "Common",
        "variant": "Standard",
        "image_url": "https://starwarsunlimited.com/api/cards/SOR/120.png",
        "description": "Heal 3 damage from a unit.\n\n\"Almost there... just a few more adjustments.\""
    },
    "SOR_121": {
        "name": "Sabotage",
        "set": "Spark of Rebellion",
        "type": "Event",
        "traits": ["Cunning"],
        "cost": 2,
        "power": 0,
        "hp": 0,
        "rarity": "Common",
        "variant": "Standard",
        "image_url": "https://starwarsunlimited.com/api/cards/SOR/121.png",
        "description": "Deal 2 damage to a unit. If it's defeated this way, ready a resource.\n\n\"The perfect sabotage is one they never see coming.\""
    },
    "SOR_150": {
        "name": "Blaster Pistol",
        "set": "Spark of Rebellion",
        "type": "Upgrade",
        "traits": ["Weapon"],
        "cost": 1,
        "power": 1,
        "hp": 0,
        "rarity": "Common",
        "variant": "Standard",
        "image_url": "https://starwarsunlimited.com/api/cards/SOR/150.png",
        "description": "Attached unit gains: 'When Played: You may deal 1 damage to an enemy unit.'\n\nSimple, reliable, and deadly in the right hands."
    },

    # === UNCOMMON CARDS ===
    "SOR_030": {
        "name": "Death Trooper",
        "set": "Spark of Rebellion",
        "type": "Unit",
        "traits": ["Imperial", "Trooper"],
        "cost": 4,
        "power": 4,
        "hp": 3,
        "rarity": "Uncommon",
        "variant": "Standard",
        "image_url": "https://starwarsunlimited.com/api/cards/SOR/030.png",
        "description": "When Played: You may defeat a damaged enemy unit.\n\nElite soldiers of the Empire, striking fear into the hearts of rebels everywhere."
    },
    "SOR_031": {
        "name": "Clone Captain Rex",
        "set": "Spark of Rebellion",
        "type": "Unit",
        "traits": ["Clone", "Official"],
        "cost": 4,
        "power": 3,
        "hp": 4,
        "rarity": "Uncommon",
        "variant": "Standard",
        "image_url": "https://starwarsunlimited.com/api/cards/SOR/031.png",
        "description": "When Played: Search your deck for a Clone unit, reveal it, and draw it.\n\n\"Experience outranks everything.\""
    },
    "SOR_032": {
        "name": "IG-88",
        "set": "Spark of Rebellion",
        "type": "Unit",
        "traits": ["Droid", "Bounty Hunter"],
        "cost": 5,
        "power": 4,
        "hp": 4,
        "rarity": "Uncommon",
        "variant": "Standard",
        "image_url": "https://starwarsunlimited.com/api/cards/SOR/032.png",
        "description": "When Defeated: Deal damage to an enemy unit equal to this unit's remaining power.\n\n\"I will find them. It is what I do.\""
    },
    "SOR_037": {
        "name": "TIE Fighter",
        "set": "Spark of Rebellion",
        "type": "Unit",
        "traits": ["Imperial", "Fighter"],
        "cost": 3,
        "power": 3,
        "hp": 1,
        "rarity": "Uncommon",
        "variant": "Standard",
        "image_url": "https://starwarsunlimited.com/api/cards/SOR/037.png",
        "description": "Ambush (When you play this unit, it may ready and attack an enemy unit.)\n\nFast and numerous, they swarm across the battlefield."
    },
    "SOR_038": {
        "name": "X-wing",
        "set": "Spark of Rebellion",
        "type": "Unit",
        "traits": ["Rebel", "Fighter"],
        "cost": 4,
        "power": 3,
        "hp": 3,
        "rarity": "Uncommon",
        "variant": "Standard",
        "image_url": "https://starwarsunlimited.com/api/cards/SOR/038.png",
        "description": "When Played: You may deal 2 damage to an enemy unit.\n\nThe starfighter that dealt the killing blow to the Death Star."
    },
    "SOR_140": {
        "name": "Force Lightning",
        "set": "Spark of Rebellion",
        "type": "Event",
        "traits": ["Force", "Villainy"],
        "cost": 3,
        "power": 0,
        "hp": 0,
        "rarity": "Uncommon",
        "variant": "Standard",
        "image_url": "https://starwarsunlimited.com/api/cards/SOR/140.png",
        "description": "Deal 3 damage divided as you choose among any number of units.\n\n\"Power! Unlimited power!\""
    },
    "SOR_160": {
        "name": "Lightsaber",
        "set": "Spark of Rebellion",
        "type": "Upgrade",
        "traits": ["Weapon", "Jedi", "Sith"],
        "cost": 2,
        "power": 3,
        "hp": 0,
        "rarity": "Uncommon",
        "variant": "Standard",
        "image_url": "https://starwarsunlimited.com/api/cards/SOR/160.png",
        "description": "Attached unit gains: 'When Played: You may defeat an enemy unit with 3 or less remaining HP.'\n\nAn elegant weapon for a more civilized age."
    },

    # === RARE CARDS ===
    "SOR_060": {
        "name": "Darth Vader",
        "set": "Spark of Rebellion",
        "type": "Unit",
        "traits": ["Force User", "Imperial", "Sith"],
        "cost": 8,
        "power": 7,
        "hp": 8,
        "rarity": "Rare",
        "variant": "Standard",
        "image_url": "https://starwarsunlimited.com/cards?cid=9389694773",
        "description": "Overwhelm (When attacking an enemy unit, deal excess damage to the opponent's base.)\nWhen Played: Deal 1 damage to each enemy unit.\n\n\"I find your lack of faith disturbing.\""
    },
    "SOR_061": {
        "name": "Luke Skywalker",
        "set": "Spark of Rebellion",
        "type": "Unit",
        "traits": ["Force User", "Rebel", "Jedi"],
        "cost": 7,
        "power": 6,
        "hp": 6,
        "rarity": "Rare",
        "variant": "Standard",
        "image_url": "https://starwarsunlimited.com/api/cards/SOR/061.png",
        "description": "When Played: You may ready up to 2 resources.\nWhen Defeated: You may play an Event from your hand for free.\n\n\"I'll never turn to the dark side.\""
    },
    "SOR_062": {
        "name": "Princess Leia",
        "set": "Spark of Rebellion",
        "type": "Unit",
        "traits": ["Official", "Rebel"],
        "cost": 5,
        "power": 4,
        "hp": 5,
        "rarity": "Rare",
        "variant": "Standard",
        "image_url": "https://starwarsunlimited.com/api/cards/SOR/062.png",
        "description": "When Played: Ready all friendly units.\nAction [3 resources]: Ready this unit.\n\n\"Help me, Obi-Wan Kenobi. You're my only hope.\""
    },
    "SOR_067": {
        "name": "Millennium Falcon",
        "set": "Spark of Rebellion",
        "type": "Unit",
        "traits": ["Transport", "Rebel"],
        "cost": 8,
        "power": 6,
        "hp": 8,
        "rarity": "Rare",
        "variant": "Standard",
        "image_url": "https://starwarsunlimited.com/api/cards/SOR/067.png",
        "description": "Ambush (When you play this unit, it may ready and attack an enemy unit.)\nWhen Played: You may heal 4 damage from your base.\n\n\"She may not look like much, but she's got it where it counts.\""
    },
    "SOR_170": {
        "name": "I Am Your Father",
        "set": "Spark of Rebellion",
        "type": "Event",
        "traits": ["Force"],
        "cost": 6,
        "power": 0,
        "hp": 0,
        "rarity": "Rare",
        "variant": "Standard",
        "image_url": "https://starwarsunlimited.com/api/cards/SOR/170.png",
        "description": "Search an opponent's deck for a card, reveal it, and put it into their hand. Then they shuffle their deck.\n\n\"Search your feelings, you know it to be true.\""
    },
    "SOR_200": {
        "name": "Death Star",
        "set": "Spark of Rebellion",
        "type": "Base",
        "traits": ["Imperial"],
        "cost": 0,
        "power": 0,
        "hp": 25,
        "rarity": "Rare",
        "variant": "Standard",
        "image_url": "https://starwarsunlimited.com/api/cards/SOR/200.png",
        "description": "Epic Action: If you control 6 or more resources, defeat all enemy units.\n\n\"That's no moon... it's a space station.\""
    },

    # === LEGENDARY CARDS ===
    "SOR_001L": {
        "name": "Emperor Palpatine",
        "set": "Spark of Rebellion",
        "type": "Leader",
        "traits": ["Force User", "Imperial", "Official", "Sith"],
        "cost": 0,
        "power": 0,
        "hp": 30,
        "rarity": "Legendary",
        "variant": "Standard",
        "image_url": "https://starwarsunlimited.com/api/cards/SOR/001L.png",
        "description": "Epic Action: Deal 8 damage to a unit.\nDeploy: Deal 1 damage to an enemy unit.\n\n\"Good. Use your aggressive feelings, boy. Let the hate flow through you.\""
    },
    "SOR_002L": {
        "name": "Luke Skywalker",
        "set": "Spark of Rebellion",
        "type": "Leader",
        "traits": ["Force User", "Jedi", "Rebel"],
        "cost": 0,
        "power": 0,
        "hp": 30,
        "rarity": "Legendary",
        "variant": "Standard",
        "image_url": "https://starwarsunlimited.com/api/cards/SOR/002L.png",
        "description": "Epic Action: Ready all friendly units.\nDeploy: You may heal 2 damage from your base.\n\n\"I am a Jedi, like my father before me.\""
    },
    "SOR_003L": {
        "name": "Darth Vader",
        "set": "Spark of Rebellion",
        "type": "Leader",
        "traits": ["Force User", "Imperial", "Sith"],
        "cost": 0,
        "power": 0,
        "hp": 30,
        "rarity": "Legendary",
        "variant": "Standard",
        "image_url": "https://starwarsunlimited.com/api/cards/SOR/003L.png",
        "description": "Epic Action: Deal 4 damage to a unit and 4 damage to another unit.\nDeploy: Deal 2 damage to an enemy unit.\n\n\"You don't know the power of the dark side.\""
    },

    # === VARIANT CARDS (FOIL) ===
    "SOR_001F": {
        "name": "Stormtrooper",
        "set": "Spark of Rebellion",
        "type": "Unit",
        "traits": ["Imperial", "Trooper"],
        "cost": 2,
        "power": 2,
        "hp": 2,
        "rarity": "Common",
        "variant": "Foil",
        "image_url": "https://starwarsunlimited.com/api/cards/SOR/001F.png",
        "description": "When Played: You may search your deck for up to 2 Stormtrooper units, reveal them, and draw them. \n\nWhile building the Empire's ranks, quantity is valued over quality."
    },
    "SOR_060S": {
        "name": "Darth Vader",
        "set": "Spark of Rebellion",
        "type": "Unit",
        "traits": ["Force User", "Imperial", "Sith"],
        "cost": 8,
        "power": 7,
        "hp": 8,
        "rarity": "Rare",
        "variant": "Showcase",
        "image_url": "https://starwarsunlimited.com/api/cards/SOR/060S.png",
        "description": "Overwhelm (When attacking an enemy unit, deal excess damage to the opponent's base.)\nWhen Played: Deal 1 damage to each enemy unit.\n\n\"I find your lack of faith disturbing.\""
    },
    "SOR_001H": {
        "name": "Emperor Palpatine",
        "set": "Spark of Rebellion",
        "type": "Leader",
        "traits": ["Force User", "Imperial", "Official", "Sith"],
        "cost": 0,
        "power": 0,
        "hp": 30,
        "rarity": "Legendary",
        "variant": "Hyperspace",
        "image_url": "https://starwarsunlimited.com/api/cards/SOR/001H.png",
        "description": "Epic Action: Deal 8 damage to a unit.\nDeploy: Deal 1 damage to an enemy unit.\n\n\"Good. Use your aggressive feelings, boy. Let the hate flow through you.\""
    }
}

# Função para buscar carta por ID
def get_card_by_id(card_id):
    return TCG_CARDS_DATABASE.get(card_id, None)

# Função para buscar cartas por raridade
def get_cards_by_rarity(rarity):
    return [card_data for card_data in TCG_CARDS_DATABASE.values() if card_data["rarity"] == rarity]

# Função para buscar todas as cartas
def get_all_cards():
    return list(TCG_CARDS_DATABASE.values())

# Probabilidades de drop por raridade (melhoradas)
BOOSTER_DROP_RATES = {
    "Common": 0.60,      # 60% de chance
    "Uncommon": 0.28,    # 28% de chance
    "Rare": 0.10,        # 10% de chance
    "Legendary": 0.02    # 2% de chance
}

# Configurações do sistema
BOOSTER_PRICE = 150  # CG por booster
CARDS_PER_BOOSTER = 5  # Número de cartas por booster

# ==========================
# BANCO DE DADOS E INICIALIZAÇÃO
# ==========================

@bot.event
async def on_ready():
    print(f"Bot online como {bot.user}")
    await init_db()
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

async def init_db():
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

        # === SISTEMA TCG - TABELAS ===
        await db.execute('''
            CREATE TABLE IF NOT EXISTS tcg_collection (
                collection_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                card_id TEXT,
                card_name TEXT,
                card_rarity TEXT,
                card_set TEXT,
                card_type TEXT,
                card_cost INTEGER,
                card_power INTEGER,
                card_hp INTEGER,
                card_image_url TEXT,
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
                sender_card_name TEXT,
                receiver_card_name TEXT,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        await db.execute('''
            CREATE TABLE IF NOT EXISTS tcg_sales (
                sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
                seller_id INTEGER,
                card_name TEXT,
                card_rarity TEXT,
                price_cg INTEGER,
                status TEXT DEFAULT 'available',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Inicializar estoque se vazio
        cursor = await db.execute("SELECT COUNT(*) FROM shop_stock")
        count = (await cursor.fetchone())[0]

        if count == 0:
            for item in shop_items:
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
        cursor = await db.execute("SELECT current_stock, price, durability, user_limit, category FROM shop_stock WHERE item_name = ?", (item_name,))
        item = await cursor.fetchone()

        if not item:
            await ctx.send("❌ Item não encontrado na loja!")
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

        # Limites inventário por categoria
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
        cursor = await db.execute("SELECT credits FROM users WHERE user_id = ?", (ctx.author.id,))
        row = await cursor.fetchone()
        credits = row[0] if row else 0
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
    limits = {"Arma": 4, "Suporte": 2, "Tático": 1, "Extra": 999}

    embed = discord.Embed(
        title=f"📦 Inventário de {target.name}",
        color=0x00ff00
    )

    # Adicionar uso de slots
    usage_text = []
    for category in ["Arma", "Suporte", "Tático", "Extra"]:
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
            # Tentar encontrar itens semelhantes se a correspondência exata falhar
            cursor = await db.execute("SELECT inventory_id, item_name, durability FROM inventory WHERE user_id = ? AND item_name LIKE ? ORDER BY inventory_id LIMIT 1", (ctx.author.id, f"%{item_name}%"))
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
            # tentar encontrar itens semelhantes se a correspondência exata falhar
            if inventory_id:
                cursor = await db.execute("SELECT inventory_id, item_name, durability, repair_count FROM inventory WHERE user_id = ? AND item_name LIKE ? AND inventory_id = ?", (ctx.author.id, f"%{item_name}%", inventory_id))
            else:
                cursor = await db.execute("SELECT inventory_id, item_name, durability, repair_count FROM inventory WHERE user_id = ? AND item_name LIKE ? ORDER BY inventory_id LIMIT 1", (ctx.author.id, f"%{item_name}%"))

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
        cursor = await db.execute("SELECT credits FROM users WHERE user_id = ?", (ctx.author.id,))
        row = await cursor.fetchone()
        credits = row[0] if row else 0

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

    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT credits FROM users WHERE user_id = ?", (ctx.author.id,))
        row = await cursor.fetchone()
        credits = row[0] if row else 0

        if credits < amount:
            await ctx.send("❌ Você não tem créditos suficientes para transferir.")
            return

        new_credits = credits - amount
        await db.execute("UPDATE users SET credits = ? WHERE user_id = ?", (new_credits, ctx.author.id))

        cursor = await db.execute("SELECT credits FROM users WHERE user_id = ?", (member.id,))
        row = await cursor.fetchone()
        credits = row[0] if row else 0
        new_credits = credits + amount
        await db.execute("UPDATE users SET credits = ? WHERE user_id = ?", (new_credits, member.id))

        await db.commit()

    await ctx.send(f"✅ Transferidos {amount} CG para {member.name}. Saldo restante: {new_credits} CG.")

# ==========================
# DESCARTAR ITEM
# ==========================

@bot.command(name="descartar")
async def descartar(ctx, *args):
    if len(args) == 1:
        # descartar <item_name> - discard first item
        item_name = args[0].strip()
        inventory_id = None
    elif len(args) == 2:
        # descartar <item_name> <inventory_id> - discard specific item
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
            cursor = await db.execute("SELECT credits FROM users WHERE user_id = ?", (self.target.id,))
            user_data = await cursor.fetchone()
            credits = user_data[0] if user_data else 0

            # Buscar rankings
            cursor = await db.execute("SELECT rank_type, wins FROM rankings WHERE user_id = ?", (self.target.id,))
            rankings_data = dict(await cursor.fetchall())

            # Contar itens no inventário por categoria
            cursor = await db.execute("SELECT category, COUNT(*) FROM inventory WHERE user_id = ? GROUP BY category", (self.target.id,))
            inventory_stats = dict(await cursor.fetchall())

            # Buscar materiais
            # Materiais não aparecem mais no inventário, apenas no saldo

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
            for category in ["Arma", "Suporte", "Tático", "Extra"]:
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
                "`!setfaction <facção>` - Definir facção\n"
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
# SISTEMA DE MINERAÇÃO
# ==========================

@bot.command(name="minerar")
async def minerar(ctx):
    import random

    async with aiosqlite.connect(DB_PATH) as db:
        # Verificar cooldown
        cursor = await db.execute("SELECT last_mining FROM mining_cooldown WHERE user_id = ?", (ctx.author.id,))
        cooldown_data = await cursor.fetchone()

        now = datetime.datetime.utcnow()

        if cooldown_data:
            last_mining = datetime.datetime.fromisoformat(cooldown_data[0])
            time_diff = now - last_mining

            if time_diff.total_seconds() < 86400:  # 24 horas = 86400 segundos
                hours_left = (86400 - time_diff.total_seconds()) / 3600
                await ctx.send(f"⏳ Você já minerou recentemente. Aguarde {hours_left:.1f} horas para minerar novamente.")
                return

        # 15% de chance de falhar na mineração
        if random.random() < 0.15:
            # Atualizar cooldown mesmo se falhar
            await db.execute('''
                INSERT INTO mining_cooldown (user_id, last_mining) VALUES (?, ?)
                ON CONFLICT(user_id) DO UPDATE SET last_mining = excluded.last_mining
            ''', (ctx.author.id, now.isoformat()))
            await db.commit()

            embed = discord.Embed(
                title="⛏️ Mineração Falhou!",
                description="Você não conseguiu encontrar nenhum material desta vez. Tente novamente em 24 horas.",
                color=0x8B0000
            )
            embed.set_footer(text="Próxima mineração disponível em 24 horas")
            await ctx.send(embed=embed)
            return

        # Sistema de mineração com 1-4 itens aleatórios no total
        total_items = random.randint(1, 4)
        found_materials = {"sucatas": 0, "cristal_foco": 0, "dedlanita": 0}

        # Distribuir os itens aleatoriamente com taxa aumentada para Sucatas
        for _ in range(total_items):
            # Chances ajustadas: 75% Sucatas, 20% Cristal de Foco, 5% Dedlanita
            roll = random.random()
            if roll < 0.75:
                found_materials["sucatas"] += 1
            elif roll < 0.95:
                found_materials["cristal_foco"] += 1
            else:
                found_materials["dedlanita"] += 1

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
            title="⛏️ Mineração Concluída!",
            description=f"Você encontrou {total_items} itens: {', '.join(results)}",
            color=0x8B4513
        )
        embed.set_footer(text="Próxima mineração disponível em 24 horas")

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

        # Só pode desmanchar itens quebrados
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
        await ctx.send("❌ Uso: `!contrabando_vender <item> <sucatas> <cristal_foco> [dedlanita] [ID]`")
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
        cursor = await db.execute("SELECT credits FROM users WHERE user_id = ?", (ctx.author.id,))
        new_credits_balance = (await cursor.fetchone())[0]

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

@bot.command(name="addcg")
@is_admin()
async def addcg(ctx, member: discord.Member, amount: int):
    if amount <= 0:
        await ctx.send("❌ Quantidade deve ser maior que zero.")
        return

    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT credits FROM users WHERE user_id = ?", (member.id,))
        row = await cursor.fetchone()
        credits = row[0] if row else 0
        new_credits = credits + amount

        await db.execute('''
            INSERT INTO users (user_id, credits) VALUES (?, ?)
            ON CONFLICT(user_id) DO UPDATE SET credits = excluded.credits
        ''', (member.id, new_credits))
        await db.commit()

    await ctx.send(f"✅ Adicionados {amount} CG para {member.name}. Novo saldo: {new_credits} CG.")

@bot.command(name="removercg")
@is_admin()
async def removercg(ctx, member: discord.Member, amount: int):
    if amount <= 0:
        await ctx.send("❌ Quantidade deve ser maior que zero.")
        return

    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT credits FROM users WHERE user_id = ?", (member.id,))
        row = await cursor.fetchone()
        credits = row[0] if row else 0
        new_credits = max(0, credits - amount)

        await db.execute("UPDATE users SET credits = ? WHERE user_id = ?", (new_credits, member.id))
        await db.commit()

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
            # Try to find similar items if exact match fails
            if inventory_id:
                cursor = await db.execute("SELECT inventory_id, item_name, durability FROM inventory WHERE user_id = ? AND item_name LIKE ? AND inventory_id = ?", (ctx.author.id, f"%{item_name}%", inventory_id))
            else:
                cursor = await db.execute("SELECT inventory_id, item_name, durability FROM inventory WHERE user_id = ? AND item_name LIKE ? ORDER BY inventory_id LIMIT 1", (ctx.author.id, f"%{item_name}%"))

            item = await cursor.fetchone()

            if not item:
                if inventory_id:
                    await ctx.send(f"❌ Item '{item_name}' com ID {inventory_id} não encontrado no seu inventário.")
                else:
                    await ctx.send(f"❌ Item '{item_name}' não encontrado no seu inventário. Use `!inventario` para ver seus itens.")
                return

        inventory_id, found_item_name, durability = item

        # Buscar durabilidade máxima do item para comparar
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

        cursor = await db.execute("SELECT credits FROM users WHERE user_id = ?", (ctx.author.id,))
        row = await cursor.fetchone()
        credits = row[0] if row else 0
        new_credits = credits + earnings

        await db.execute("UPDATE users SET credits = ? WHERE user_id = ?", (new_credits, ctx.author.id))
        await db.commit()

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
        user = await bot.fetch_user(user_id)
        embed.add_field(name=f"{i}. {user.name}", value=f"{credits} CG", inline=False)

    await ctx.send(embed=embed)

# ==========================
# AJUDA
# ==========================

@bot.command(name="ajuda")
async def ajuda(ctx):
    embed = discord.Embed(
        title="📚 Ajuda do Bot Star Wars RP",
        description="Comandos disponíveis organizados por categoria:",
        color=0x00ff00
    )

    # Comandos básicos
    embed.add_field(
        name="💰 Economia",
        value=(
            "`!presença` - Resgate 100 CG do seu treino\n"
            "`!saldo` - Ver seus créditos galácticos\n"
            "`!transferir @usuário <quantidade>` - Transferir créditos\n"
            "`!ranking` - Ver ranking dos mais ricos"
        ),
        inline=False
    )

    # Loja e inventário
    embed.add_field(
        name="🛒 Loja & Inventário",
        value=(
            "`!loja` - Abre a loja com categorias interativas\n"
            "`!comprar <item> [quantidade]` - Comprar item na loja\n"
            "`!inventario` - Ver seus itens\n"
            "`!detalhes <item>` - Ver detalhes de um item específico\n"
            "`!usar <item> [ID]` - Usar um item do inventário\n"
            "`!reparar <item> [ID]` - Reparar um item quebrado\n"
            "`!vender <item> [ID]` - Vender um item do inventário\n"
            "`!descartar <item> [ID]` - Descartar um item"
        ),
        inline=False
    )

    # Sistema de perfil
    embed.add_field(
        name="👤 Perfil & Customização",
        value=(
            "`!perfil [@usuário]` - Ver perfil interativo personalizado\n"
            "`!setbio <texto>` - Definir biografia do perfil\n"
            "`!settitle <título>` - Definir título do perfil\n"
            "`!setfaction <facção>` - Definir facção (República, Império, etc.)\n"
            "`!setweapon <arma>` - Definir arma favorita\n"
            "`!setcolor <hex>` - Definir cor do perfil (ex: FF0000)"
        ),
        inline=False
    )

    # Rankings de competição
    embed.add_field(
        name="🏆 Rankings de Competições",
        value=(
            "`!rankings [tipo]` - Ver rankings de competições\n"
            "Tipos: corrida, sabre, sniper, blaster, all"
        ),
        inline=False
    )

    # Sistema de contrabando
    embed.add_field(
        name="🖤 Sistema de Contrabando",
        value=(
            "`!minerar` - Minerar materiais (cooldown 24h)\n"
            "`!desmanchar <item> [ID]` - Desmanchar itens quebrados\n"
            "`!mercado_negro [categoria]` - Ver mercado negro\n"
            "`!contrabando_vender <item> <sucatas> <cristal> [dedlanita] [ID]`\n"
            "`!contrabando_comprar <ID>` - Comprar do mercado negro\n"
            "`!vender_material <material> <quantidade>` - Vender na loja"
        ),
        inline=False
    )

    # Sistema TCG
    embed.add_field(
        name="🎴 TCG Star Wars Unlimited",
        value=(
            "`!booster [quantidade]` - Comprar 1-20 booster packs (150 CG cada)\n"
            "`!colecao [@usuário]` - Ver coleção de cartas\n"
            "`!carta <nome>` - Ver detalhes e imagem de uma carta específica\n"
            "`!trocar @usuário <minha_carta> <carta_dele>` - Propor troca\n"
            "`!aceitar_troca` - Aceitar última proposta recebida\n"
            "`!rejeitar_troca` - Rejeitar última proposta recebida\n"
            "`!minhas_trocas` - Ver suas propostas pendentes"
        ),
        inline=False
    )

    # Sistema de Venda de Cartas
    embed.add_field(
        name="💰 Mercado de Cartas",
        value=(
            "`!vender_carta <preço> <nome_carta>` - Colocar carta à venda\n"
            "`!mercado_cartas [raridade]` - Ver cartas à venda\n"
            "`!comprar_carta <ID>` - Comprar carta de outro jogador\n"
            "`!minhas_vendas` - Ver suas cartas à venda\n"
            "`!cancelar_venda <ID>` - Cancelar uma venda\n"
        ),
        inline=False
    )

    # Comandos staff
    embed.add_field(
        name="🔧 Comandos Staff",
        value=(
            "`!addcg @usuário <quantidade>` - Adicionar créditos\n"
            "`!removercg @usuário <quantidade>` - Remover créditos\n"
            "`!additem @usuário <item> [qtd]` - Adicionar item\n"
            "`!removeritem @usuário <item> [qtd]` - Remover item\n"
            "`!addvitoria @usuário <tipo> [qtd]` - Adicionar vitórias\n"
            "`!removervitoria @usuário <tipo> [qtd]` - Remover vitórias\n"
            "`!addsucata @usuário <qtd>` - Adicionar sucatas\n"
            "`!addcristal @usuário <qtd>` - Adicionar cristal de foco\n"
            "`!adddedlanita @usuário <qtd>` - Adicionar dedlanita\n"
            "`!removersucata @usuário <qtd>` - Remover sucatas\n"
            "`!removercristal @usuário <qtd>` - Remover cristal\n"
            "`!removerdedlanita @usuário <qtd>` - Remover dedlanita\n"
            "`!resetdb` - Resetar a database"
        ),
        inline=False
    )

    # Sistema de Facção
    embed.add_field(
        name="🏛️ Sistema de Facção (Staff/Líder/Vice-Líder)",
        value=(
            "`!saldo_faccao [facção]` - Ver saldo de uma facção\n"
            "`!inventario_faccao [facção]` - Ver inventário de uma facção\n"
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
    await ctx.send(embed=embed)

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
    for category in ["Arma", "Suporte", "Tático", "Extra"]:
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

        embed = discord.Embed(
            title=f"🎴 Carta {self.current_card + 1}/{self.total_cards}: {card_data['name']}",
            color=rarity_colors[card_data['rarity']]
        )

        # Informações da carta
        embed.add_field(
            name="📋 Informações",
            value=f"{rarity_emoji[card_data['rarity']]} **{card_data['rarity']}** | **{card_data['type']}**\n**ID:** {card_id}\n**Set:** {card_data['set']}",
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

        # Definir imagem
        embed.set_image(url=card_data.get('image_url', ''))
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
                rarity_stats.append(f"{rarity_emoji[rarity]} {count} {rarity}")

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
    import random

    if quantidade <= 0:
        await ctx.send("❌ Você deve comprar pelo menos 1 booster.")
        return

    async with aiosqlite.connect(DB_PATH) as db:
        # Verificar créditos do usuário
        cursor = await db.execute("SELECT credits FROM users WHERE user_id = ?", (ctx.author.id,))
        row = await cursor.fetchone()
        credits = row[0] if row else 0

        total_cost = BOOSTER_PRICE * quantidade

        if credits < total_cost:
            await ctx.send(f"❌ Você não tem créditos suficientes! Precisa de {total_cost} CG, você tem {credits} CG.")
            return

        # Descontar créditos
        new_credits = credits - total_cost
        await db.execute("UPDATE users SET credits = ? WHERE user_id = ?", (new_credits, ctx.author.id))

        # Gerar cartas para todos os boosters
        all_pulled_cards = []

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

                # Selecionar carta aleatória da raridade escolhida
                available_cards = get_cards_by_rarity(selected_rarity)
                if available_cards:
                    selected_card_data = random.choice(available_cards)

                    # Obter ID da carta para usar no banco de dados
                    selected_card_id = None
                    for card_id, data in TCG_CARDS_DATABASE.items():
                        if data == selected_card_data:
                            selected_card_id = card_id
                            break

                    if not selected_card_id:
                        continue # Pular se não encontrar o ID da carta

                    # Verificar se já possui a carta
                    cursor = await db.execute('''
                        SELECT collection_id, quantity FROM tcg_collection
                        WHERE user_id = ? AND card_id = ?
                    ''', (ctx.author.id, selected_card_id))
                    existing = await cursor.fetchone()

                    is_new = existing is None
                    previous_qty = existing[0] if existing else 0

                    # Adicionar à coleção
                    if existing:
                        await db.execute('''
                            UPDATE tcg_collection SET quantity = quantity + 1
                            WHERE user_id = ? AND card_id = ?
                        ''', (ctx.author.id, selected_card_id))
                    else:
                        await db.execute('''
                            INSERT INTO tcg_collection (user_id, card_id, card_name, card_rarity, card_set, card_type, card_cost, card_power, card_hp, card_image_url, quantity)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
                        ''', (ctx.author.id, selected_card_id, selected_card_data['name'], selected_card_data['rarity'], selected_card_data['set'],
                              selected_card_data['type'], selected_card_data['cost'], selected_card_data['power'], selected_card_data['hp'], selected_card_data.get('image_url', '')))

                    all_pulled_cards.append((selected_card_id, is_new, previous_qty))

        await db.commit()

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
            new_count = 0
            repeated_count = 0

            for card_id, is_new, _ in all_pulled_cards:
                card_data = get_card_by_id(card_id)
                if card_data:
                    card_name = card_data['name']
                    rarity = card_data['rarity']

                    rarity_counts[rarity] += 1
                    if is_new:
                        new_count += 1
                    else:
                        repeated_count += 1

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
                    rarity_stats.append(f"{rarity_emoji[rarity]} {count} {rarity}")

            embed.add_field(
                name="📊 Por Raridade",
                value="\n".join(rarity_stats) if rarity_stats else "Nenhuma carta",
                inline=True
            )

            embed.add_field(
                name="📈 Novas vs Repetidas",
                value=f"🆕 Novas: {new_count}\n🔄 Repetidas: {repeated_count}",
                inline=True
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

class CatalogoView(View):
    def __init__(self, ctx):
        super().__init__(timeout=300)
        self.ctx = ctx
        self.current_page = 1
        self.cards_per_page = 6
        self.current_filter = "Todas"
        self.current_type = "Todas"
        self.all_cards = get_all_cards()

    async def get_filtered_cards(self):
        filtered_cards = self.all_cards

        # Filtrar por raridade
        if self.current_filter != "Todas":
            filtered_cards = [card for card in filtered_cards if card['rarity'] == self.current_filter]

        # Filtrar por tipo
        if self.current_type != "Todas":
            filtered_cards = [card for card in filtered_cards if card['type'] == self.current_type]

        return filtered_cards

    async def update_display(self, interaction=None):
        filtered_cards = await self.get_filtered_cards()
        total_pages = max(1, math.ceil(len(filtered_cards) / self.cards_per_page))
        self.current_page = min(self.current_page, total_pages)

        start_idx = (self.current_page - 1) * self.cards_per_page
        end_idx = start_idx + self.cards_per_page
        page_cards = filtered_cards[start_idx:end_idx]

        embed = discord.Embed(
            title="📚 Catálogo Star Wars Unlimited",
            description=f"**Total de cartas:** {len(self.all_cards)} | **Filtradas:** {len(filtered_cards)}",
            color=0x0099ff
        )

        embed.add_field(
            name="🔍 Filtros Ativos",
            value=f"**Raridade:** {self.current_filter} | **Tipo:** {self.current_type}\n**Página:** {self.current_page}/{total_pages}",
            inline=False
        )

        if page_cards:
            rarity_emoji = {"Common": "⚪", "Uncommon": "🟢", "Rare": "🔵", "Legendary": "🟠"}
            type_emoji = {"Unit": "⚔️", "Event": "⚡", "Upgrade": "🔧", "Base": "🏛️", "Leader": "👑"}

            cards_text = []
            for card in page_cards:
                card_id = next((k for k, v in TCG_CARDS_DATABASE.items() if v == card), "")
                emoji_r = rarity_emoji.get(card['rarity'], '❓')
                emoji_t = type_emoji.get(card['type'], '📄')

                stats_text = ""
                if card['cost'] > 0:
                    stats_text += f" [{card['cost']}⭐"
                    if card['power'] > 0 or card['hp'] > 0:
                        stats_text += f"|{card['power']}⚔️{card['hp']}❤️"
                    stats_text += "]"

                cards_text.append(f"{emoji_r}{emoji_t} **{card['name']}**{stats_text}\n`ID: {card_id}` • {card['variant']}")

            embed.add_field(
                name="🃏 Cartas nesta página:",
                value="\n\n".join(cards_text),
                inline=False
            )
        else:
            embed.add_field(
                name="🃏 Cartas:",
                value="Nenhuma carta encontrada com estes filtros.",
                inline=False
            )

        embed.set_footer(text="Use os botões para navegar | !carta <nome ou ID> para detalhes")

        if interaction:
            await interaction.response.edit_message(embed=embed, view=self)
        else:
            await self.ctx.send(embed=embed, view=self)

    @discord.ui.button(label="Todas", style=discord.ButtonStyle.secondary, row=0)
    async def todas_raridades(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Este não é seu catálogo!", ephemeral=True)
            return
        self.current_filter = "Todas"
        self.current_page = 1
        await self.update_display(interaction)

    @discord.ui.button(label="⚪ Common", style=discord.ButtonStyle.secondary, row=0)
    async def common_filter(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Este não é seu catálogo!", ephemeral=True)
            return
        self.current_filter = "Common"
        self.current_page = 1
        await self.update_display(interaction)

    @discord.ui.button(label="🟢 Uncommon", style=discord.ButtonStyle.success, row=0)
    async def uncommon_filter(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Este não é seu catálogo!", ephemeral=True)
            return
        self.current_filter = "Uncommon"
        self.current_page = 1
        await self.update_display(interaction)

    @discord.ui.button(label="🔵 Rare", style=discord.ButtonStyle.primary, row=0)
    async def rare_filter(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Este não é seu catálogo!", ephemeral=True)
            return
        self.current_filter = "Rare"
        self.current_page = 1
        await self.update_display(interaction)

    @discord.ui.button(label="🟠 Legendary", style=discord.ButtonStyle.danger, row=0)
    async def legendary_filter(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Este não é seu catálogo!", ephemeral=True)
            return
        self.current_filter = "Legendary"
        self.current_page = 1
        await self.update_display(interaction)

    @discord.ui.button(label="⚔️ Units", style=discord.ButtonStyle.secondary, row=1)
    async def unit_filter(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Este não é seu catálogo!", ephemeral=True)
            return
        self.current_type = "Unit"
        self.current_page = 1
        await self.update_display(interaction)

    @discord.ui.button(label="⚡ Events", style=discord.ButtonStyle.secondary, row=1)
    async def event_filter(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Este não é seu catálogo!", ephemeral=True)
            return
        self.current_type = "Event"
        self.current_page = 1
        await self.update_display(interaction)

    @discord.ui.button(label="🔧 Upgrades", style=discord.ButtonStyle.secondary, row=1)
    async def upgrade_filter(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Este não é seu catálogo!", ephemeral=True)
            return
        self.current_type = "Upgrade"
        self.current_page = 1
        await self.update_display(interaction)

    @discord.ui.button(label="👑 Leaders", style=discord.ButtonStyle.secondary, row=1)
    async def leader_filter(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Este não é seu catálogo!", ephemeral=True)
            return
        self.current_type = "Leader"
        self.current_page = 1
        await self.update_display(interaction)

    @discord.ui.button(label="🏛️ Bases", style=discord.ButtonStyle.secondary, row=1)
    async def base_filter(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Este não é seu catálogo!", ephemeral=True)
            return
        self.current_type = "Base"
        self.current_page = 1
        await self.update_display(interaction)

    @discord.ui.button(label="◀️", style=discord.ButtonStyle.secondary, row=2)
    async def prev_page(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Este não é seu catálogo!", ephemeral=True)
            return
        self.current_page = max(1, self.current_page - 1)
        await self.update_display(interaction)

    @discord.ui.button(label="▶️", style=discord.ButtonStyle.secondary, row=2)
    async def next_page(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message("Este não é seu catálogo!", ephemeral=True)
            return

        filtered_cards = await self.get_filtered_cards()
        total_pages = max(1, math.ceil(len(filtered_cards) / self.cards_per_page))
        self.current_page = min(total_pages, self.current_page + 1)
        await self.update_display(interaction)

@bot.command(name="catalogo")
async def catalogo_cartas(ctx):
    """Ver o catálogo completo de cartas Star Wars Unlimited"""
    view = CatalogoView(ctx)
    await view.update_display()

class ColecaoView(View):
    def __init__(self, ctx, target, cards):
        super().__init__(timeout=120)
        self.ctx = ctx
        self.target = target
        self.cards = cards
        self.current_page = 1
        self.cards_per_page = 6
        self.total_pages = max(1, math.ceil(len(cards) / self.cards_per_page))
        self.current_filter = "Todas"

    async def update_message(self, interaction=None):
        # Filtrar cartas baseado no filtro atual
        if self.current_filter == "Todas":
            filtered_cards = self.cards
        else:
            filtered_cards = [card for card in self.cards if card[1] == self.current_filter]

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

        for card in self.cards:
            rarity = card[1]
            quantity = card[3]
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
            for card in page_cards:
                card_name, rarity, card_type, quantity, cost, power, hp, image_url = card
                emoji = rarity_emojis[rarity]
                qty_text = f" (x{quantity})" if quantity > 1 else ""
                stats_text = f" | {power}⚔️{hp}❤️" if power > 0 or hp > 0 else ""
                cards_text.append(f"{emoji} **{card_name}**{qty_text} - {cost}⭐{stats_text}")

            embed.add_field(
                name="📋 Cartas nesta página:",
                value="\n".join(cards_text),
                inline=False
            )
        else:
            embed.add_field(
                name="📋 Cartas:",
                value="Nenhuma carta encontrada com este filtro.",
                inline=False
            )

        embed.set_footer(text="Use os botões para navegar | !carta <nome> para ver detalhes")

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

    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute('''
            SELECT card_name, card_rarity, card_type, quantity, card_cost, card_power, card_hp, card_image_url
            FROM tcg_collection
            WHERE user_id = ?
            ORDER BY
                CASE card_rarity
                    WHEN 'Legendary' THEN 1
                    WHEN 'Rare' THEN 2
                    WHEN 'Uncommon' THEN 3
                    WHEN 'Common' THEN 4
                END,
                card_name ASC
        ''', (target.id,))
        cards = await cursor.fetchall()

    if not cards:
        if target == ctx.author:
            await ctx.send("📦 Sua coleção está vazia. Use `!booster` para comprar seu primeiro booster!")
        else:
            await ctx.send(f"📦 A coleção de {target.name} está vazia.")
        return

    view = ColecaoView(ctx, target, cards)
    await view.update_message()

@bot.command(name="trocar")
async def trocar_carta(ctx, member: discord.Member, minha_carta: str, *, carta_dele: str):
    """Propor uma troca de cartas com outro jogador"""
    if member.id == ctx.author.id:
        await ctx.send("❌ Você não pode trocar cartas consigo mesmo!")
        return

    async with aiosqlite.connect(DB_PATH) as db:
        # Verificar se o usuário tem a carta que quer trocar
        cursor = await db.execute('''
            SELECT collection_id, quantity FROM tcg_collection
            WHERE user_id = ? AND LOWER(card_name) = LOWER(?)
        ''', (ctx.author.id, minha_carta))
        sender_card_data_in_collection = await cursor.fetchone()

        if not sender_card_data_in_collection:
            await ctx.send(f"❌ Você não possui a carta '{minha_carta}' em sua coleção.")
            return

        # Verificar se o outro jogador tem a carta desejada
        cursor = await db.execute('''
            SELECT collection_id, quantity FROM tcg_collection
            WHERE user_id = ? AND LOWER(card_name) = LOWER(?)
        ''', (member.id, carta_dele))
        receiver_card_data_in_collection = await cursor.fetchone()

        if not receiver_card_data_in_collection:
            await ctx.send(f"❌ {member.name} não possui a carta '{carta_dele}' em sua coleção.")
            return

        # Criar proposta de troca
        await db.execute('''
            INSERT INTO tcg_trades (sender_id, receiver_id, sender_card_name, receiver_card_name)
            VALUES (?, ?, ?, ?)
        ''', (ctx.author.id, member.id, minha_carta, carta_dele))
        await db.commit()

        embed = discord.Embed(
            title="🔄 Proposta de Troca",
            description=f"{ctx.author.mention} quer trocar com {member.mention}",
            color=0x00ff00
        )

        embed.add_field(
            name=f"🔄 {ctx.author.name} oferece:",
            value=f"**{minha_carta}**",
            inline=True
        )

        embed.add_field(
            name=f"🔄 {member.name} dá:",
            value=f"**{carta_dele}**",
            inline=True
        )

        embed.set_footer(text=f"{member.name}, use !aceitar_troca ou !rejeitar_troca para responder")

        await ctx.send(embed=embed)

@bot.command(name="aceitar_troca")
async def aceitar_troca(ctx):
    """Aceitar a última proposta de troca recebida"""
    async with aiosqlite.connect(DB_PATH) as db:
        # Buscar troca pendente mais recente
        cursor = await db.execute('''
            SELECT trade_id, sender_id, sender_card_name, receiver_card_name
            FROM tcg_trades
            WHERE receiver_id = ? AND status = 'pending'
            ORDER BY created_at DESC LIMIT 1
        ''', (ctx.author.id,))
        trade = await cursor.fetchone()

        if not trade:
            await ctx.send("❌ Você não tem nenhuma proposta de troca pendente.")
            return

        trade_id, sender_id, sender_card, receiver_card = trade

        # Verificar se ambos ainda têm as cartas
        cursor = await db.execute('''
            SELECT collection_id, quantity FROM tcg_collection
            WHERE user_id = ? AND card_name = ?
        ''', (sender_id, sender_card))
        sender_card_data = await cursor.fetchone()

        cursor = await db.execute('''
            SELECT collection_id, quantity FROM tcg_collection
            WHERE user_id = ? AND card_name = ?
        ''', (ctx.author.id, receiver_card))
        receiver_card_data = await cursor.fetchone()

        if not sender_card_data or not receiver_card_data:
            await ctx.send("❌ Uma das cartas não está mais disponível. A troca foi cancelada.")
            await db.execute("UPDATE tcg_trades SET status = 'cancelled' WHERE trade_id = ?", (trade_id,))
            await db.commit()
            return

        sender_collection_id, sender_qty = sender_card_data
        receiver_collection_id, receiver_qty = receiver_card_data

        # Realizar a troca
        # Remover carta do remetente
        if sender_qty > 1:
            await db.execute('''
                UPDATE tcg_collection SET quantity = quantity - 1
                WHERE collection_id = ?
            ''', (sender_collection_id,))
        else:
            await db.execute('''
                DELETE FROM tcg_collection WHERE collection_id = ?
            ''', (sender_collection_id,))

        # Remover carta do receptor
        if receiver_qty > 1:
            await db.execute('''
                UPDATE tcg_collection SET quantity = quantity - 1
                WHERE collection_id = ?
            ''', (receiver_collection_id,))
        else:
            await db.execute('''
                DELETE FROM tcg_collection WHERE collection_id = ?
            ''', (receiver_collection_id,))

        # Adicionar carta do remetente ao receptor
        cursor = await db.execute('''
            SELECT collection_id FROM tcg_collection
            WHERE user_id = ? AND card_name = ?
        ''', (ctx.author.id, sender_card))
        existing_sender_card_for_receiver = await cursor.fetchone()

        if existing_sender_card_for_receiver:
            await db.execute('''
                UPDATE tcg_collection SET quantity = quantity + 1
                WHERE collection_id = ?
            ''', (existing_sender_card_for_receiver[0],))
        else:
            # Buscar dados da carta para adicionar
            card_found = False
            for card_id, card_data in TCG_CARDS_DATABASE.items():
                if card_data['name'] == sender_card:
                    await db.execute('''
                        INSERT INTO tcg_collection (user_id, card_id, card_name, card_rarity, card_set, card_type, card_cost, card_power, card_hp, card_image_url, quantity)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
                    ''', (ctx.author.id, card_id, card_data['name'], card_data['rarity'], card_data['set'],
                          card_data['type'], card_data['cost'], card_data['power'], card_data['hp'], card_data.get('image_url', '')))
                    card_found = True
                    break

        # Adicionar carta do receptor ao remetente
        cursor = await db.execute('''
            SELECT collection_id FROM tcg_collection
            WHERE user_id = ? AND card_name = ?
        ''', (sender_id, receiver_card))
        existing_receiver_card_for_sender = await cursor.fetchone()

        if existing_receiver_card_for_sender:
            await db.execute('''
                UPDATE tcg_collection SET quantity = quantity + 1
                WHERE collection_id = ?
            ''', (existing_receiver_card_for_sender[0],))
        else:
            # Buscar dados da carta para adicionar
            card_found = False
            for card_id, card_data in TCG_CARDS_DATABASE.items():
                if card_data['name'] == receiver_card:
                    await db.execute('''
                        INSERT INTO tcg_collection (user_id, card_id, card_name, card_rarity, card_set, card_type, card_cost, card_power, card_hp, card_image_url, quantity)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
                    ''', (sender_id, card_id, card_data['name'], card_data['rarity'], card_data['set'],
                          card_data['type'], card_data['cost'], card_data['power'], card_data['hp'], card_data.get('image_url', '')))
                    card_found = True
                    break

        # Marcar troca como concluída
        await db.execute("UPDATE tcg_trades SET status = 'completed' WHERE trade_id = ?", (trade_id,))
        await db.commit()

        # Notificar ambos os jogadores
        sender_user = await bot.fetch_user(sender_id)

        embed = discord.Embed(
            title="✅ Troca Realizada!",
            description="A troca foi concluída com sucesso!",
            color=0x00ff00
        )

        embed.add_field(
            name=f"🔄 {sender_user.name} recebeu:",
            value=f"**{receiver_card}**",
            inline=True
        )

        embed.add_field(
            name=f"🔄 {ctx.author.name} recebeu:",
            value=f"**{sender_card}**",
            inline=True
        )

        await ctx.send(embed=embed)

@bot.command(name="rejeitar_troca")
async def rejeitar_troca(ctx):
    """Rejeitar a última proposta de troca recebida"""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute('''
            SELECT trade_id, sender_id, sender_card_name, receiver_card_name
            FROM tcg_trades
            WHERE receiver_id = ? AND status = 'pending'
            ORDER BY created_at DESC LIMIT 1
        ''', (ctx.author.id,))
        trade = await cursor.fetchone()

        if not trade:
            await ctx.send("❌ Você não tem nenhuma proposta de troca pendente.")
            return

        trade_id, sender_id, sender_card, receiver_card = trade

        await db.execute("UPDATE tcg_trades SET status = 'rejected' WHERE trade_id = ?", (trade_id,))
        await db.commit()

        sender_user = await bot.fetch_user(sender_id)
        await ctx.send(f"❌ Você rejeitou a proposta de troca de {sender_user.name} ({sender_card} por {receiver_card}).")

@bot.command(name="carta")
async def ver_carta(ctx, *, card_name: str):
    """Ver detalhes e imagem de uma carta específica"""
    # Buscar dados da carta no sistema TCG
    card_data = None
    found_card_id = None

    # Buscar por nome exato primeiro
    for card_id, data in TCG_CARDS_DATABASE.items():
        if data['name'].lower() == card_name.lower():
            card_data = data
            found_card_id = card_id
            break

    # Se não encontrou exato, buscar por ID
    if not card_data and card_name.upper() in TCG_CARDS_DATABASE:
        card_data = TCG_CARDS_DATABASE[card_name.upper()]
        found_card_id = card_name.upper()

    if not card_data:
        # Buscar carta similar se não encontrou exata
        possible_matches = []
        search_term = card_name.lower()

        for card_id, data in TCG_CARDS_DATABASE.items():
            if search_term in data['name'].lower():
                possible_matches.append(f"{data['name']} (ID: {card_id})")

        if possible_matches:
            matches_text = "\n".join(possible_matches[:5])
            await ctx.send(f"❌ Carta '{card_name}' não encontrada. Cartas similares:\n```{matches_text}```")
        else:
            await ctx.send(f"❌ Carta '{card_name}' não encontrada no sistema.")
        return

    # Verificar se o usuário possui esta carta na coleção
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute('''
            SELECT quantity FROM tcg_collection
            WHERE user_id = ? AND LOWER(card_name) = LOWER(?)
        ''', (ctx.author.id, card_data['name']))
        collection_data = await cursor.fetchone()

    owned_quantity = collection_data[0] if collection_data else 0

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

    type_emoji = {
        "Unit": "⚔️",
        "Event": "⚡",
        "Upgrade": "🔧",
        "Base": "🏛️",
        "Leader": "👑"
    }

    embed = discord.Embed(
        title=f"{rarity_emoji[card_data['rarity']]} {card_data['name']}",
        color=rarity_colors[card_data['rarity']]
    )

    # Informações básicas
    embed.add_field(
        name="📋 Informações Básicas",
        value=f"**ID:** {found_card_id}\n**Raridade:** {card_data['rarity']}\n**Tipo:** {type_emoji.get(card_data['type'], '📄')} {card_data['type']}\n**Set:** {card_data['set']}\n**Variante:** {card_data['variant']}",
        inline=True
    )

    # Stats da carta
    stats_text = f"**Custo:** {card_data['cost']}⭐"
    if card_data['power'] > 0 or card_data['hp'] > 0:
        stats_text += f"\n**Poder:** {card_data['power']}⚔️\n**HP:** {card_data['hp']}❤️"

    embed.add_field(
        name="⚡ Estatísticas",
        value=stats_text,
        inline=True
    )

    # Status na coleção
    if owned_quantity > 0:
        collection_status = f"✅ **Você possui:** {owned_quantity}x"
    else:
        collection_status = "❌ **Você não possui esta carta**"

    embed.add_field(
        name="📊 Sua Coleção",
        value=collection_status,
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

    # Definir imagem da carta
    if card_data.get('image_url'):
        embed.set_image(url=card_data['image_url'])

    await ctx.send(embed=embed)

@bot.command(name="minhas_trocas")
async def minhas_trocas(ctx):
    """Ver suas propostas de troca pendentes"""
    async with aiosqlite.connect(DB_PATH) as db:
        # Trocas enviadas
        cursor = await db.execute('''
            SELECT receiver_id, sender_card_name, receiver_card_name, created_at
            FROM tcg_trades
            WHERE sender_id = ? AND status = 'pending'
            ORDER BY created_at DESC
        ''', (ctx.author.id,))
        sent_trades = await cursor.fetchall()

        # Trocas recebidas
        cursor = await db.execute('''
            SELECT sender_id, sender_card_name, receiver_card_name, created_at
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
        for receiver_id, sender_card, receiver_card, created_at in sent_trades:
            try:
                receiver = await bot.fetch_user(receiver_id)
                sent_text.append(f"Para {receiver.name}: **{sender_card}** por **{receiver_card}**")
            except:
                sent_text.append(f"Para usuário desconhecido: **{sender_card}** por **{receiver_card}**")

        embed.add_field(
            name="📤 Enviadas (aguardando resposta)",
            value="\n".join(sent_text[:5]),
            inline=False
        )

    if received_trades:
        received_text = []
        for sender_id, sender_card, receiver_card, created_at in received_trades:
            try:
                sender = await bot.fetch_user(sender_id)
                received_text.append(f"De {sender.name}: **{sender_card}** por **{receiver_card}**")
            except:
                received_text.append(f"De usuário desconhecido: **{sender_card}** por **{receiver_card}**")

        embed.add_field(
            name="📥 Recebidas (use !aceitar_troca ou !rejeitar_troca)",
            value="\n".join(received_text[:5]),
            inline=False
        )

    await ctx.send(embed=embed)

@bot.command(name="vender_carta")
async def vender_carta(ctx, price: int, *, card_name: str):
    """Colocar uma carta à venda para outros jogadores por CG"""
    if price <= 0:
        await ctx.send("❌ O preço deve ser maior que zero.")
        return

    async with aiosqlite.connect(DB_PATH) as db:
        # Verificar se o usuário tem a carta
        cursor = await db.execute('''
            SELECT collection_id, quantity, card_rarity FROM tcg_collection
            WHERE user_id = ? AND LOWER(card_name) = LOWER(?)
        ''', (ctx.author.id, card_name))
        card_data_in_collection = await cursor.fetchone()

        if not card_data_in_collection:
            await ctx.send(f"❌ Você não possui a carta '{card_name}' em sua coleção.")
            return

        collection_id, quantity, card_rarity = card_data_in_collection

        # Remover uma carta da coleção
        if quantity > 1:
            await db.execute('''
                UPDATE tcg_collection SET quantity = quantity - 1
                WHERE collection_id = ?
            ''', (collection_id,))
        else:
            await db.execute('''
                DELETE FROM tcg_collection WHERE collection_id = ?
            ''', (collection_id,))

        # Adicionar à lista de vendas
        await db.execute('''
            INSERT INTO tcg_sales (seller_id, card_name, card_rarity, price_cg)
            VALUES (?, ?, ?, ?)
        ''', (ctx.author.id, card_name, card_rarity, price))

        await db.commit()

        rarity_emoji = {"Common": "⚪", "Uncommon": "🟢", "Rare": "🔵", "Legendary": "🟠"}

        embed = discord.Embed(
            title="💰 Carta Colocada à Venda!",
            description=f"{rarity_emoji.get(card_rarity, '❓')} **{card_name}** foi listada por **{price} CG**",
            color=0x00ff00
        )

        embed.add_field(
            name="📊 Detalhes",
            value=f"**Raridade:** {card_rarity}\n**Vendedor:** {ctx.author.name}",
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

        query = """
            SELECT sale_id, seller_id, card_name, card_rarity, price_cg, created_at
            FROM tcg_sales
            WHERE status = 'available'
            {}
            ORDER BY created_at DESC
            LIMIT ? OFFSET ?
        """
        count_query = "SELECT COUNT(*) FROM tcg_sales WHERE status = 'available' {}"
        where_clause = ""
        params = []

        if self.current_rarity.lower() != "todas":
            where_clause = "AND LOWER(card_rarity) = ?"
            params.append(self.current_rarity.lower())

        async with aiosqlite.connect(DB_PATH) as db:
            # Contar total de cartas
            cursor = await db.execute(count_query.format(where_clause), params)
            total_items = (await cursor.fetchone())[0]
            total_pages = max(1, math.ceil(total_items / items_per_page))

            # Ajustar página se inválida
            self.page = max(1, min(page, total_pages))
            offset = (self.page - 1) * items_per_page

            # Obter cartas
            cursor = await db.execute(query.format(where_clause), params + [items_per_page, offset])
            sales = await cursor.fetchall()

        embed = discord.Embed(
            title=f"🛒 Mercado de Cartas - {self.current_rarity.capitalize()}",
            description=f"Página {self.page}/{total_pages}",
            color=0x00ff00
        )

        if not sales:
            embed.description = "Nenhuma carta encontrada nesta categoria."
        else:
            rarity_emoji = {"common": "⚪", "uncommon": "🟢", "rare": "🔵", "legendary": "🟠"}

            for sale_id, seller_id, card_name, card_rarity, price_cg, created_at in sales:
                try:
                    seller = await bot.fetch_user(seller_id)
                    seller_name = seller.name
                except:
                    seller_name = "Usuário desconhecido"

                emoji = rarity_emoji.get(card_rarity.lower(), "❓")
                status = "🟢 Disponível"

                embed.add_field(
                    name=f"{status} {emoji} {card_name} - {price_cg} CG",
                    value=f"Vendedor: {seller_name} | Raridade: {card_rarity} | ID: {sale_id}",
                    inline=False
                )

        embed.set_footer(text="Use !comprar_carta <ID> para comprar")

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
        query = "SELECT COUNT(*) FROM tcg_sales WHERE status = 'available' {}"
        where_clause = ""
        params = []

        if self.current_rarity.lower() != "todas":
            where_clause = "AND LOWER(card_rarity) = ?"
            params.append(self.current_rarity.lower())

        async with aiosqlite.connect(DB_PATH) as db:
            cursor = await db.execute(query.format(where_clause), params)
            total_items = (await cursor.fetchone())[0]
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
    async with aiosqlite.connect(DB_PATH) as db:
        # Buscar venda
        cursor = await db.execute('''
            SELECT seller_id, card_name, card_rarity, price_cg
            FROM tcg_sales
            WHERE sale_id = ? AND status = 'available'
        ''', (sale_id,))
        sale_data = await cursor.fetchone()

        if not sale_data:
            await ctx.send("❌ Venda não encontrada ou já finalizada.")
            return

        seller_id, card_name, card_rarity, price_cg = sale_data

        if seller_id == ctx.author.id:
            await ctx.send("❌ Você não pode comprar sua própria carta!")
            return

        # Verificar créditos do comprador
        cursor = await db.execute("SELECT credits FROM users WHERE user_id = ?", (ctx.author.id,))
        buyer_data = await cursor.fetchone()
        buyer_credits = buyer_data[0] if buyer_data else 0

        if buyer_credits < price_cg:
            await ctx.send(f"❌ Você não tem créditos suficientes! Precisa de {price_cg} CG, você tem {buyer_credits} CG.")
            return

        # Realizar transação
        # Remover créditos do comprador
        new_buyer_credits = buyer_credits - price_cg
        await db.execute("UPDATE users SET credits = ? WHERE user_id = ?", (new_buyer_credits, ctx.author.id))

        # Adicionar créditos ao vendedor
        cursor = await db.execute("SELECT credits FROM users WHERE user_id = ?", (seller_id,))
        seller_data = await cursor.fetchone()
        seller_credits = seller_data[0] if seller_data else 0
        new_seller_credits = seller_credits + price_cg
        await db.execute('''
            INSERT INTO users (user_id, credits) VALUES (?, ?)
            ON CONFLICT(user_id) DO UPDATE SET credits = ?
        ''', (seller_id, new_seller_credits, new_seller_credits))

        # Adicionar carta ao comprador
        cursor = await db.execute('''
            SELECT collection_id FROM tcg_collection
            WHERE user_id = ? AND card_name = ?
        ''', (ctx.author.id, card_name))
        existing_card = await cursor.fetchone()

        if existing_card:
            await db.execute('''
                UPDATE tcg_collection SET quantity = quantity + 1
                WHERE collection_id = ?
            ''', (existing_card[0],))
        else:
            # Buscar dados da carta para adicionar
            card_found = False
            for card_id, card_data in TCG_CARDS_DATABASE.items():
                if card_data['name'] == card_name:
                    await db.execute('''
                        INSERT INTO tcg_collection (user_id, card_id, card_name, card_rarity, card_set, card_type, card_cost, card_power, card_hp, card_image_url, quantity)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
                    ''', (ctx.author.id, card_id, card_data['name'], card_data['rarity'], card_data['set'],
                          card_data['type'], card_data['cost'], card_data['power'], card_data['hp'], card_data.get('image_url', '')))
                    card_found = True
                    break

        # Marcar venda como concluída
        await db.execute("UPDATE tcg_sales SET status = 'sold' WHERE sale_id = ?", (sale_id,))

        await db.commit()

        # Notificar comprador
        rarity_emoji = {"Common": "⚪", "Uncommon": "🟢", "Rare": "🔵", "Legendary": "🟠"}
        seller_user = await bot.fetch_user(seller_id)

        embed = discord.Embed(
            title="✅ Compra Realizada!",
            description=f"Você comprou {rarity_emoji.get(card_rarity, '❓')} **{card_name}** por **{price_cg} CG**",
            color=0x00ff00
        )

        embed.add_field(
            name="💰 Transação",
            value=f"**Vendedor:** {seller_user.name if hasattr(seller_user, 'name') else 'Desconhecido'}\n**Seu novo saldo:** {new_buyer_credits} CG",
            inline=False
        )

        await ctx.send(embed=embed)

@bot.command(name="minhas_vendas")
async def minhas_vendas(ctx):
    """Ver suas cartas à venda"""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute('''
            SELECT sale_id, card_name, card_rarity, price_cg, created_at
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
    for sale_id, card_name, card_rarity, price_cg, created_at in sales:
        emoji = rarity_emoji.get(card_rarity, '❓')
        sales_text.append(f"**ID {sale_id}**: {emoji} **{card_name}** - {price_cg} CG")

    embed.add_field(
        name="🛒 Suas Listagens",
        value='\n'.join(sales_text) if sales_text else "Nenhuma carta à venda",
        inline=False
    )

    embed.set_footer(text="Use !cancelar_venda <ID> para remover uma listagem")

    await ctx.send(embed=embed)

@bot.command(name="cancelar_venda")
async def cancelar_venda(ctx, sale_id: int):
    """Cancelar uma venda e devolver a carta"""
    async with aiosqlite.connect(DB_PATH) as db:
        # Verificar se a venda existe e pertence ao usuário
        cursor = await db.execute('''
            SELECT card_name, card_rarity FROM tcg_sales
            WHERE sale_id = ? AND seller_id = ? AND status = 'available'
        ''', (sale_id, ctx.author.id))
        sale_data = await cursor.fetchone()

        if not sale_data:
            await ctx.send("❌ Venda não encontrada ou você não é o dono desta listagem.")
            return

        card_name, card_rarity = sale_data

        # Devolver carta ao jogador
        cursor = await db.execute('''
            SELECT collection_id FROM tcg_collection
            WHERE user_id = ? AND card_name = ?
        ''', (ctx.author.id, card_name))
        existing_card = await cursor.fetchone()

        if existing_card:
            await db.execute('''
                UPDATE tcg_collection SET quantity = quantity + 1
                WHERE collection_id = ?
            ''', (existing_card[0],))
        else:
            # Buscar dados da carta para re-adicionar
            card_found = False
            for card_id, card_data in TCG_CARDS_DATABASE.items():
                if card_data['name'] == card_name:
                    await db.execute('''
                        INSERT INTO tcg_collection (user_id, card_id, card_name, card_rarity, card_set, card_type, card_cost, card_power, card_hp, card_image_url, quantity)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
                    ''', (ctx.author.id, card_id, card_data['name'], card_data['rarity'], card_data['set'],
                          card_data['type'], card_data['cost'], card_data['power'], card_data['hp'], card_data.get('image_url', '')))
                    card_found = True
                    break

        # Remover venda
        await db.execute("DELETE FROM tcg_sales WHERE sale_id = ?", (sale_id,))

        await db.commit()

        rarity_emoji = {"Common": "⚪", "Uncommon": "🟢", "Rare": "🔵", "Legendary": "🟠"}

        await ctx.send(f"✅ Venda cancelada! {rarity_emoji.get(card_rarity, '❓')} **{card_name}** foi devolvida à sua coleção.")

# ==========================
# COMANDOS STAFF PARA MATERIAIS
# ==========================

@bot.command(name="addsucata")
@is_admin()
async def add_sucata(ctx, member: discord.Member, quantidade: int):
    if quantidade <= 0:
        await ctx.send("❌ Quantidade deve ser maior que zero.")
        return

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('''
            INSERT INTO materials (user_id, sucatas, cristal_foco, dedlanita)
            VALUES (?, ?, 0, 0)
            ON CONFLICT(user_id) DO UPDATE SET sucatas = sucatas + ?
        ''', (member.id, quantidade, quantidade))
        await db.commit()

        # Buscar total atual
        cursor = await db.execute("SELECT sucatas FROM materials WHERE user_id = ?", (member.id,))
        row = await cursor.fetchone()
        total = row[0] if row else 0

    await ctx.send(f"✅ Adicionados {quantidade}x Sucatas para {member.name}. Total: {total}")

@bot.command(name="addcristal")
@is_admin()
async def add_cristal(ctx, member: discord.Member, quantidade: int):
    if quantidade <= 0:
        await ctx.send("❌ Quantidade deve ser maior que zero.")
        return

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('''
            INSERT INTO materials (user_id, sucatas, cristal_foco, dedlanita)
            VALUES (?, 0, ?, 0)
            ON CONFLICT(user_id) DO UPDATE SET cristal_foco = cristal_foco + ?
        ''', (member.id, quantidade, quantidade))
        await db.commit()

        # Buscar total atual
        cursor = await db.execute("SELECT cristal_foco FROM materials WHERE user_id = ?", (member.id,))
        row = await cursor.fetchone()
        total = row[0] if row else 0

    await ctx.send(f"✅ Adicionados {quantidade}x Cristal de Foco para {member.name}. Total: {total}")

@bot.command(name="adddedlanita")
@is_admin()
async def add_dedlanita(ctx, member: discord.Member, quantidade: int):
    if quantidade <= 0:
        await ctx.send("❌ Quantidade deve ser maior que zero.")
        return

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('''
            INSERT INTO materials (user_id, sucatas, cristal_foco, dedlanita)
            VALUES (?, 0, 0, ?)
            ON CONFLICT(user_id) DO UPDATE SET dedlanita = dedlanita + ?
        ''', (member.id, quantidade, quantidade))
        await db.commit()

        # Buscar total atual
        cursor = await db.execute("SELECT dedlanita FROM materials WHERE user_id = ?", (member.id,))
        row = await cursor.fetchone()
        total = row[0] if row else 0

    await ctx.send(f"✅ Adicionados {quantidade}x Dedlanita para {member.name}. Total: {total}")

@bot.command(name="removersucata")
@is_admin()
async def remover_sucata(ctx, member: discord.Member, quantidade: int):
    if quantidade <= 0:
        await ctx.send("❌ Quantidade deve ser maior que zero.")
        return

    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT sucatas FROM materials WHERE user_id = ?", (member.id,))
        row = await cursor.fetchone()
        current_amount = row[0] if row else 0

        if current_amount < quantidade:
            await ctx.send(f"❌ {member.name} possui apenas {current_amount}x Sucatas.")
            return

        new_amount = max(0, current_amount - quantidade)
        await db.execute("UPDATE materials SET sucatas = ? WHERE user_id = ?", (new_amount, member.id))
        await db.commit()

    await ctx.send(f"✅ Removidos {quantidade}x Sucatas de {member.name}. Restante: {new_amount}")

@bot.command(name="removercristal")
@is_admin()
async def remover_cristal(ctx, member: discord.Member, quantidade: int):
    if quantidade <= 0:
        await ctx.send("❌ Quantidade deve ser maior que zero.")
        return

    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT cristal_foco FROM materials WHERE user_id = ?", (member.id,))
        row = await cursor.fetchone()
        current_amount = row[0] if row else 0

        if current_amount < quantidade:
            await ctx.send(f"❌ {member.name} possui apenas {current_amount}x Cristal de Foco.")
            return

        new_amount = max(0, current_amount - quantidade)
        await db.execute("UPDATE materials SET cristal_foco = ? WHERE user_id = ?", (new_amount, member.id))
        await db.commit()

    await ctx.send(f"✅ Removidos {quantidade}x Cristal de Foco de {member.name}. Restante: {new_amount}")

@bot.command(name="removerdedlanita")
@is_admin()
async def remover_dedlanita(ctx, member: discord.Member, quantidade: int):
    if quantidade <= 0:
        await ctx.send("❌ Quantidade deve ser maior que zero.")
        return

    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT dedlanita FROM materials WHERE user_id = ?", (member.id,))
        row = await cursor.fetchone()
        current_amount = row[0] if row else 0

        if current_amount < quantidade:
            await ctx.send(f"❌ {member.name} possui apenas {current_amount}x Dedlanita.")
            return

        new_amount = max(0, current_amount - quantidade)
        await db.execute("UPDATE materials SET dedlanita = ? WHERE user_id = ?", (new_amount, member.id))
        await db.commit()

    await ctx.send(f"✅ Removidos {quantidade}x Dedlanita de {member.name}. Restante: {new_amount}")

# ==========================
# RODAR BOT
# ==========================

import asyncio

async def main():
    try:
        await bot.start("MTM5Njk5MjE4MDI3ODc5MjM2NA.G11T_a.708ynhWgf9tu_bsk28zWMlUIpq8NcH1gFHZGsw")
    except Exception as e:
        print(f"Erro ao iniciar o bot: {e}")
        await asyncio.sleep(5)
        print("Tentando reconectar...")
        await main()

if __name__ == "__main__":
    asyncio.run(main())