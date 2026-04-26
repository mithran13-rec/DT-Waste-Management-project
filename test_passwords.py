from werkzeug.security import generate_password_hash, check_password_hash
import json

# Load the database
with open('data.json', 'r') as f:
    data = json.load(f)

# Test each user
print('=== Testing Password Verification ===')
for user in data['users']:
    username = user['username']
    stored_hash = user['password']
    role = user['role']
    
    print(f'\nUser: {username} ({role})')
    print(f'Stored Hash: {stored_hash[:50]}...')
    
    # Test with some common passwords
    test_passwords = ['admin123', 'password', '123456', 'test', 'monkey', 'setup123']
    for pwd in test_passwords:
        result = check_password_hash(stored_hash, pwd)
        if result:
            print(f'  [MATCH]: "{pwd}"')
        else:
            print(f'  [NO MATCH]: "{pwd}"')
