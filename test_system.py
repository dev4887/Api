#!/usr/bin/env python3
"""
Test script for the AI Dental Receptionist system
"""

import requests
import json
from datetime import datetime, timedelta

# Configuration
BASE_URL = "http://localhost:5000"

def test_chat_api():
    """Test the chat API endpoint"""
    print("Testing Chat API...")
    
    test_messages = [
        "Hello, I'd like to schedule an appointment",
        "What are your office hours?",
        "What services do you offer?",
        "I have a dental emergency",
        "Can I reschedule my appointment?",
        "How much does a cleaning cost?"
    ]
    
    for message in test_messages:
        try:
            response = requests.post(
                f"{BASE_URL}/api/chat",
                json={"message": message, "phone_number": "+1234567890"},
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Message: {message}")
                print(f"   Response: {data['response'][:100]}...")
                print()
            else:
                print(f"❌ Failed to send message: {message}")
                print(f"   Status: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Error testing message '{message}': {str(e)}")

def test_appointments_api():
    """Test the appointments API"""
    print("Testing Appointments API...")
    
    # Test creating an appointment
    appointment_data = {
        "name": "John Doe",
        "phone": "+1234567890",
        "email": "john.doe@example.com",
        "appointment_date": (datetime.now() + timedelta(days=1)).isoformat(),
        "appointment_type": "General Checkup",
        "notes": "Test appointment"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/appointments",
            json=appointment_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Appointment created successfully")
            print(f"   ID: {data.get('appointment_id')}")
            print(f"   Message: {data.get('message')}")
        else:
            print(f"❌ Failed to create appointment")
            print(f"   Status: {response.status_code}")
            print(f"   Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error creating appointment: {str(e)}")
    
    # Test getting today's appointments
    try:
        response = requests.get(f"{BASE_URL}/api/appointments")
        
        if response.status_code == 200:
            appointments = response.json()
            print(f"✅ Retrieved {len(appointments)} appointments for today")
            for apt in appointments:
                print(f"   - {apt['patient_name']} at {apt['time']} ({apt['type']})")
        else:
            print(f"❌ Failed to get appointments")
            print(f"   Status: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error getting appointments: {str(e)}")

def test_web_interface():
    """Test that the web interface loads"""
    print("Testing Web Interface...")
    
    try:
        response = requests.get(BASE_URL)
        
        if response.status_code == 200:
            print("✅ Web interface loads successfully")
            if "AI Receptionist" in response.text:
                print("   Contains expected content")
            else:
                print("   ⚠️  May not contain expected content")
        else:
            print(f"❌ Web interface failed to load")
            print(f"   Status: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error loading web interface: {str(e)}")

def main():
    print("🦷 AI Dental Receptionist System Test")
    print("=" * 50)
    print()
    
    # Test if server is running
    try:
        response = requests.get(BASE_URL, timeout=5)
        print("✅ Server is running")
        print()
    except Exception as e:
        print("❌ Server is not running or not accessible")
        print(f"   Error: {str(e)}")
        print("   Please start the server with: python app.py")
        return
    
    # Run tests
    test_web_interface()
    print()
    test_chat_api()
    print()
    test_appointments_api()
    
    print()
    print("🎉 Testing completed!")
    print()
    print("Next steps:")
    print("1. Set up your OpenAI API key in the .env file")
    print("2. Optionally set up Twilio for phone/SMS features")
    print("3. Customize the office information in app.py")
    print("4. Deploy to a production server")

if __name__ == "__main__":
    main()