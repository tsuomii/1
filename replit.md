# Discord Bot Project

## Overview
A feature-rich Discord bot built with discord.py that includes confessions, booster roles, sticky messages, moderation commands, and utility commands.

## Current State
Bot is fully implemented with all requested features and running with configured channel IDs.

## Recent Changes
- October 23, 2025: Initial bot setup with all core features
- October 23, 2025: Configured confession and logs channel IDs
- October 23, 2025: Updated confession embed with custom format and emojis
- October 23, 2025: Added moderation commands, removed general mod logs (handled by Wick)

## Features Implemented

### 1. Confessions
- Prefix command: `;confess <message>`
- Deletes user's original message
- Posts anonymous embed with custom format in confessions channel
- Uses custom emojis and formatting
- Logs original sender in modlog channel with confession number
- Embed color: #ECDBDA
- Auto-incrementing confession counter

### 2. Moderation Commands (Slash Commands with Ephemeral Responses)
- `/kick <member> [reason]` - Kick a member
- `/ban <member> [reason]` - Ban a member
- `/unban <user_id> [reason]` - Unban a user
- `/timeout <member> <minutes> [reason]` - Timeout a member
- `/untimeout <member>` - Remove timeout
- `/purge <amount>` - Delete messages (max 100)
- `/warn <member> <reason>` - Warn a member (sends DM)
- All responses are ephemeral (only visible to moderator)

### 3. Booster Roles
- Prefix commands: `;br name`, `;br color`, `;br image`
- Automatically creates personalized roles for server boosters
- Sends customizable embed when user boosts server

### 4. Sticky Messages
- Slash commands: `/sticky set`, `/sticky remove`, `/sticky show`
- Auto-reposts messages at bottom of channel
- Customizable per channel

### 5. Helper Commands
- `/help` - Shows all available commands
- `/about` - Bot information
- `/userinfo` - User information
- `/serverinfo` - Server information

## Project Structure
- `bot.py` - Main bot file with all features
- `requirements.txt` - Python dependencies
- `.env` - Environment variables (not in git)
- `.env.example` - Template for environment variables
- `config.json` - Bot configuration (channel IDs)
- `sticky_messages.json` - Sticky message data (auto-created)
- `booster_data.json` - Booster role data (auto-created)
- `confession_count.json` - Confession counter (auto-created)

## Configuration
1. Discord bot token: Configured in Replit Secrets as DISCORD_TOKEN
2. Channel IDs in config.json:
   - `confession_channel_id`: 1425345863697563720 (confession channel)
   - `modlog_channel_id`: 1430721371687882752 (confession logs only)

## User Preferences
- Do not make random changes to files unless explicitly asked
- Only edit bot.py, requirements.txt, or related files when requested
- Keep code modular and maintainable
