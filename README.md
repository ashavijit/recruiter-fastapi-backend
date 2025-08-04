# Recruiter Email System

A production-ready FastAPI backend for managing recruiter communications and automated follow-ups.

## 🚀 Features

- **User Authentication**: JWT-based authentication with secure password hashing
- **Recruiter Management**: CRUD operations for recruiter profiles
- **Email System**: Send personalized emails with attachments
- **Automated Follow-ups**: Scheduled follow-up emails using APScheduler
- **Contact Logging**: Track all communication history
- **Filtering**: Advanced filtering for recruiters (follow-up due, max follow-ups reached, etc.)
- **MongoDB Integration**: Async MongoDB operations with Motor
- **Docker Support**: Easy deployment with Docker and Docker Compose

## 🏗️ Architecture

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Frontend  │───▶│   FastAPI   │───▶│   MongoDB   │
│  (Next.js)  │    │   Backend   │    │  Database   │
└─────────────┘    └─────────────┘    └─────────────┘
                          │
                          ▼
                   ┌─────────────┐
                   │ APScheduler │
                   │ Background  │
                   │   Jobs      │
                   └─────────────┘
```

## 📋 Prerequisites

- Python 3.11+
- MongoDB 6.0+
- Docker & Docker Compose (optional)

## 🛠️ Installation

### Option 1: Local Development

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd recruiter-fastapi-backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

5. **Start MongoDB**
   ```bash
   # Install MongoDB locally or use Docker
   docker run -d -p 27017:27017 --name mongodb mongo:6.0
   ```

6. **Run the application**
   ```bash
   python main.py
   ```

### Option 2: Docker Deployment

1. **Clone and navigate to the project**
   ```bash
   git clone <repository-url>
   cd recruiter-fastapi-backend
   ```

2. **Set up environment variables**
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

3. **Start with Docker Compose**
   ```bash
   docker-compose up -d
   ```

## ⚙️ Configuration

Create a `.env` file with the following variables:

```env
# Database Configuration
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=recruiter_system

# JWT Configuration
SECRET_KEY=your-secret-key-here-make-it-long-and-secure
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Email Configuration
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
EMAIL_FROM=your-email@gmail.com

# Application Configuration
DEBUG=True
HOST=0.0.0.0
PORT=8000
```

## 📚 API Documentation

Once the application is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Authentication Endpoints

- `POST /api/v1/auth/signup` - Create a new user account
- `POST /api/v1/auth/login` - Authenticate user and get access token

### Recruiter Endpoints

- `POST /api/v1/recruiter/add-recruiter` - Add a new recruiter
- `GET /api/v1/recruiter/get-recruiters` - Get all recruiters with filters
- `GET /api/v1/recruiter/recruiter/{id}` - Get specific recruiter
- `PUT /api/v1/recruiter/update-recruiter/{id}` - Update recruiter
- `DELETE /api/v1/recruiter/delete-recruiter/{id}` - Delete recruiter

### Email Endpoints

- `POST /api/v1/email/send-email` - Send email to recruiter
- `POST /api/v1/email/send-follow-up` - Send follow-up email

## 🔧 Usage Examples

### 1. User Registration
```bash
curl -X POST "http://localhost:8000/api/v1/auth/signup" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "securepassword123"
  }'
```

### 2. User Login
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "securepassword123"
  }'
```

### 3. Add Recruiter
```bash
curl -X POST "http://localhost:8000/api/v1/recruiter/add-recruiter" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@company.com",
    "position": "HR Manager",
    "company": "Tech Corp",
    "notes": "Contacted via LinkedIn",
    "follow_up_interval": 7,
    "max_follow_ups": 3
  }'
```

### 4. Send Email
```bash
curl -X POST "http://localhost:8000/api/v1/email/send-email" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "recruiter_id": "RECRUITER_ID",
    "subject": "Application for Software Engineer Position",
    "body": "Dear John, I am writing to express my interest...",
    "attachments": ["resume.pdf", "cover_letter.pdf"]
  }'
```

## 🔄 Automated Follow-ups

The system automatically sends follow-up emails to recruiters based on their configured intervals. The scheduler runs daily at 9:00 AM and:

1. Identifies recruiters due for follow-up
2. Sends personalized follow-up emails
3. Updates follow-up counters and logs
4. Respects maximum follow-up limits

## 📊 Database Schema

### Users Collection
```json
{
  "_id": ObjectId,
  "email": "user@example.com",
  "hashed_password": "hashed_password_string",
  "created_at": ISODate
}
```

### Recruiters Collection
```json
{
  "_id": ObjectId,
  "user_email": "user@example.com",
  "name": "John Doe",
  "email": "john@company.com",
  "position": "HR Manager",
  "company": "Tech Corp",
  "notes": "Contacted via LinkedIn",
  "follow_up_interval": 7,
  "max_follow_ups": 3,
  "last_follow_up": ISODate,
  "follow_ups_sent": 1,
  "contact_log": [
    {
      "timestamp": ISODate,
      "status": "email_sent",
      "notes": "Initial application sent"
    }
  ],
  "created_at": ISODate,
  "updated_at": ISODate
}
```

## 🧪 Testing

Run the application and test the endpoints using the interactive API documentation at `http://localhost:8000/docs`.

## 🚀 Deployment

### Production Considerations

1. **Environment Variables**: Use proper secrets management
2. **CORS**: Configure CORS origins for your frontend domain
3. **Rate Limiting**: Implement rate limiting for production
4. **SSL/TLS**: Use HTTPS in production
5. **Monitoring**: Add logging and monitoring
6. **Backup**: Set up MongoDB backups

### Docker Production Deployment

```bash
# Build production image
docker build -t recruiter-system:latest .

# Run with production environment
docker run -d \
  -p 8000:8000 \
  --env-file .env.prod \
  --name recruiter-system \
  recruiter-system:latest
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions, please open an issue in the repository.