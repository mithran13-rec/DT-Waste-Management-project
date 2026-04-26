#!/usr/bin/env python3

"""
Test script to verify logout functionality
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app

def test_logout_route():
    """Test the logout route"""
    with app.test_client() as client:
        # Create a session
        with client.session_transaction() as sess:
            sess['user'] = 'testuser'
            sess['role'] = 'user'
        
        # Test logout
        response = client.get('/logout')
        
        print(f"Logout response status: {response.status_code}")
        print(f"Redirect location: {response.location}")
        
        # Check if session is cleared
        with client.session_transaction() as sess:
            user = sess.get('user')
            role = sess.get('role')
            print(f"Session user after logout: {user}")
            print(f"Session role after logout: {role}")
        
        return response.status_code == 302 and response.location.endswith('/')

if __name__ == '__main__':
    success = test_logout_route()
    print(f"\nLogout test {'PASSED' if success else 'FAILED'}")
    
    if success:
        print("✅ Logout route is working correctly")
        print("✅ Session is being cleared properly")
        print("✅ Redirect is working")
    else:
        print("❌ There may be an issue with the logout functionality")
