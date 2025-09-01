
# TCG Cards Database - Star Wars Unlimited
# Banco de dados separado para definições de cartões sem links de imagem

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
        "description": "Epic Action: Deal 8 damage to a unit.\nDeploy: Deal 1 damage to an enemy unit.\n\n\"Good. Use your aggressive feelings, boy. Let the hate flow through you.\""
    }
}

# Funções para acessar as cartas
def get_card_by_id(card_id):
    """Buscar carta por ID"""
    return TCG_CARDS_DATABASE.get(card_id, None)

def get_cards_by_rarity(rarity):
    """Buscar cartas por raridade"""
    return [card_data for card_data in TCG_CARDS_DATABASE.values() if card_data["rarity"] == rarity]

def get_all_cards():
    """Buscar todas as cartas"""
    return list(TCG_CARDS_DATABASE.values())

def get_all_card_ids():
    """Buscar todos os IDs de cartas"""
    return list(TCG_CARDS_DATABASE.keys())

# Probabilidades de drop por raridade
BOOSTER_DROP_RATES = {
    "Common": 0.60,      # 60% de chance
    "Uncommon": 0.30,    # 30% de chance
    "Rare": 0.09,        # 09% de chance
    "Legendary": 0.01    # 1% de chance
}

# Configurações do sistema
BOOSTER_PRICE = 450  # CG por booster
CARDS_PER_BOOSTER = 5  # Número de cartas por booster
