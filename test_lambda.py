import lambda_function
import json
import os

os.environ['BOT_TOKEN'] = '8015665266:AAHgYpbHQOVVD6ZuVOELKN-LMckgai3eGAw'
os.environ['AWS_REGION'] = 'eu-north-1'

event = {
    'body': json.dumps({
        'update_id': 10000, 
        'message': {
            'date': 1441645532, 
            'chat': {'id': 1111111, 'type': 'private'}, 
            'message_id': 1365, 
            'from': {'id': 1111111, 'is_bot': False, 'first_name': 'Test'}, 
            'text': '/start'
        }
    })
}

result = lambda_function.lambda_handler(event, None)
print(result)
