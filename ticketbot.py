import os
import discord
from discord.ext import commands

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

STAFF_ROLE_ID = 1469639036217065502  # replace with your staff role ID
TICKET_CATEGORY_ID = None           # optional: replace with your ticket category ID
ticket_counter = 0

# ---------------- Main Panel ----------------
class MainPanelView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Create Ticket", style=discord.ButtonStyle.green)
    async def create_ticket_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message(
            "📋 Choose your ticket type:",
            view=TicketTypeView(),
            ephemeral=True
        )

# ---------------- Ticket Types ----------------
class TicketTypeView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=60)

    @discord.ui.button(label="PC Optimize", style=discord.ButtonStyle.green)
    async def pc_optimize(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.create_ticket(interaction, "pcoptimize")

    @discord.ui.button(label="Macro", style=discord.ButtonStyle.blurple)
    async def macro(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.create_ticket(interaction, "macro")

    @discord.ui.button(label="Nuker", style=discord.ButtonStyle.red)
    async def nuker(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.create_ticket(interaction, "nuker")

    @discord.ui.button(label="Cloner", style=discord.ButtonStyle.gray)
    async def cloner(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.create_ticket(interaction, "cloner")

    @discord.ui.button(label="Rockstar Acc", style=discord.ButtonStyle.green)
    async def rockstar(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.create_ticket(interaction, "rockstar")

    @discord.ui.button(label="Steam Acc", style=discord.ButtonStyle.blurple)
    async def steam(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.create_ticket(interaction, "steam")

    @discord.ui.button(label="Partnership", style=discord.ButtonStyle.gray)
    async def partnership(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.create_ticket(interaction, "partnership")

    async def create_ticket(self, interaction: discord.Interaction, ticket_type: str):
        global ticket_counter
        ticket_counter += 1

        guild = interaction.guild
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            interaction.user: discord.PermissionOverwrite(view_channel=True, send_messages=True),
            guild.get_role(STAFF_ROLE_ID): discord.PermissionOverwrite(view_channel=True, send_messages=True)
        }

        channel_name = f"ticket-{ticket_counter}-{interaction.user.name}-{ticket_type}".replace(" ", "-")
        category = guild.get_channel(TICKET_CATEGORY_ID) if TICKET_CATEGORY_ID else None
        ticket_channel = await guild.create_text_channel(channel_name, overwrites=overwrites, category=category)

        embed = discord.Embed(
            title="🎟️ Holy Leaks Ticket",
            description=f"Ticket #{ticket_counter} created by {interaction.user.mention}\nType: **{ticket_type.capitalize()}**",
            color=discord.Color.purple()
        )
        embed.set_image(url="https://cdn.discordapp.com/attachments/1486529588761858089/1490351978218524713/holy_leaks_no_bg.png")

        await ticket_channel.send(embed=embed, view=ManageTicketView())
        await interaction.response.send_message(f"✅ Ticket #{ticket_counter} created: {ticket_channel.mention}", ephemeral=True)

# ---------------- Ticket Management ----------------
class ManageTicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Claim Ticket", style=discord.ButtonStyle.green)
    async def claim_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        staff = interaction.user
        if STAFF_ROLE_ID not in [role.id for role in staff.roles]:
            await interaction.response.send_message("You must be staff to claim tickets.", ephemeral=True)
            return

        new_name = f"{interaction.channel.name}-claimed-by-{staff.name}".replace(" ", "-")
        await interaction.channel.edit(name=new_name)
        await interaction.response.send_message(f"🎯 Ticket claimed by {staff.mention}", ephemeral=False)

    @discord.ui.button(label="Close Ticket", style=discord.ButtonStyle.red)
    async def close_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        staff = interaction.user
        if STAFF_ROLE_ID not in [role.id for role in staff.roles]:
            await interaction.response.send_message("You must be staff to close tickets.", ephemeral=True)
            return

        await interaction.response.send_message(
            "⚠️ Are you sure you want to close this ticket?",
            view=ConfirmCloseView(),
            ephemeral=True
        )

class ConfirmCloseView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=30)

    @discord.ui.button(label="Yes, Close", style=discord.ButtonStyle.red)
    async def confirm(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.channel.delete()

    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.gray)
    async def cancel(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("❌ Close cancelled.", ephemeral=True)

# ---------------- Startup ----------------
@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")
    channel = bot.get_channel(1469659646334865561)  # replace with panel channel ID
    embed = discord.Embed(
        title="💎 Holy Leaks Ticket",
        description="Create Ticket → To Create Ticket",
        color=discord.Color.purple()
    )
    embed.set_image(url="https://cdn.discordapp.com/attachments/1486529588761858089/1490351978218524713/holy_leaks_no_bg.png")
    await channel.send(embed=embed, view=MainPanelView())

# ✅ Secure token loading
bot.run(os.getenv("DISCORD_TOKEN"))
