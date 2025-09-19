# AI Dental Receptionist

A comprehensive AI-powered receptionist system for dental offices that can handle appointment bookings, answer questions, and manage patient interactions through both web chat and phone calls.

## Features

### 🤖 AI-Powered Chat Interface
- Natural language processing using OpenAI GPT-3.5-turbo
- Friendly, professional dental office receptionist personality
- Handles appointment scheduling, questions about services, and general inquiries
- Maintains conversation history for context

### 📞 Phone Integration
- SMS messaging support via Twilio
- Voice call handling with speech-to-text
- Automated responses to common inquiries
- Emergency call prioritization

### 📅 Appointment Management
- Real-time appointment scheduling
- Patient information management
- Calendar integration
- Appointment status tracking (scheduled, completed, cancelled)

### 🌐 Modern Web Interface
- Beautiful, responsive design using Tailwind CSS
- Real-time chat interface
- Quick action buttons for common requests
- Today's appointment schedule display
- Mobile-friendly design

### 🗄️ Data Management
- SQLite database for patient and appointment storage
- Conversation history tracking
- Patient information management
- Secure data handling

## Setup Instructions

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Environment Configuration
Copy `.env.example` to `.env` and fill in your API keys:

```bash
cp .env.example .env
```

Required environment variables:
- `OPENAI_API_KEY`: Your OpenAI API key
- `TWILIO_ACCOUNT_SID`: Your Twilio Account SID (for phone features)
- `TWILIO_AUTH_TOKEN`: Your Twilio Auth Token
- `TWILIO_PHONE_NUMBER`: Your Twilio phone number
- `FLASK_SECRET_KEY`: A secure secret key for Flask sessions

Optional customization:
- `DENTIST_OFFICE_NAME`: Your dental office name
- `DENTIST_OFFICE_PHONE`: Your office phone number
- `DENTIST_OFFICE_ADDRESS`: Your office address

### 3. Database Setup
The application will automatically create the SQLite database on first run.

### 4. Run the Application
```bash
python app.py
```

The application will be available at `http://localhost:5000`

## API Endpoints

### Chat API
- `POST /api/chat`: Send messages to the AI receptionist
- Request: `{"message": "I need an appointment", "phone_number": "+1234567890"}`
- Response: `{"response": "AI response", "timestamp": "ISO timestamp"}`

### Appointments API
- `GET /api/appointments`: Get today's appointments
- `POST /api/appointments`: Schedule a new appointment

### Twilio Webhooks
- `POST /webhook/sms`: Handle incoming SMS messages
- `POST /webhook/voice`: Handle incoming voice calls
- `POST /webhook/voice/process`: Process voice call responses

## Twilio Setup (Optional)

To enable phone and SMS features:

1. Create a Twilio account at https://www.twilio.com
2. Get your Account SID and Auth Token
3. Purchase a phone number
4. Set up webhooks pointing to your server:
   - SMS: `https://yourdomain.com/webhook/sms`
   - Voice: `https://yourdomain.com/webhook/voice`

## Customization

### Office Information
Update the office information in the `AIReceptionist` class constructor or through environment variables.

### Services Offered
Modify the `services` list in the `office_info` dictionary to match your dental office's services.

### AI Personality
Adjust the system prompt in the `get_system_prompt()` method to customize the AI's personality and responses.

## Database Schema

### Patients Table
- id (Primary Key)
- name
- phone
- email
- date_of_birth
- created_at

### Appointments Table
- id (Primary Key)
- patient_id (Foreign Key)
- appointment_date
- appointment_type
- status (scheduled/completed/cancelled)
- notes
- created_at

### Conversation History Table
- id (Primary Key)
- phone_number
- message
- response
- timestamp

## Security Considerations

- Keep your API keys secure and never commit them to version control
- Use HTTPS in production
- Implement rate limiting for API endpoints
- Consider adding authentication for appointment management features
- Regularly backup your database

## Deployment

For production deployment:

1. Use a production WSGI server like Gunicorn
2. Set up a reverse proxy with Nginx
3. Use a production database like PostgreSQL
4. Enable HTTPS with SSL certificates
5. Set up monitoring and logging

Example Gunicorn command:
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

## Contributing

Feel free to submit issues and enhancement requests!

## License

This project is open source and available under the MIT License.