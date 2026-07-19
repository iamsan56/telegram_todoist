"""
Run this script ONCE locally to create the new ProductivityOS DynamoDB table.

Usage:
    python setup_new_table.py

Requirements:
    pip install boto3
    AWS credentials configured (same account as your Lambda)
"""

import boto3
import json

REGION = 'eu-north-1'
TABLE_NAME = 'ProductivityOS'

def create_table():
    dynamodb = boto3.client('dynamodb', region_name=REGION)

    # Check if table already exists
    try:
        existing = dynamodb.describe_table(TableName=TABLE_NAME)
        status = existing['Table']['TableStatus']
        print(f"✅ Table '{TABLE_NAME}' already exists (Status: {status}). Nothing to do.")
        return
    except dynamodb.exceptions.ResourceNotFoundException:
        pass  # table doesn't exist — create it

    print(f"Creating table '{TABLE_NAME}' in region '{REGION}'...")

    dynamodb.create_table(
        TableName=TABLE_NAME,
        KeySchema=[
            {'AttributeName': 'chat_id', 'KeyType': 'HASH'},   # Partition key
            {'AttributeName': 'sk',      'KeyType': 'RANGE'},   # Sort key
        ],
        AttributeDefinitions=[
            {'AttributeName': 'chat_id', 'AttributeType': 'S'},
            {'AttributeName': 'sk',      'AttributeType': 'S'},
        ],
        BillingMode='PAY_PER_REQUEST',   # On-demand — stays in free tier
    )

    # Wait until the table is active
    waiter = dynamodb.get_waiter('table_exists')
    print("Waiting for table to become active...")
    waiter.wait(TableName=TABLE_NAME)

    print(f"✅ Table '{TABLE_NAME}' created successfully!")
    print(f"\nYou can now add 'DYNAMO_TABLE=ProductivityOS' as a Lambda environment variable.")
    print(f"(If you skip this, the code defaults to 'ProductivityOS' automatically.)")

if __name__ == '__main__':
    create_table()
