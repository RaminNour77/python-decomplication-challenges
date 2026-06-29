# Decompiled with PyLingual (https://pylingual.io)
# Internal filename: bot.py
# Bytecode version: 3.12.0rc2 (3531)
# Source timestamp: 1970-01-01 00:00:00 UTC (0)

from discord.ext import commands
import discord
from discord import app_commands
import threading
import json
from keyauth import api
from boosting import boostbot
from boosting import clear
from auto import *
from auto import gen_key
import hashlib
import sys
from colorama import Fore
from datetime import datetime
import ctypes
import platform
if platform.system() == 'Windows':
    ctypes.windll.kernel32.SetConsoleTitleW('Boost Bot')
config = json.load(open('config.json', encoding='utf-8'))
token = config['Bot_Token']
bot_activity = config['ACTIVITY']
activity = discord.Activity(type=discord.ActivityType.playing, name=bot_activity)
bot = commands.Bot(command_prefix='>', intents=discord.Intents.all(), activity=activity)

def getchecksum():
    md5_hash = hashlib.md5()
    file = open(''.join(sys.argv), 'rb')
    md5_hash.update(file.read())
    digest = md5_hash.hexdigest()
    return digest
keyauthapp = api(name='Boost Bot', ownerid='Icms9fyOGO', secret='b690a1fdb07e6e8cb89c343340c9516b2c8df493f94334d8d408b37a3148357c', version='1.0', hash_to_check=getchecksum())

def answer():
    key = config['Lisence-Key']
    keyauthapp.license(key)

def print_banner():
    subs = keyauthapp.user_data.subscriptions
    for i in range(len(subs)):
        timeleft = subs[i]['timeleft']
    if timeleft > 5259487:
        expiry = Fore.GREEN + 'NEVER'
    else:
        expiry = Fore.RED + datetime.utcfromtimestamp(int(keyauthapp.user_data.expires)).strftime('%Y-%m-%d')
    banner = f'\n    \n    ██╗  ██╗██╗   ██╗███████╗████████╗██╗     ███████╗██████╗     ██████╗  ██████╗ ████████╗\n    ██║  ██║██║   ██║██╔════╝╚══██╔══╝██║     ██╔════╝██╔══██╗    ██╔══██╗██╔═══██╗╚══██╔══╝\n    ███████║██║   ██║███████╗   ██║   ██║     █████╗  ██████╔╝    ██████╔╝██║   ██║   ██║   \n    ██╔══██║██║   ██║╚════██║   ██║   ██║     ██╔══╝  ██╔══██╗    ██╔══██╗██║   ██║   ██║   \n    ██║  ██║╚██████╔╝███████║   ██║   ███████╗███████╗██║  ██║    ██████╔╝╚██████╔╝   ██║   \n    ╚═╝  ╚═╝ ╚═════╝ ╚══════╝   ╚═╝   ╚══════╝╚══════╝╚═╝  ╚═╝    ╚═════╝  ╚═════╝    ╚═╝                                                                                                                                                                    \n    {Fore.WHITE}License Expiry: {expiry}{Fore.RESET}\n    '
    print(banner)

@bot.event
async def on_ready():
    print(f'{bot.user} is online!')
    clear()
    print_banner()
    try:
        synced = await bot.tree.sync()
    except Exception as e:
        print(f'Failed to sync commands: {e}')
        return

@bot.tree.command(name='check_key')
@app_commands.describe(key='Check if a key is valid')
async def check_key(interaction: discord.Interaction, key: str):
    file = open('keys.txt', 'r').readlines()
    for line in file:
        if key in line:
            key, quantity, month = line.split(':')
            embed = discord.Embed(title='Valid Key', description=f'> **Number of Boosts:** {quantity} \n> **Boost Duration:** {int(month)} Month(s)\n> **Status:** Unused', colour=767798)
            await interaction.response.send_message(embed=embed)
            return
    else:
        embed = discord.Embed(title='Failed', description='Key not found', colour=13701136)
        await interaction.response.send_message(embed=embed)

@bot.tree.command(name='redeem')
@app_commands.describe(key='Redeem a key')
async def redeem(interaction: discord.Interaction, key: str):
    server_id = interaction.guild.id
    if threading.active_count() > 4:
        embed = discord.Embed(title='**ERROR**', description='Cannot redeem key because another process is already running!\nPlease try again in a few minutes.', colour=13701136)
        await interaction.response.send_message(embed=embed)
        return
    else:
        with open('keys.txt', 'r+') as file:
            lines = file.readlines()
            file.seek(0)
            key_found = False
            for line in lines:
                atempt, quantity, month = line.split(':')
                if key != atempt:
                    file.write(line)
                    continue
                if int(quantity) % 2 != 0:
                    embed = discord.Embed(title='**ERROR**', description='Boosts must be an even number', colour=13701136)
                    await interaction.response.send_message(embed=embed)
                    return
                elif int(month) != 1 and int(month) != 3:
                    embed = discord.Embed(title='**ERROR**', description='Months must be 1 or 3', colour=13701136)
                    await interaction.response.send_message(embed=embed)
                    return
                else:
                    with open('input/1m_tokens.txt', 'r') as f:
                        if int(month) == 1 and len(f.readlines()) < int(quantity) / 2:
                            embed = discord.Embed(description='Not enough 1 month tokens to complete order.', colour=13701136)
                            embed.set_author(name='**ERROR**')
                            await interaction.response.send_message(embed=embed)
                            return
                    with open('input/3m_tokens.txt', 'r') as f:
                        if int(month) == 3 and len(f.readlines()) < int(quantity) / 2:
                            embed = discord.Embed(description='Not enough 3 month tokens to complete order.', colour=13701136)
                            embed.set_author(name='**ERROR**')
                            await interaction.response.send_message(embed=embed)
                            return
                    savequanity = int(quantity)
                    savemonth = int(month)
                    key_found = True
            else:
                file.truncate()
        if key_found:
            threading.Thread(target=boostbot, args=(savequanity, savemonth, server_id)).start()
            embed = discord.Embed(title='Key has been redeemed', description=f'> **Number of Boosts:** {savequanity} \n> **Boost Duration:** {int(savemonth)} Month(s)', colour=767798)
            await interaction.response.send_message(embed=embed)
        else:
            embed = discord.Embed(title='Failed', description='Key not found', colour=13701136)
            await interaction.response.send_message(embed=embed)

@bot.tree.command(name='genkey')
@app_commands.describe(boosts='How many boosts')
@app_commands.describe(month='How many months')
async def generate_key(interaction: discord.Interaction, boosts: int, month: int):
    if str(interaction.user.id) not in str(config['OWNERS']):
        embed = discord.Embed(title='**ERROR**', description='You do not have enough permissions to use this command.', colour=13701136)
        await interaction.response.send_message(embed=embed)
        return
    elif int(boosts) % 2 != 0:
        embed = discord.Embed(title='**ERROR**', description='Boosts must be an even number', colour=13701136)
        await interaction.response.send_message(embed=embed)
        return
    elif int(month) != 1 and int(month) != 3:
        embed = discord.Embed(title='**ERROR**', description='Months must be 1 or 3', colour=13701136)
        await interaction.response.send_message(embed=embed)
    else:
        file = open('keys.txt', 'a')
        key = gen_key()
        file.write(f'{key}:{boosts}:{month}\n')
        file.close()
        await interaction.response.send_message(f'{key}', ephemeral=True)

@bot.tree.command(name='boost')
@app_commands.describe(boosts='How many boosts')
@app_commands.describe(month='How many months')
@app_commands.describe(serverid='Server ID')
async def boost(interaction: discord.Interaction, boosts: int, month: int, serverid: str):
    if str(interaction.user.id) not in str(config['OWNERS']):
        embed = discord.Embed(title='**ERROR**', description='You do not have enough permissions to use this command.', colour=13701136)
        await interaction.response.send_message(embed=embed)
        return
    elif threading.active_count() > 4:
        embed = discord.Embed(title='**ERROR**', description='Cannot boost server because another process is already running!\nPlease try again in a few minutes.', colour=13701136)
        await interaction.response.send_message(embed=embed)
        return
    elif boosts % 2 != 0:
        embed = discord.Embed(title='**ERROR**', description='Boosts must be an even number', colour=13701136)
        await interaction.response.send_message(embed=embed)
        return
    elif month != 1 and month != 3:
        embed = discord.Embed(title='**ERROR**', description='Months must be 1 or 3', colour=13701136)
        await interaction.response.send_message(embed=embed)
    else:
        with open('input/1m_tokens.txt', 'r') as f:
            if month == 1 and len(f.readlines()) < boosts / 2:
                embed = discord.Embed(description='Not enough 1 month tokens to complete order.', colour=13701136)
                embed.set_author(name='**ERROR**')
                await interaction.response.send_message(embed=embed)
                return
        with open('input/3m_tokens.txt', 'r') as f:
            if month == 3 and len(f.readlines()) < boosts / 2:
                embed = discord.Embed(description='Not enough 3 month tokens to complete order.', colour=13701136)
                embed.set_author(name='**ERROR**')
                await interaction.response.send_message(embed=embed)
                return
        threading.Thread(target=boostbot, args=(boosts, month, serverid)).start()
        embed = discord.Embed(title='Boosting Server', description=f'> **Number of Boosts:** {boosts} \n> **Boost Duration:** {int(month)} Month(s)\n> **Server ID:** {serverid}', colour=767798)
        await interaction.response.send_message(embed=embed)

@bot.tree.command(name='invite')
async def invite(interaction: discord.Interaction):
    await interaction.response.send_message(config['INVITE_LINK'])

@bot.tree.command(name='leaveall')
async def leaveall(Interaction: discord.Interaction):
    if threading.active_count() > 4:
        embed = discord.Embed(title='**ERROR**', description='Cannot leave servers because another process is already running!\nPlease try again in a few minutes.', colour=13701136)
        await Interaction.response.send_message(embed=embed)
        return
    else:
        server_id = Interaction.guild.id
        if str(Interaction.user.id) not in str(config['OWNERS']):
            embed = discord.Embed(title='**ERROR**', description='You do not have enough permissions to use this command.', colour=13701136)
            await Interaction.response.send_message(embed=embed)
            return
        else:
            embed = discord.Embed(title='Success', description='Starting to leave all servers.', colour=767798)
            await Interaction.response.send_message(embed=embed)
            for guild in bot.guilds:
                if guild.id != server_id:
                    await guild.leave()
                    print(f'Left {guild.name}')

@bot.tree.command(name='leave')
@app_commands.describe(server='Server ID')
async def redeem(interaction: discord.Interaction, server: str):
    if str(interaction.user.id) not in str(config['OWNERS']):
        embed = discord.Embed(title='**ERROR**', description='You do not have enough permissions to use this command.', colour=13701136)
        await interaction.response.send_message(embed=embed)
        return
    else:
        for guild in bot.guilds:
            if int(guild.id) == int(server):
                await guild.leave()
                embed = discord.Embed(title='Success', description=f'Left server {guild.name}', colour=767798)
                await interaction.response.send_message(embed=embed)
                return
        else:
            embed = discord.Embed(title='**ERROR**', description='Server not found', colour=13701136)
            await interaction.response.send_message(embed=embed)

@bot.tree.command(name='stock')
async def stock(Interaction: discord.Interaction):
    with open('input/1m_tokens.txt', 'r') as f:
        one_month = len(f.readlines())
    with open('input/3m_tokens.txt', 'r') as f:
        three_month = len(f.readlines())
    embed = discord.Embed(description=f'3 Month Stock:\n📦 Tokens: {three_month}\n💎 Boosts: {three_month * 2}\n\n1 Month Stock:\n📦 Tokens: {one_month}\n💎 Boosts: {one_month * 2}', colour=9842630)
    embed.set_author(name='Boost Bot Stock')
    await Interaction.response.send_message(embed=embed)

@bot.tree.command(name='delkey')
@app_commands.describe(key='Key to delete')
async def delkey(interaction: discord.Interaction, key: str):
    if str(interaction.user.id) not in str(config['OWNERS']):
        embed = discord.Embed(title='**ERROR**', description='You do not have enough permissions to use this command.', colour=13701136)
        await interaction.response.send_message(embed=embed)
    else:
        with open('keys.txt', 'r+') as file:
            lines = file.readlines()
            file.seek(0)
            for line in lines:
                atempt, quantity, month = line.split(':')
                if key == atempt:
                    key_found = True
                else:
                    file.write(line)
            file.truncate()
        if key_found:
            embed = discord.Embed(title='Success', description='Key has been deleted', colour=767798)
        else:
            embed = discord.Embed(title='Failed', description='Key not found', colour=13701136)
        await interaction.response.send_message(embed=embed)

@bot.tree.command(name='restock')
@app_commands.describe(month='Number of months (1/3).')
@app_commands.describe(tokens='Tokens:')
async def restock(interaction: discord.Interaction, month: int, tokens: discord.Attachment):
    if str(interaction.user.id) not in str(config['OWNERS']):
        embed = discord.Embed(title='**ERROR**', description='You do not have enough permissions to use this command.', colour=13701136)
        await interaction.response.send_message(embed=embed)
        return
    else:
        if month != 1:
            if month != 3:
                embed = discord.Embed(title='**ERROR**', description='Months must be 1 or 3', colour=13701136)
                await interaction.response.send_message(embed=embed)
                return
        if month == 1:
            filename = 'input/1m_tokens.txt'
        elif month == 3:
            filename = 'input/3m_tokens.txt'
        content = await tokens.read()
        stuff = content.decode().split('\r\n')
        with open(filename, 'a') as file:
            for i in range(len(stuff)):
                file.write(stuff[i] + '\n')
        embed = discord.Embed(title='Boost Bot', description='Restocked successfully', colour=767798)
        await interaction.response.send_message(embed=embed)

@bot.tree.command(name='addowner')
@app_commands.describe(member='Member who has add to be added as an owner.')
async def addowner(interaction: discord.Interaction, member: discord.Member):
    if str(interaction.user.id) not in str(config['OWNERS']):
        embed = discord.Embed(title='**ERROR**', description='You do not have enough permissions to use this command.', colour=13701136)
        await interaction.response.send_message(embed=embed)
        return
    elif str(member.id) in str(config['OWNERS']):
        embed = discord.Embed(title='**ERROR**', description='Member is already an owner.', colour=13701136)
        await interaction.response.send_message(embed=embed)
        return
    else:
        config['OWNERS'].append(str(member.id))
        with open('config.json', 'w') as f:
            json.dump(config, f, indent=4)
        embed = discord.Embed(title='Success', description=f'Added {member.mention} to owners', colour=767798)
        await interaction.response.send_message(embed=embed)

@bot.tree.command(name='delowner')
@app_commands.describe(member='Member you want to remove as an owner.')
async def delowner(interaction: discord.Interaction, member: discord.Member):
    if str(interaction.user.id) not in str(config['OWNERS']):
        embed = discord.Embed(title='**ERROR**', description='You do not have enough permissions to use this command.', colour=13701136)
        await interaction.response.send_message(embed=embed)
        return
    elif str(member.id) not in str(config['OWNERS']):
        embed = discord.Embed(title='**ERROR**', description='Member is not an owner.', colour=13701136)
        await interaction.response.send_message(embed=embed)
        return
    else:
        config['OWNERS'].remove(str(member.id))
        with open('config.json', 'w') as f:
            json.dump(config, f, indent=4)
        embed = discord.Embed(title='Success', description=f'Removed {member.mention} from owners', colour=767798)
        await interaction.response.send_message(embed=embed)

@bot.tree.command(name='owners')
async def owners(interaction: discord.Interaction):
    if str(interaction.user.id) not in str(config['OWNERS']):
        embed = discord.Embed(title='**ERROR**', description='You do not have enough permissions to use this command.', colour=13701136)
        await interaction.response.send_message(embed=embed)
    else:
        names = [bot.get_user(int(id)) for id in config['OWNERS']]
        names = ', '.join([str(name) for name in names])
        embed = discord.Embed(title='Owners:', description=f'{names}', colour=767798)
        await interaction.response.send_message(embed=embed)
answer()
keep_alive()
bot.run(config['Bot_Token'])