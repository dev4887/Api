from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
import os
import openai
from twilio.rest import Client
from twilio.twiml import MessagingResponse, VoiceResponse
from dotenv import load_dotenv
import json
import re

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET_KEY', 'dev-secret-key')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///dental_receptionist.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
CORS(app)

# Initialize OpenAI
openai.api_key = os.getenv('OPENAI_API_KEY')

# Initialize Twilio
twilio_client = Client(os.getenv('TWILIO_ACCOUNT_SID'), os.getenv('TWILIO_AUTH_TOKEN'))

# Database Models
class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(100))
    date_of_birth = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    appointments = db.relationship('Appointment', backref='patient', lazy=True)

class Appointment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)
    appointment_date = db.Column(db.DateTime, nullable=False)
    appointment_type = db.Column(db.String(50), default='General Checkup')
    status = db.Column(db.String(20), default='scheduled')  # scheduled, completed, cancelled
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class ConversationHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    phone_number = db.Column(db.String(20))
    message = db.Column(db.Text)
    response = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

# AI Receptionist Logic
class AIReceptionist:
    def __init__(self):
        self.office_info = {
            'name': os.getenv('DENTIST_OFFICE_NAME', 'Smile Dental Clinic'),
            'phone': os.getenv('DENTIST_OFFICE_PHONE', '+1234567890'),
            'address': os.getenv('DENTIST_OFFICE_ADDRESS', '123 Main St, City, State 12345'),
            'hours': 'Monday-Friday 8:00 AM - 6:00 PM, Saturday 9:00 AM - 2:00 PM',
            'services': ['General Checkup', 'Cleaning', 'Filling', 'Root Canal', 'Extraction', 'Whitening', 'Emergency Care']
        }
    
    def get_system_prompt(self):
        return f"""You are a friendly and professional AI receptionist for {self.office_info['name']}. 
        
Your responsibilities include:
1. Greeting patients warmly and professionally
2. Helping schedule appointments
3. Providing information about services and office hours
4. Handling basic inquiries about dental procedures
5. Collecting patient information for appointments
6. Confirming or rescheduling existing appointments

Office Information:
- Name: {self.office_info['name']}
- Phone: {self.office_info['phone']}
- Address: {self.office_info['address']}
- Hours: {self.office_info['hours']}
- Services: {', '.join(self.office_info['services'])}

Guidelines:
- Always be polite, empathetic, and professional
- If someone is in pain or has an emergency, prioritize scheduling them quickly
- Ask for necessary information: name, phone number, preferred date/time, reason for visit
- Confirm appointment details before finalizing
- If you cannot handle a request, politely offer to have a human staff member call back
- Keep responses concise but friendly

Available appointment slots are typically Monday-Friday 8:00 AM - 6:00 PM and Saturday 9:00 AM - 2:00 PM.
"""

    def process_message(self, message, phone_number=None):
        try:
            # Get conversation history for context
            history = []
            if phone_number:
                recent_history = ConversationHistory.query.filter_by(
                    phone_number=phone_number
                ).order_by(ConversationHistory.timestamp.desc()).limit(5).all()
                
                for record in reversed(recent_history):
                    history.extend([
                        {"role": "user", "content": record.message},
                        {"role": "assistant", "content": record.response}
                    ])

            # Prepare messages for OpenAI
            messages = [
                {"role": "system", "content": self.get_system_prompt()}
            ]
            messages.extend(history)
            messages.append({"role": "user", "content": message})

            # Get response from OpenAI
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=messages,
                max_tokens=300,
                temperature=0.7
            )

            ai_response = response.choices[0].message.content.strip()

            # Save conversation to history
            if phone_number:
                conversation = ConversationHistory(
                    phone_number=phone_number,
                    message=message,
                    response=ai_response
                )
                db.session.add(conversation)
                db.session.commit()

            return ai_response

        except Exception as e:
            print(f"Error processing message: {str(e)}")
            return "I apologize, but I'm experiencing technical difficulties. Please call our office directly for assistance."

# Initialize AI Receptionist
ai_receptionist = AIReceptionist()

# Routes
@app.route('/')
def index():
    return render_template('index.html', office_info=ai_receptionist.office_info)

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    message = data.get('message', '')
    phone_number = data.get('phone_number')
    
    response = ai_receptionist.process_message(message, phone_number)
    
    return jsonify({
        'response': response,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/appointments', methods=['GET', 'POST'])
def appointments():
    if request.method == 'POST':
        data = request.json
        
        # Create or find patient
        patient = Patient.query.filter_by(phone=data['phone']).first()
        if not patient:
            patient = Patient(
                name=data['name'],
                phone=data['phone'],
                email=data.get('email', '')
            )
            db.session.add(patient)
            db.session.flush()
        
        # Create appointment
        appointment = Appointment(
            patient_id=patient.id,
            appointment_date=datetime.fromisoformat(data['appointment_date']),
            appointment_type=data.get('appointment_type', 'General Checkup'),
            notes=data.get('notes', '')
        )
        db.session.add(appointment)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'appointment_id': appointment.id,
            'message': 'Appointment scheduled successfully!'
        })
    
    else:
        # Get appointments for today
        today = datetime.now().date()
        appointments = db.session.query(Appointment, Patient).join(Patient).filter(
            db.func.date(Appointment.appointment_date) == today
        ).all()
        
        appointment_list = []
        for appointment, patient in appointments:
            appointment_list.append({
                'id': appointment.id,
                'patient_name': patient.name,
                'time': appointment.appointment_date.strftime('%I:%M %p'),
                'type': appointment.appointment_type,
                'status': appointment.status
            })
        
        return jsonify(appointment_list)

@app.route('/webhook/sms', methods=['POST'])
def handle_sms():
    """Handle incoming SMS messages via Twilio"""
    message_body = request.form.get('Body', '')
    from_number = request.form.get('From', '')
    
    # Process message with AI receptionist
    response_text = ai_receptionist.process_message(message_body, from_number)
    
    # Create Twilio response
    resp = MessagingResponse()
    resp.message(response_text)
    
    return str(resp)

@app.route('/webhook/voice', methods=['POST'])
def handle_voice():
    """Handle incoming voice calls via Twilio"""
    resp = VoiceResponse()
    
    # Gather speech input
    gather = resp.gather(
        input='speech',
        action='/webhook/voice/process',
        speech_timeout=3,
        language='en-US'
    )
    
    gather.say(f"Hello! You've reached {ai_receptionist.office_info['name']}. "
               "I'm your AI assistant. How can I help you today?")
    
    # Fallback if no speech detected
    resp.say("I didn't hear anything. Please call back or press any key to speak with our office.")
    
    return str(resp)

@app.route('/webhook/voice/process', methods=['POST'])
def process_voice():
    """Process speech input from voice calls"""
    speech_result = request.form.get('SpeechResult', '')
    from_number = request.form.get('From', '')
    
    if speech_result:
        # Process with AI receptionist
        response_text = ai_receptionist.process_message(speech_result, from_number)
        
        resp = VoiceResponse()
        resp.say(response_text)
        
        # Option to continue conversation
        gather = resp.gather(
            input='speech',
            action='/webhook/voice/process',
            speech_timeout=3,
            language='en-US'
        )
        gather.say("Is there anything else I can help you with?")
        
        resp.say("Thank you for calling. Have a great day!")
        
    else:
        resp = VoiceResponse()
        resp.say("I'm sorry, I didn't understand. Please call our office directly for assistance.")
    
    return str(resp)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    
    app.run(debug=True, host='0.0.0.0', port=5000)