import discord
import dotenv
import os
import json
from datetime import datetime, timezone
from services import bmkg_servc

TOKEN = os.getenv("BOT_TOKEN")
if TOKEN is None:
    raise RuntimeError("BOT_TOKEN envorionment variable is missing")

dotenv.load_dotenv()
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
client = discord.Client(intents=intents)
tree = discord.app_commands.CommandTree(client)

@tree.command(name="ping", description="Ping, Pong!")
async def ping(interaction: discord.Interaction):
    await interaction.response.send_message("Pong!")

# Status Command
@tree.command(name="status", description="Check the status for API that used, Discord Gateaway status, and other information.")
async def status(interaction: discord.Interaction):
    embed = build_status_embed(client)
    await interaction.response.send_message(embed=embed)

def build_status_embed(client) -> discord.Embed:
    gateway_status = "Connected" if client.is_ready() else "Not Ready"

    latency = (f"{round(client.latency * 1000)} ms"
    if client.is_ready()
    else "N/A"
    )
    embed = discord.Embed(
        title="Services Status"
    )
    embed.add_field(name="Discord Gateway", value=gateway_status, inline=True)
    embed.add_field(name="Latency", value=latency, inline=True)
    embed.add_field(name="BMKG API HTTP Status", value=bmkg_servc.api_http_code, inline=False)
    embed.add_field(name="BMKG Earthquake Data Status", value=bmkg_servc.get_cache_status(), inline=False)
    return embed

# Earthquake Check Command
@tree.command(name="quake", description="Get the latest earthquake")
async def quake(interaction: discord.Interaction):
    data = await bmkg_servc.get_latest_quake()
    gempa = data["Infogempa"]["gempa"]
    embed = build_quake_embed(gempa)
    await interaction.response.send_message(embed=embed)

def build_quake_embed(gempa: dict) -> discord.Embed:
    magnitude = float(gempa["Magnitude"])
    coordinate = gempa["Coordinates"]
    dt = datetime.fromisoformat(gempa["DateTime"])
    utc_text = dt.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    lcltime = discord.utils.format_dt(dt, style="F") 
    embed = discord.Embed(
        title="🌎 Latest Earthquake",
        color=discord.Colour(0x1E88E5),
    )
    embed.add_field(name="Magnitude", value=f"{magnitude} M", inline=True)
    embed.add_field(name="Depth", value=gempa["Kedalaman"], inline=True)
    embed.add_field(name="Location", value=f"Google Maps: [:link: Link](https://maps.google.com/?q={coordinate})", inline=False)
    embed.add_field(name="Coordinates", value=gempa["Coordinates"], inline=False)
    embed.add_field(name="Time (UTC)", value=utc_text, inline=True)
    embed.add_field(name="Time (Local)", value=lcltime, inline=True)
    embed.set_image(url=f"https://static.bmkg.go.id/{gempa['Shakemap']}")
    embed.set_footer(text="Source: Badan Meteorologi, Klimatologi, dan Geofisika Indonesia")
    return embed

@client.event
async def on_ready():
    await tree.sync()
    if client.user is None:
        return
    print(f'Logged in as {client.user.name} - {client.user.id}')
    print('------')

@client.event
async def on_message(message):
    if message.author == client.user:
        return

    if message.content.startswith('$hello'):
        await message.channel.send('Hello!')    

@client.event
async def on_member_join(member):
    channel = member.guild.get_channel(1568481899956146196)
    embed = build_welcome_embed(member)
# channel.send command are will be depracated soon after embed system done
    await channel.send(content=f"Welcome, {member.mention}!", embed=embed)

def build_welcome_embed(member) -> discord.Embed:
    embed = discord.Embed(
        colour=discord.Color(0x89CFF0),
        title=f"Welcome To Our Server, {member.name}!"
    )
    embed.add_field(name="", value="", inline=True)
    embed.set_thumbnail(url=member.display_avatar.url)
    return embed


client.run(TOKEN)