# (C) 2025 Hexa Vibes. Licensed under the MIT License.

from os import getenv

import discord
from discord import app_commands
from discord.ext import commands

from logger import Logger

log = Logger("TICKETS")

TICKET_CHANNELID = int(getenv("TICKET_CHANNELID"))
MOD_ROLEID = int(getenv("MOD_ROLEID"))

class TicketControls(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Claim",
        style=discord.ButtonStyle.primary,
        custom_id="tickets:claim:v1",
    )
    async def claim_ticket(self, interaction, button):
        if not any(
            role.id == MOD_ROLEID for role in interaction.user.roles
        ):
            await interaction.response.send_message(
                    ":x: Only moderators can claim tickets",
                    ephemeral=True
            )
            return
        if "-" in interaction.channel.name:
            await interaction.response.send_message(f":x: Another moderator has already claimed this ticket.", ephemeral=True)
            return

        await interaction.channel.edit(name=f"{interaction.user.display_name}-{interaction.channel.name}")
        await interaction.response.send_message(f"{interaction.user.mention} will be handling this ticket now.")

    @discord.ui.button(
        label="Close/Reopen",
        style=discord.ButtonStyle.secondary,
        custom_id="tickets:close:v1",
    )
    async def close_ticket(self, interaction, button):
        if interaction.channel.archived == True:
            return
        if interaction.channel.locked == True:
            await interaction.channel.edit(locked=False)
            await interaction.response.send_message(
                "This ticket has been reopened."
            )
        else:
            await interaction.channel.edit(locked=True)
            await interaction.response.send_message(
                "This ticket has been closed."
            )

    @discord.ui.button(
        label="Archive",
        style=discord.ButtonStyle.danger,
        custom_id="tickets:archive:v1",
    )
    async def archive_ticket(self, interaction, button):
        if not any(
            role.id == MOD_ROLEID for role in interaction.user.roles
        ):
            await interaction.response.send_message(
                    ":x: Only moderators can archive tickets",
                    ephemeral=True
            )
            return

        await interaction.response.send_message(
            "This ticket will be archived now."
        )
        await interaction.channel.edit(locked=True,archived=True)

class TicketButtonView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
           label="Create Ticket",
           style=discord.ButtonStyle.primary,
           custom_id="tickets:create:v1",
    )
    # TODO log
    async def create_ticket(self, interaction: discord.Interaction, button):
        thread = await interaction.channel.create_thread(
                name=interaction.user.display_name.replace("-","_"), # TODO: add counter or so
                type=discord.ChannelType.private_thread,
                invitable=False,
                reason="Create ticket",
        )
        
        await thread.add_user(interaction.user)
        await thread.send(content="Please explain your issue here. A moderator will be with you as soon as possible.", view=TicketControls())
        
        await interaction.response.send_message(
                f"You can find your ticket here: {thread.mention}.",
                ephemeral=True,
        )

class Tickets(commands.Cog):
    def __init__(self, bot):
        if TICKET_CHANNELID == "":
            log.warn("TICKET_CHANNELID not set - exiting")
        self.bot = bot

    @app_commands.command(
        name="admin_ticket_message_create",
        description="Send the Message for ticket creation",
    )
    async def admin_ticket_message_create(
        self,
        interaction: discord.Interaction
    ):
        try:
            await interaction.channel.send(
                content="Create a ticket with the moderation team, by clicking the button below",
                view=TicketButtonView()
            )
            await interaction.response.send_message(
                "Button and stuff created :white_check_mark:",
                ephemeral=True,
            )

        except Exception as e:
            log.error(e)


async def setup(bot: commands.Bot):
    await bot.add_cog(Tickets(bot))
