#!/bin/bash

# Update package list and install dependencies
sudo apt update
sudo apt install -y python3-pip python3-venv git

# Create a directory for the bot
mkdir -p ~/telegram_todoist
cd ~/telegram_todoist

# Assuming files are already copied over to this directory, we set up the virtual environment
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

# Activate venv and install requirements
source venv/bin/activate
pip install -r requirements.txt

# Setup systemd service
sudo cp todo-bot.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable todo-bot.service
sudo systemctl restart todo-bot.service

echo "Deployment complete! The bot should be running in the background."
echo "Check status with: sudo systemctl status todo-bot.service"
