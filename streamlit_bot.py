#!/usr/bin/env python3
"""
Streamlit-compatible Telegram bot runner
This version is designed to work with Streamlit deployment
"""

import streamlit as st
import asyncio
import threading
import time
import os
from dotenv import load_dotenv
from bot_streamlit import create_bot_application, run_bot

# Load environment variables
load_dotenv()

def check_configuration():
    """Check if all required configuration is present"""
    bot_token = os.getenv('BOT_TOKEN')
    cerebras_api_key = os.getenv('CEREBRAS_API_KEY')
    
    if not bot_token:
        st.error("❌ BOT_TOKEN not configured!")
        st.info("Please set BOT_TOKEN in your environment variables")
        return False
    
    if not cerebras_api_key:
        st.error("❌ CEREBRAS_API_KEY not configured!")
        st.info("Please set CEREBRAS_API_KEY in your environment variables")
        return False
    
    return True

def run_bot_in_thread():
    """Run the bot in a separate thread"""
    try:
        run_bot()
    except Exception as e:
        st.error(f"Bot error: {e}")

def main():
    """Main Streamlit app"""
    st.set_page_config(
        page_title="Telegram Bot Dashboard",
        page_icon="🤖",
        layout="wide"
    )
    
    st.title("🤖 Telegram Bot Dashboard")
    st.markdown("---")
    
    # Check configuration
    if not check_configuration():
        st.stop()
    
    # Sidebar for controls
    st.sidebar.header("Bot Controls")
    
    # Bot status
    if 'bot_running' not in st.session_state:
        st.session_state.bot_running = False
    
    # Display configuration status
    st.sidebar.subheader("Configuration Status")
    bot_token = os.getenv('BOT_TOKEN')
    cerebras_api_key = os.getenv('CEREBRAS_API_KEY')
    bot_owner_id = os.getenv('BOT_OWNER_ID')
    
    st.sidebar.success("✅ BOT_TOKEN configured")
    st.sidebar.success("✅ CEREBRAS_API_KEY configured")
    
    if bot_owner_id:
        st.sidebar.success("✅ BOT_OWNER_ID configured")
    else:
        st.sidebar.warning("⚠️ BOT_OWNER_ID not configured")
    
    # Bot control buttons
    st.sidebar.subheader("Bot Control")
    
    col1, col2 = st.sidebar.columns(2)
    
    with col1:
        if st.button("🚀 Start Bot", disabled=st.session_state.bot_running):
            st.session_state.bot_running = True
            st.session_state.bot_thread = threading.Thread(target=run_bot_in_thread)
            st.session_state.bot_thread.daemon = True
            st.session_state.bot_thread.start()
            st.success("Bot started successfully!")
            st.rerun()
    
    with col2:
        if st.button("⏹️ Stop Bot", disabled=not st.session_state.bot_running):
            st.session_state.bot_running = False
            st.success("Bot stopped!")
            st.rerun()
    
    # Main content area
    if st.session_state.bot_running:
        st.success("🤖 Bot is running!")
        
        # Bot information
        st.subheader("Bot Information")
        
        try:
            from config import ROLES
            st.write(f"**Available Roles:** {len(ROLES)}")
            
            # Display roles
            roles_data = []
            for role_key, role_info in ROLES.items():
                roles_data.append({
                    "Role": role_info['name'],
                    "Description": role_info['description'],
                    "Key": role_key
                })
            
            st.dataframe(roles_data, use_container_width=True)
            
        except Exception as e:
            st.error(f"Error loading bot information: {e}")
        
        # Bot commands
        st.subheader("Available Commands")
        commands = [
            "/start - Start the bot",
            "/roles - Choose AI companion role",
            "/help - Show help",
            "/clear - Clear conversation",
            "/status - Show current status",
            "/ping - Check response time",
            "/currentmodel - Show current AI model"
        ]
        
        for cmd in commands:
            st.write(f"• {cmd}")
        
        # Owner commands
        if bot_owner_id:
            st.subheader("Owner Commands")
            owner_commands = [
                "/models - Show available models",
                "/setmodel <name> - Set AI model",
                "/debug - Show debug info"
            ]
            for cmd in owner_commands:
                st.write(f"• {cmd}")
        
        # Status indicator
        st.subheader("Bot Status")
        status_placeholder = st.empty()
        
        # Update status every 5 seconds
        if 'status_counter' not in st.session_state:
            st.session_state.status_counter = 0
        
        st.session_state.status_counter += 1
        
        with status_placeholder.container():
            st.info(f"🟢 Bot is active and listening for messages... (Status check #{st.session_state.status_counter})")
        
        # Auto-refresh
        time.sleep(5)
        st.rerun()
        
    else:
        st.info("👋 Welcome to the Telegram Bot Dashboard!")
        st.write("Click 'Start Bot' in the sidebar to begin.")
        
        # Setup instructions
        st.subheader("Setup Instructions")
        st.markdown("""
        1. **Get Telegram Bot Token:**
           - Message [@BotFather](https://t.me/botfather) on Telegram
           - Use `/newbot` command
           - Copy the provided token
        
        2. **Get Cerebras API Key:**
           - Visit [Cerebras AI](https://cerebras.ai/)
           - Sign up and get your API key
        
        3. **Configure Environment:**
           - Set `BOT_TOKEN` environment variable
           - Set `CEREBRAS_API_KEY` environment variable
           - Optionally set `BOT_OWNER_ID` for owner commands
        
        4. **Start the Bot:**
           - Click 'Start Bot' in the sidebar
        """)
        
        # Bot features
        st.subheader("Bot Features")
        st.markdown("""
        - **Multiple AI Personalities:** Choose from 7 different roles
        - **Role-based Responses:** Each role has unique personality and expertise
        - **Conversation Memory:** Bot remembers chat history
        - **Model Management:** Switch between different AI models
        - **Partner Roles:** Create personalized boyfriend/girlfriend companions
        """)

if __name__ == "__main__":
    main()
