# (C) 2025 Hexa Vibes. Licensed under the MIT License.

from os import getenv

import discord
from discord import app_commands
from discord.ext import commands

from logger import Logger

log = Logger("TICKETS")

MESSAGE_TEXT = """
Create a ticket with the moderation team, by clicking the button below
"""

TICKET_CHANNELID = int(getenv("TICKET_CHANNELID"))

class TicketControls(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Close",
        style=discord.ButtonStyle.secondary,
        custom_id="tickets:close:v1",
    )
    async def close_ticket(self, interaction, button):
        await interaction.response.send_message(
            f"Closed {interaction.channel.name}.", ephemeral=True
        )

    @discord.ui.button(
        label="Delete",
        style=discord.ButtonStyle.danger,
        custom_id="tickets:delete:v1",
    )
    async def delete_ticket(self, interaction, button):
        await interaction.response.send_message(
            "Deleting this ticket…", ephemeral=True
        )

class TicketButtonView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)


class TicketButton(discord.ui.Button):
    def __init__(self, callback_func):
        super().__init__(
            label="Create ticket",
            style=discord.ButtonStyle.primary
        )
        self.callback_func = callback_func

    async def callback(self, interaction: discord.Interaction):
        log.info(f"{interaction.user.id} created a ticket")
        await self.callback_func(interaction)


class Tickets(commands.Cog):
    def __init__(self, bot):
        if TICKET_CHANNELID == "":
            log.warn("TICKET_CHANNELID not set - exiting")
        self.bot = bot

    async def __create_button_view(self):
        button = TicketButton(self.__create_ticket_thread)
        buttonview = TicketButtonView()

        buttonview.add_item(button)

        return buttonview

    async def __create_ticket_thread(self, interaction: discord.Interaction):
        parent = interaction.channel

        thread = await parent.create_thread(
                name=f"{interaction.user.display_name}", # TODO: add counter or so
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

    @app_commands.command(
        name="admin_ticket_message_create",
        description="Send the Message for ticket creation",
    )
    async def admin_ticket_message_create(
        self,
        interaction: discord.Interaction
    ):
        buttonview = await self.__create_button_view()

        try:
            await interaction.channel.send(
                content=MESSAGE_TEXT,
                view=buttonview
            )
            await interaction.response.send_message(
                "Button and stuff created :white_check_mark:",
                ephemeral=True,
            )

        except Exception as e:
            log.error(e)


async def setup(bot: commands.Bot):
    await bot.add_cog(Tickets(bot))
