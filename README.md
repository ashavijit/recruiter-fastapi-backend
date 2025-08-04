# Recruiter Email System API

A comprehensive FastAPI backend for managing recruiter communications, automated follow-ups, and real-time contact log streaming via WebSocket.

## Features

- 🔐 **Authentication & Authorization** - JWT-based user authentication
- 👥 **Recruiter Management** - CRUD operations for recruiter contacts
- 📧 **Email Management** - Gmail API integration with multiple email templates
- 🔄 **Automated Follow-ups** - Scheduled follow-up email system
- 📊 **Real-time Contact Logs** - WebSocket streaming of contact activities
- 📋 **Email Templates** - Professional templates for job applications, follow-ups, and networking
- 🎯 **Smart Filtering** - Filter recruiters by follow-up status, company, etc.

## Quick Start

### Prerequisites

- Python 3.8+
- MongoDB
- Gmail API credentials
- Google Service Account (for Gmail API)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd recruiter-fastapi-backend
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

4. **Run the application**
   ```bash
   python main.py
   ```

The API will be available at `http://localhost:8000`

## API Documentation

### Base URL
```
http://localhost:8000/api/v1
```

### Authentication

All endpoints (except auth endpoints) require a Bearer token in the Authorization header:
```
Authorization: Bearer <your_jwt_token>
```

---

## 🔐 Authentication Endpoints

### Sign Up
```http
POST /auth/signup
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer"
}
```

### Login
```http
POST /auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer"
}
```

---

## 👥 Recruiter Management Endpoints

### Add Recruiter
```http
POST /recruiter/add-recruiter
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "John Smith",
  "email": "john.smith@company.com",
  "position": "Senior Recruiter",
  "company": "Tech Corp",
  "notes": "Interested in Python developers",
  "follow_up_interval": 7,
  "max_follow_ups": 3
}
```

### Get All Recruiters
```http
GET /recruiter/get-recruiters
Authorization: Bearer <token>
```

**Query Parameters:**
- `follow_up_due` (boolean) - Filter recruiters due for follow-up
- `max_follow_ups_reached` (boolean) - Filter recruiters who reached max follow-ups
- `company` (string) - Filter by company name

### Get Specific Recruiter
```http
GET /recruiter/recruiter/{recruiter_id}
Authorization: Bearer <token>
```

### Update Recruiter
```http
PUT /recruiter/update-recruiter/{recruiter_id}
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "John Smith Updated",
  "notes": "Updated notes",
  "follow_up_interval": 5
}
```

### Delete Recruiter
```http
DELETE /recruiter/delete-recruiter/{recruiter_id}
Authorization: Bearer <token>
```

---

## 📧 Email Management Endpoints

### Send Custom Email
```http
POST /email/send-email
Authorization: Bearer <token>
Content-Type: application/json

{
  "recruiter_id": "507f1f77bcf86cd799439011",
  "subject": "Follow-up on Application",
  "body": "Hello, I wanted to follow up...",
  "html_body": "<h1>Hello</h1><p>I wanted to follow up...</p>",
  "use_template": false,
  "attachments": []
}
```

### Send Follow-up Email
```http
POST /email/send-follow-up
Authorization: Bearer <token>
Content-Type: application/json

{
  "recruiter_id": "507f1f77bcf86cd799439011",
  "custom_message": "Additional custom message",
  "template_variables": {
    "application_date": "2024-01-15",
    "recent_achievement": "Completed major project"
  }
}
```

### Send Job Application Email
```http
POST /email/send-job-application
Authorization: Bearer <token>
Content-Type: application/json

{
  "recruiter_id": "507f1f77bcf86cd799439011",
  "position_title": "Senior Software Engineer",
  "company_name": "Tech Corp",
  "applicant_name": "Jane Doe",
  "applicant_title": "Software Developer",
  "applicant_email": "jane.doe@email.com",
  "applicant_phone": "+1-555-0123",
  "years_experience": 5,
  "field": "Software Development",
  "education": "Bachelor's in Computer Science",
  "location": "San Francisco, CA",
  "availability": "Immediately available",
  "key_skills": [
    {"skill": "Python", "level": "Advanced"},
    {"skill": "JavaScript", "level": "Intermediate"}
  ],
  "key_achievements": [
    "Led development of microservices architecture",
    "Improved application performance by 40%"
  ],
  "motivation_statement": "I am passionate about creating scalable solutions",
  "portfolio_url": "https://jane-doe-portfolio.com",
  "linkedin_url": "https://linkedin.com/in/janedoe",
  "attachments": []
}
```

### Send Networking Email
```http
POST /email/send-networking
Authorization: Bearer <token>
Content-Type: application/json

{
  "recruiter_id": "507f1f77bcf86cd799439011",
  "connection_type": "Professional Networking",
  "industry": "Technology",
  "company_name": "Tech Corp",
  "current_situation": "Currently working as a software developer",
  "field_of_interest": "Machine Learning and AI",
  "sender_name": "Jane Doe",
  "sender_title": "Software Developer",
  "sender_email": "jane.doe@email.com",
  "sender_phone": "+1-555-0123",
  "years_experience": 5,
  "field": "Software Development",
  "current_focus": "Full-stack development",
  "interests": "Machine learning, cloud computing",
  "discussion_topics": [
    "Industry trends in AI and ML",
    "Best practices for scalable architecture"
  ],
  "linkedin_url": "https://linkedin.com/in/janedoe",
  "calendar_link": "https://calendly.com/janedoe"
}
```

### Send Custom Template Email
```http
POST /email/send-custom-template
Authorization: Bearer <token>
Content-Type: application/json

{
  "recruiter_id": "507f1f77bcf86cd799439011",
  "template_name": "job_application.html",
  "subject": "Application for Senior Developer Position",
  "template_variables": {
    "recruiter_name": "John Smith",
    "position_title": "Senior Developer",
    "company_name": "Tech Corp"
  },
  "attachments": []
}
```

### Get Email Status
```http
GET /email/email-status/{message_id}
Authorization: Bearer <token>
```

### Get Email Thread
```http
GET /email/email-thread/{thread_id}
Authorization: Bearer <token>
```

### Search Emails
```http
GET /email/search-emails?query=from:recruiter@company.com&max_results=10
Authorization: Bearer <token>
```

### Get Available Templates
```http
GET /email/templates
Authorization: Bearer <token>
```

### Preview Template
```http
GET /email/preview-template/{template_name}
Authorization: Bearer <token>
```

---

## 🔌 WebSocket Endpoints

### Connect to Contact Log Stream
```javascript
// Frontend JavaScript example
const token = "your_jwt_token";
const userEmail = "user@example.com";

const ws = new WebSocket(`ws://localhost:8000/api/v1/ws/contact-logs/${userEmail}?token=${token}`);

ws.onopen = function(event) {
    console.log("WebSocket connected");
};

ws.onmessage = function(event) {
    const data = JSON.parse(event.data);
    
    switch(data.type) {
        case "connection_established":
            console.log("Connection established:", data.data);
            break;
        case "contact_log":
            console.log("New contact log:", data.data);
            // Update UI with new contact log entry
            updateContactLogUI(data.data);
            break;
        case "pong":
            console.log("Pong received:", data.data);
            break;
        case "connection_info":
            console.log("Connection info:", data.data);
            break;
    }
};

ws.onclose = function(event) {
    console.log("WebSocket disconnected:", event.code, event.reason);
};

// Send ping to keep connection alive
setInterval(() => {
    if (ws.readyState === WebSocket.OPEN) {
        ws.send(JSON.stringify({type: "ping"}));
    }
}, 30000);

// Get connection info
ws.send(JSON.stringify({type: "get_connection_info"}));
```

### WebSocket Status (HTTP)
```http
GET /ws/status
Authorization: Bearer <token>
```

### User WebSocket Status (HTTP)
```http
GET /ws/user-status/{user_email}
Authorization: Bearer <token>
```

---

## 📊 Response Format

All API responses follow a consistent format:

### Success Response
```json
{
  "success": true,
  "message": "Operation completed successfully",
  "data": {
    // Response data here
  },
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### Error Response
```json
{
  "success": false,
  "message": "Error description",
  "details": "Detailed error information",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

---

## 🎯 Frontend Integration Examples

### React Hook for WebSocket
```javascript
import { useState, useEffect, useRef } from 'react';

export const useContactLogWebSocket = (token, userEmail) => {
    const [isConnected, setIsConnected] = useState(false);
    const [contactLogs, setContactLogs] = useState([]);
    const wsRef = useRef(null);

    useEffect(() => {
        if (!token || !userEmail) return;

        const ws = new WebSocket(`ws://localhost:8000/api/v1/ws/contact-logs/${userEmail}?token=${token}`);
        wsRef.current = ws;

        ws.onopen = () => {
            setIsConnected(true);
            console.log('WebSocket connected');
        };

        ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            
            if (data.type === 'contact_log') {
                setContactLogs(prev => [...prev, data.data]);
            }
        };

        ws.onclose = () => {
            setIsConnected(false);
            console.log('WebSocket disconnected');
        };

        // Cleanup on unmount
        return () => {
            if (ws.readyState === WebSocket.OPEN) {
                ws.close();
            }
        };
    }, [token, userEmail]);

    return { isConnected, contactLogs };
};
```

### React Component Example
```jsx
import React, { useState, useEffect } from 'react';
import { useContactLogWebSocket } from './hooks/useContactLogWebSocket';

const ContactLogStream = ({ token, userEmail }) => {
    const { isConnected, contactLogs } = useContactLogWebSocket(token, userEmail);

    return (
        <div>
            <h3>Contact Log Stream</h3>
            <div className={`status ${isConnected ? 'connected' : 'disconnected'}`}>
                Status: {isConnected ? 'Connected' : 'Disconnected'}
            </div>
            
            <div className="contact-logs">
                {contactLogs.map((log, index) => (
                    <div key={index} className="log-entry">
                        <strong>{log.recruiter_name}</strong> - {log.status}
                        <small>{new Date(log.timestamp).toLocaleString()}</small>
                        {log.notes && <p>{log.notes}</p>}
                    </div>
                ))}
            </div>
        </div>
    );
};
```

### Vue.js Composition API Example
```javascript
import { ref, onMounted, onUnmounted } from 'vue';

export function useContactLogWebSocket(token, userEmail) {
    const isConnected = ref(false);
    const contactLogs = ref([]);
    let ws = null;

    const connect = () => {
        ws = new WebSocket(`ws://localhost:8000/api/v1/ws/contact-logs/${userEmail}?token=${token}`);

        ws.onopen = () => {
            isConnected.value = true;
            console.log('WebSocket connected');
        };

        ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            
            if (data.type === 'contact_log') {
                contactLogs.value.push(data.data);
            }
        };

        ws.onclose = () => {
            isConnected.value = false;
            console.log('WebSocket disconnected');
        };
    };

    onMounted(() => {
        if (token && userEmail) {
            connect();
        }
    });

    onUnmounted(() => {
        if (ws && ws.readyState === WebSocket.OPEN) {
            ws.close();
        }
    });

    return {
        isConnected,
        contactLogs
    };
}
```

---

## 🔧 Configuration

### Environment Variables (.env)
```env
# Database
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=recruiter_system

# JWT
SECRET_KEY=your-secret-key-here
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Server
HOST=0.0.0.0
PORT=8000
DEBUG=true

# Gmail API
GMAIL_CREDENTIALS_FILE=path/to/credentials.json
GMAIL_TOKEN_FILE=path/to/token.json
```

---

## 🚀 Deployment

### Docker
```bash
# Build image
docker build -t recruiter-api .

# Run container
docker run -p 8000:8000 recruiter-api
```

### Docker Compose
```bash
docker-compose up -d
```

---

## 📝 API Documentation

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
- **Health Check**: `http://localhost:8000/health`

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.