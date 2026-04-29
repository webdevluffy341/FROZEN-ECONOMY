import discord
from discord.ext import commands
import json
import random
import os

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

DATA_FILE = "economy.json"

# Load or create database
def load_data():
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w") as f:
            json.dump({}, f)
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

def get_user(data, user_id):
    user_id = str(user_id)
    if user_id not in data:
        data[user_id] = {"wallet": 0, "bank": 0}
    return data[user_id]

# Bot ready
@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")

# Balance
@bot.command()
async def balance(ctx):
    data = load_data()
    user = get_user(data, ctx.author.id)
    await ctx.send(f"💰 Wallet: {user['wallet']} | 🏦 Bank: {user['bank']}")

# Daily reward
@bot.command()
async def daily(ctx):
    data = load_data()
    user = get_user(data, ctx.author.id)

    reward = random.randint(100, 500)
    user["wallet"] += reward

    save_data(data)
    await ctx.send(f"🎁 You got {reward} coins!")

# Deposit
@bot.command()
async def deposit(ctx, amount: int):
    data = load_data()
    user = get_user(data, ctx.author.id)

    if amount > user["wallet"]:
        return await ctx.send("❌ Not enough money!")

    user["wallet"] -= amount
    user["bank"] += amount

    save_data(data)
    await ctx.send(f"🏦 Deposited {amount}")

# Withdraw
@bot.command()
async def withdraw(ctx, amount: int):
    data = load_data()
    user = get_user(data, ctx.author.id)

    if amount > user["bank"]:
        return await ctx.send("❌ Not enough in bank!")

    user["bank"] -= amount
    user["wallet"] += amount

    save_data(data)
    await ctx.send(f"💸 Withdrew {amount}")

# Coinflip gamble
@bot.command()
async def coinflip(ctx, amount: int, choice: str):
    data = load_data()
    user = get_user(data, ctx.author.id)

    if amount > user["wallet"]:
        return await ctx.send("❌ Not enough money!")

    result = random.choice(["heads", "tails"])

    if choice.lower() == result:
        user["wallet"] += amount
        msg = f"🎉 You won! It was {result}"
    else:
        user["wallet"] -= amount
        msg = f"💀 You lost! It was {result}"

    save_data(data)
    await ctx.send(msg)

# Leaderboard
@bot.command()
async def leaderboard(ctx):
    data = load_data()

    top = sorted(data.items(), key=lambda x: x[1]["wallet"] + x[1]["bank"], reverse=True)

    msg = "🏆 Leaderboard:\n"
    for i, (user_id, bal) in enumerate(top[:10]):
        total = bal["wallet"] + bal["bank"]
        msg += f"{i+1}. <@{user_id}> - {total}\n"

    await ctx.send(msg)

# Run bot
bot.run("MTQ5OTAwNzkxMzc1NzUxMTczMQ.GrHseJ.vvPwAJwd-R49lG7DwyqietDabaWvrzF1e3T1TA")
