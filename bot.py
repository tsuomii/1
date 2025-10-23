import discord
from discord.ext import commands
from discord import app_commands
import os
from dotenv import load_dotenv
from datetime import datetime
import json

load_dotenv()

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guilds = True

bot = commands.Bot(command_prefix=';', intents=intents, help_command=None)

CONFESSION_COLOR = 0xECDBDA
CONFESSION_CHANNEL_ID = None
MODLOG_CHANNEL_ID = None

sticky_messages = {}
booster_data = {}
confession_count = 0

def load_config():
    global CONFESSION_CHANNEL_ID, MODLOG_CHANNEL_ID
    if os.path.exists('config.json'):
        with open('config.json', 'r') as f:
            config = json.load(f)
            CONFESSION_CHANNEL_ID = config.get('confession_channel_id')
            MODLOG_CHANNEL_ID = config.get('modlog_channel_id')

def save_config():
    config = {
        'confession_channel_id': CONFESSION_CHANNEL_ID,
        'modlog_channel_id': MODLOG_CHANNEL_ID
    }
    with open('config.json', 'w') as f:
        json.dump(config, f, indent=4)

def load_sticky_messages():
    global sticky_messages
    if os.path.exists('sticky_messages.json'):
        with open('sticky_messages.json', 'r') as f:
            sticky_messages = json.load(f)

def save_sticky_messages():
    with open('sticky_messages.json', 'w') as f:
        json.dump(sticky_messages, f, indent=4)

def load_booster_data():
    global booster_data
    if os.path.exists('booster_data.json'):
        with open('booster_data.json', 'r') as f:
            booster_data = json.load(f)

def save_booster_data():
    with open('booster_data.json', 'w') as f:
        json.dump(booster_data, f, indent=4)

def load_confession_count():
    global confession_count
    if os.path.exists('confession_count.json'):
        with open('confession_count.json', 'r') as f:
            data = json.load(f)
            confession_count = data.get('count', 0)

def save_confession_count():
    with open('confession_count.json', 'w') as f:
        json.dump({'count': confession_count}, f, indent=4)

@bot.event
async def on_ready():
    load_config()
    load_sticky_messages()
    load_booster_data()
    load_confession_count()
    print(f'{bot.user} has connected to Discord!')
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} command(s)")
    except Exception as e:
        print(f"Failed to sync commands: {e}")

@bot.command(name='confess')
async def confess(ctx, *, message: str):
    global confession_count
    
    if CONFESSION_CHANNEL_ID is None:
        await ctx.send("Confession channel is not set up. Please configure it first.", delete_after=5)
        await ctx.message.delete()
        return
    
    confession_channel = bot.get_channel(CONFESSION_CHANNEL_ID)
    if confession_channel is None:
        await ctx.send("Confession channel not found!", delete_after=5)
        await ctx.message.delete()
        return
    
    confession_count += 1
    save_confession_count()
    
    embed_description = f"_ _\n<:000005_:1428940559564935274>  ✿   ﹒   <a:1_thegarden:1428200039364427776>   **new confession**　!*!*\n\n{message}"
    
    embed = discord.Embed(
        description=embed_description,
        color=CONFESSION_COLOR
    )
    embed.set_thumbnail(url="https://cdn.discordapp.com/attachments/1426609694491017386/1430643801546035272/1428186966096347186.webp?ex=68fa865e&is=68f934de&hm=dbddc70f2ecb44d50b8387adda2442144b2afb34555a95133e44e5badbd8e047&")
    
    await confession_channel.send(embed=embed)
    
    if MODLOG_CHANNEL_ID:
        modlog_channel = bot.get_channel(MODLOG_CHANNEL_ID)
        if modlog_channel:
            log_embed = discord.Embed(
                title="Confession Logged",
                description=f"**Confession #:** {confession_count}\n**User:** {ctx.author.mention} ({ctx.author.id})\n**Message:** {message}",
                color=discord.Color.blue(),
                timestamp=datetime.utcnow()
            )
            await modlog_channel.send(embed=log_embed)
    
    await ctx.message.delete()

@bot.group(name='br', invoke_without_command=True)
async def booster_role(ctx):
    await ctx.send("Use `;br name <name>`, `;br color <hex>`, or `;br image <url>`")

@booster_role.command(name='name')
async def br_name(ctx, *, role_name: str):
    if not ctx.author.premium_since:
        await ctx.send("You need to be a server booster to use this command!")
        return
    
    user_id = str(ctx.author.id)
    if user_id not in booster_data:
        booster_data[user_id] = {}
    
    existing_role_id = booster_data[user_id].get('role_id')
    
    if existing_role_id:
        role = ctx.guild.get_role(existing_role_id)
        if role:
            await role.edit(name=role_name)
            await ctx.send(f"Your booster role name has been updated to: **{role_name}**")
        else:
            try:
                new_role = await ctx.guild.create_role(name=role_name, reason=f"Booster role for {ctx.author}")
                await ctx.author.add_roles(new_role)
                booster_data[user_id]['role_id'] = new_role.id
                save_booster_data()
                await ctx.send(f"Created your booster role: **{role_name}**")
            except discord.Forbidden:
                await ctx.send("I don't have permission to create roles!")
    else:
        try:
            new_role = await ctx.guild.create_role(name=role_name, reason=f"Booster role for {ctx.author}")
            await ctx.author.add_roles(new_role)
            booster_data[user_id]['role_id'] = new_role.id
            save_booster_data()
            await ctx.send(f"Created your booster role: **{role_name}**")
        except discord.Forbidden:
            await ctx.send("I don't have permission to create roles!")

@booster_role.command(name='color')
async def br_color(ctx, color: str):
    if not ctx.author.premium_since:
        await ctx.send("You need to be a server booster to use this command!")
        return
    
    user_id = str(ctx.author.id)
    if user_id not in booster_data or 'role_id' not in booster_data[user_id]:
        await ctx.send("You don't have a booster role yet! Use `;br name <name>` first.")
        return
    
    role = ctx.guild.get_role(booster_data[user_id]['role_id'])
    if not role:
        await ctx.send("Your booster role was not found!")
        return
    
    try:
        if color.startswith('#'):
            color = color[1:]
        color_int = int(color, 16)
        await role.edit(color=discord.Color(color_int))
        await ctx.send(f"Your booster role color has been updated to: #{color}")
    except ValueError:
        await ctx.send("Invalid color hex! Use format: #RRGGBB or RRGGBB")
    except discord.Forbidden:
        await ctx.send("I don't have permission to edit roles!")

@booster_role.command(name='image')
async def br_image(ctx, url: str = None):
    if not ctx.author.premium_since:
        await ctx.send("You need to be a server booster to use this command!")
        return
    
    user_id = str(ctx.author.id)
    if user_id not in booster_data or 'role_id' not in booster_data[user_id]:
        await ctx.send("You don't have a booster role yet! Use `;br name <name>` first.")
        return
    
    role = ctx.guild.get_role(booster_data[user_id]['role_id'])
    if not role:
        await ctx.send("Your booster role was not found!")
        return
    
    if url is None and ctx.message.attachments:
        url = ctx.message.attachments[0].url
    
    if url is None:
        await ctx.send("Please provide an image URL or attach an image!")
        return
    
    try:
        import aiohttp
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                if resp.status == 200:
                    image_data = await resp.read()
                    await role.edit(display_icon=image_data)
                    await ctx.send("Your booster role icon has been updated!")
                else:
                    await ctx.send("Failed to download the image!")
    except discord.Forbidden:
        await ctx.send("I don't have permission to edit role icons!")
    except Exception as e:
        await ctx.send(f"An error occurred: {str(e)}")

@bot.event
async def on_member_update(before, after):
    if not before.premium_since and after.premium_since:
        user_id = str(after.id)
        role_assigned = False
        error_msg = None
        
        if user_id in booster_data and 'role_id' in booster_data[user_id]:
            role = after.guild.get_role(booster_data[user_id]['role_id'])
            if role:
                try:
                    await after.add_roles(role)
                    role_assigned = True
                except discord.Forbidden:
                    error_msg = f"Failed to assign booster role to {after.mention}: Missing permissions"
                    print(error_msg)
        
        if not role_assigned:
            try:
                new_role = await after.guild.create_role(
                    name=f"{after.name}'s Booster Role",
                    reason=f"Auto-created booster role for {after}"
                )
                await after.add_roles(new_role)
                booster_data[user_id] = {'role_id': new_role.id}
                save_booster_data()
            except discord.Forbidden:
                error_msg = f"Failed to create booster role for {after.mention}: Missing Manage Roles permission"
                print(error_msg)
        
        if error_msg and MODLOG_CHANNEL_ID:
            modlog_channel = bot.get_channel(MODLOG_CHANNEL_ID)
            if modlog_channel:
                error_embed = discord.Embed(
                    title="⚠️ Booster Role Error",
                    description=error_msg,
                    color=discord.Color.red(),
                    timestamp=datetime.utcnow()
                )
                try:
                    await modlog_channel.send(embed=error_embed)
                except:
                    pass
        
        embed = discord.Embed(
            title="🎉 Server Boost!",
            description=f"Thank you {after.mention} for boosting the server!",
            color=discord.Color.pink(),
            timestamp=datetime.utcnow()
        )
        embed.set_thumbnail(url=after.display_avatar.url)
        
        for channel in after.guild.text_channels:
            if channel.permissions_for(after.guild.me).send_messages:
                await channel.send(embed=embed)
                break

@bot.tree.command(name="sticky", description="Manage sticky messages")
@app_commands.describe(
    action="Action to perform",
    message="Message to stick (for set action)",
    channel="Channel to manage sticky in"
)
@app_commands.choices(action=[
    app_commands.Choice(name="set", value="set"),
    app_commands.Choice(name="remove", value="remove"),
    app_commands.Choice(name="show", value="show")
])
async def sticky(interaction: discord.Interaction, action: str, message: str = None, channel: discord.TextChannel = None):
    if not interaction.user.guild_permissions.manage_messages:
        await interaction.response.send_message("You need `Manage Messages` permission to use this command!", ephemeral=True)
        return
    
    target_channel = channel or interaction.channel
    channel_id = str(target_channel.id)
    
    if action == "set":
        if not message:
            await interaction.response.send_message("Please provide a message to stick!", ephemeral=True)
            return
        
        sticky_messages[channel_id] = {
            'message': message,
            'last_message_id': None
        }
        save_sticky_messages()
        
        sent_message = await target_channel.send(message)
        sticky_messages[channel_id]['last_message_id'] = sent_message.id
        save_sticky_messages()
        
        await interaction.response.send_message(f"Sticky message set in {target_channel.mention}!", ephemeral=True)
    
    elif action == "remove":
        if channel_id in sticky_messages:
            if sticky_messages[channel_id].get('last_message_id'):
                try:
                    msg = await target_channel.fetch_message(sticky_messages[channel_id]['last_message_id'])
                    await msg.delete()
                except:
                    pass
            
            del sticky_messages[channel_id]
            save_sticky_messages()
            await interaction.response.send_message(f"Sticky message removed from {target_channel.mention}!", ephemeral=True)
        else:
            await interaction.response.send_message(f"No sticky message found in {target_channel.mention}!", ephemeral=True)
    
    elif action == "show":
        if channel_id in sticky_messages:
            sticky_msg = sticky_messages[channel_id]['message']
            await interaction.response.send_message(f"Sticky message in {target_channel.mention}:\n```\n{sticky_msg}\n```", ephemeral=True)
        else:
            await interaction.response.send_message(f"No sticky message found in {target_channel.mention}!", ephemeral=True)

@bot.event
async def on_message(message):
    if message.author.bot:
        return
    
    channel_id = str(message.channel.id)
    if channel_id in sticky_messages:
        sticky_data = sticky_messages[channel_id]
        
        if sticky_data.get('last_message_id'):
            try:
                old_msg = await message.channel.fetch_message(sticky_data['last_message_id'])
                await old_msg.delete()
            except:
                pass
        
        new_sticky = await message.channel.send(sticky_data['message'])
        sticky_messages[channel_id]['last_message_id'] = new_sticky.id
        save_sticky_messages()
    
    await bot.process_commands(message)

@bot.tree.command(name="kick", description="Kick a member from the server")
@app_commands.describe(member="The member to kick", reason="Reason for kicking")
@app_commands.default_permissions(kick_members=True)
async def kick(interaction: discord.Interaction, member: discord.Member, reason: str = "No reason provided"):
    if member.top_role >= interaction.user.top_role:
        await interaction.response.send_message("You cannot kick this member due to role hierarchy!", ephemeral=True)
        return
    
    try:
        await member.kick(reason=reason)
        embed = discord.Embed(
            title="Member Kicked",
            description=f"{member.mention} has been kicked",
            color=discord.Color.orange(),
            timestamp=datetime.utcnow()
        )
        embed.add_field(name="Reason", value=reason, inline=False)
        embed.add_field(name="Moderator", value=interaction.user.mention, inline=False)
        await interaction.response.send_message(embed=embed, ephemeral=True)
    except discord.Forbidden:
        await interaction.response.send_message("I don't have permission to kick this member!", ephemeral=True)

@bot.tree.command(name="ban", description="Ban a member from the server")
@app_commands.describe(member="The member to ban", reason="Reason for banning")
@app_commands.default_permissions(ban_members=True)
async def ban(interaction: discord.Interaction, member: discord.Member, reason: str = "No reason provided"):
    if member.top_role >= interaction.user.top_role:
        await interaction.response.send_message("You cannot ban this member due to role hierarchy!", ephemeral=True)
        return
    
    try:
        await member.ban(reason=reason)
        embed = discord.Embed(
            title="Member Banned",
            description=f"{member.mention} has been banned",
            color=discord.Color.red(),
            timestamp=datetime.utcnow()
        )
        embed.add_field(name="Reason", value=reason, inline=False)
        embed.add_field(name="Moderator", value=interaction.user.mention, inline=False)
        await interaction.response.send_message(embed=embed, ephemeral=True)
    except discord.Forbidden:
        await interaction.response.send_message("I don't have permission to ban this member!", ephemeral=True)

@bot.tree.command(name="unban", description="Unban a user from the server")
@app_commands.describe(user_id="The user ID to unban", reason="Reason for unbanning")
@app_commands.default_permissions(ban_members=True)
async def unban(interaction: discord.Interaction, user_id: str, reason: str = "No reason provided"):
    try:
        user = await bot.fetch_user(int(user_id))
        await interaction.guild.unban(user, reason=reason)
        embed = discord.Embed(
            title="Member Unbanned",
            description=f"{user.mention} has been unbanned",
            color=discord.Color.green(),
            timestamp=datetime.utcnow()
        )
        embed.add_field(name="Reason", value=reason, inline=False)
        embed.add_field(name="Moderator", value=interaction.user.mention, inline=False)
        await interaction.response.send_message(embed=embed, ephemeral=True)
    except discord.NotFound:
        await interaction.response.send_message("User not found or not banned!", ephemeral=True)
    except discord.Forbidden:
        await interaction.response.send_message("I don't have permission to unban users!", ephemeral=True)
    except ValueError:
        await interaction.response.send_message("Invalid user ID!", ephemeral=True)

@bot.tree.command(name="timeout", description="Timeout a member")
@app_commands.describe(member="The member to timeout", duration="Duration in minutes", reason="Reason for timeout")
@app_commands.default_permissions(moderate_members=True)
async def timeout(interaction: discord.Interaction, member: discord.Member, duration: int, reason: str = "No reason provided"):
    if member.top_role >= interaction.user.top_role:
        await interaction.response.send_message("You cannot timeout this member due to role hierarchy!", ephemeral=True)
        return
    
    try:
        from datetime import timedelta
        await member.timeout(timedelta(minutes=duration), reason=reason)
        embed = discord.Embed(
            title="Member Timed Out",
            description=f"{member.mention} has been timed out for {duration} minutes",
            color=discord.Color.orange(),
            timestamp=datetime.utcnow()
        )
        embed.add_field(name="Reason", value=reason, inline=False)
        embed.add_field(name="Moderator", value=interaction.user.mention, inline=False)
        await interaction.response.send_message(embed=embed, ephemeral=True)
    except discord.Forbidden:
        await interaction.response.send_message("I don't have permission to timeout this member!", ephemeral=True)

@bot.tree.command(name="untimeout", description="Remove timeout from a member")
@app_commands.describe(member="The member to remove timeout from")
@app_commands.default_permissions(moderate_members=True)
async def untimeout(interaction: discord.Interaction, member: discord.Member):
    try:
        await member.timeout(None)
        embed = discord.Embed(
            title="Timeout Removed",
            description=f"{member.mention}'s timeout has been removed",
            color=discord.Color.green(),
            timestamp=datetime.utcnow()
        )
        embed.add_field(name="Moderator", value=interaction.user.mention, inline=False)
        await interaction.response.send_message(embed=embed, ephemeral=True)
    except discord.Forbidden:
        await interaction.response.send_message("I don't have permission to remove timeouts!", ephemeral=True)

@bot.tree.command(name="purge", description="Delete multiple messages")
@app_commands.describe(amount="Number of messages to delete (1-100)")
@app_commands.default_permissions(manage_messages=True)
async def purge(interaction: discord.Interaction, amount: int):
    if amount < 1 or amount > 100:
        await interaction.response.send_message("Please specify a number between 1 and 100!", ephemeral=True)
        return
    
    try:
        await interaction.response.send_message(f"Deleting {amount} messages...", ephemeral=True)
        deleted = await interaction.channel.purge(limit=amount)
        await interaction.edit_original_response(content=f"Deleted {len(deleted)} messages!")
    except discord.Forbidden:
        await interaction.response.send_message("I don't have permission to delete messages!", ephemeral=True)

@bot.tree.command(name="warn", description="Warn a member")
@app_commands.describe(member="The member to warn", reason="Reason for warning")
@app_commands.default_permissions(kick_members=True)
async def warn(interaction: discord.Interaction, member: discord.Member, reason: str = "No reason provided"):
    embed = discord.Embed(
        title="Member Warned",
        description=f"{member.mention} has been warned",
        color=discord.Color.yellow(),
        timestamp=datetime.utcnow()
    )
    embed.add_field(name="Reason", value=reason, inline=False)
    embed.add_field(name="Moderator", value=interaction.user.mention, inline=False)
    await interaction.response.send_message(embed=embed, ephemeral=True)
    
    try:
        dm_embed = discord.Embed(
            title=f"Warning from {interaction.guild.name}",
            description=reason,
            color=discord.Color.yellow()
        )
        await member.send(embed=dm_embed)
    except:
        pass

@bot.tree.command(name="help", description="Show all available commands")
async def help_command(interaction: discord.Interaction):
    embed = discord.Embed(
        title="Bot Commands",
        description="Here are all available commands:",
        color=discord.Color.blue()
    )
    
    embed.add_field(
        name="Confessions",
        value="`;confess <message>` - Send an anonymous confession",
        inline=False
    )
    
    embed.add_field(
        name="Moderation",
        value=(
            "`/kick <member> [reason]` - Kick a member\n"
            "`/ban <member> [reason]` - Ban a member\n"
            "`/unban <user_id> [reason]` - Unban a user\n"
            "`/timeout <member> <minutes> [reason]` - Timeout a member\n"
            "`/untimeout <member>` - Remove timeout from a member\n"
            "`/purge <amount>` - Delete messages (max 100)\n"
            "`/warn <member> <reason>` - Warn a member"
        ),
        inline=False
    )
    
    embed.add_field(
        name="Booster Roles",
        value=(
            "`;br name <name>` - Set your booster role name\n"
            "`;br color <hex>` - Set your booster role color\n"
            "`;br image <url>` - Set your booster role icon"
        ),
        inline=False
    )
    
    embed.add_field(
        name="Sticky Messages",
        value=(
            "`/sticky set <message>` - Set a sticky message\n"
            "`/sticky remove` - Remove sticky message\n"
            "`/sticky show` - Show current sticky message"
        ),
        inline=False
    )
    
    embed.add_field(
        name="Utility",
        value=(
            "`/help` - Show this message\n"
            "`/about` - About the bot\n"
            "`/userinfo [user]` - Get user information\n"
            "`/serverinfo` - Get server information"
        ),
        inline=False
    )
    
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="about", description="Information about the bot")
async def about(interaction: discord.Interaction):
    embed = discord.Embed(
        title="About This Bot",
        description="A feature-rich Discord bot with confessions, booster roles, sticky messages, and moderation commands.",
        color=discord.Color.purple()
    )
    
    embed.add_field(name="Prefix", value=";", inline=True)
    embed.add_field(name="Servers", value=str(len(bot.guilds)), inline=True)
    embed.add_field(name="Users", value=str(len(bot.users)), inline=True)
    
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="userinfo", description="Get information about a user")
@app_commands.describe(user="The user to get information about")
async def userinfo(interaction: discord.Interaction, user: discord.Member = None):
    user = user or interaction.user
    
    embed = discord.Embed(
        title=f"User Info - {user}",
        color=user.color
    )
    embed.set_thumbnail(url=user.display_avatar.url)
    
    embed.add_field(name="ID", value=user.id, inline=True)
    embed.add_field(name="Nickname", value=user.nick or "None", inline=True)
    embed.add_field(name="Bot", value="Yes" if user.bot else "No", inline=True)
    
    embed.add_field(name="Account Created", value=f"<t:{int(user.created_at.timestamp())}:R>", inline=True)
    embed.add_field(name="Joined Server", value=f"<t:{int(user.joined_at.timestamp())}:R>", inline=True)
    
    if user.premium_since:
        embed.add_field(name="Boosting Since", value=f"<t:{int(user.premium_since.timestamp())}:R>", inline=True)
    
    roles = [role.mention for role in user.roles[1:]]
    if roles:
        embed.add_field(name=f"Roles [{len(roles)}]", value=" ".join(roles[:20]), inline=False)
    
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="serverinfo", description="Get information about the server")
async def serverinfo(interaction: discord.Interaction):
    guild = interaction.guild
    
    embed = discord.Embed(
        title=f"Server Info - {guild.name}",
        color=discord.Color.blue()
    )
    
    if guild.icon:
        embed.set_thumbnail(url=guild.icon.url)
    
    embed.add_field(name="ID", value=guild.id, inline=True)
    embed.add_field(name="Owner", value=guild.owner.mention, inline=True)
    embed.add_field(name="Created", value=f"<t:{int(guild.created_at.timestamp())}:R>", inline=True)
    
    embed.add_field(name="Members", value=guild.member_count, inline=True)
    embed.add_field(name="Roles", value=len(guild.roles), inline=True)
    embed.add_field(name="Channels", value=len(guild.channels), inline=True)
    
    embed.add_field(name="Boost Level", value=f"Level {guild.premium_tier}", inline=True)
    embed.add_field(name="Boosts", value=guild.premium_subscription_count, inline=True)
    
    await interaction.response.send_message(embed=embed)

if __name__ == "__main__":
    TOKEN = os.getenv('DISCORD_TOKEN')
    if not TOKEN:
        print("Error: DISCORD_TOKEN not found in environment variables!")
        print("Please set your Discord bot token in the .env file")
    else:
        bot.run(TOKEN)
