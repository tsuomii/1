# Discord Bot

A feature-rich Discord bot with confessions, booster roles, sticky messages, and mod logs.

## Features

### 1. Confessions
- Command: `;confess <message>`
- Posts anonymous confessions in a designated channel
- Logs the original sender in a modlog channel
- Uses custom embed color (#ECDBDA)

### 2. Booster Roles
- Commands: `;br name`, `;br color`, `;br image`
- Automatically creates personalized roles for server boosters
- Announces new boosts with a customizable embed

### 3. Sticky Messages
- Commands: `/sticky set`, `/sticky remove`, `/sticky show`
- Auto-reposts messages at the bottom of channels
- Customizable per channel

### 4. Mod Logs
- Tracks member joins and leaves
- Logs message edits and deletions
- All logs sent to designated modlog channel

### 5. Helper Commands
- `/help` - Show all commands
- `/about` - Bot information
- `/userinfo` - User information
- `/serverinfo` - Server information

## Setup

1. Create a Discord bot at https://discord.com/developers/applications
2. Enable these intents in the Bot settings:
   - Message Content Intent
   - Server Members Intent
   - Presence Intent

3. Copy `.env.example` to `.env` and add your bot token:
   ```
   DISCORD_TOKEN=your_bot_token_here
   ```

4. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

5. Run the bot:
   ```
   python bot.py
   ```

6. Configure channel IDs:
   - Edit `config.json` after it's created to set:
     - `confession_channel_id` - Channel for confessions
     - `modlog_channel_id` - Channel for mod logs

## Bot Permissions

The bot needs the following permissions:
- Read Messages/View Channels
- Send Messages
- Embed Links
- Manage Messages
- Manage Roles
- Read Message History

## Invite Link

Replace `YOUR_CLIENT_ID` with your bot's client ID:
```
https://discord.com/api/oauth2/authorize?client_id=YOUR_CLIENT_ID&permissions=268445760&scope=bot%20applications.commands
```
