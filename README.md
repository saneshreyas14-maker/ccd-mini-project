# E-Learning Platform - Microservices Architecture

A complete E-Learning platform built with microservices architecture, featuring 5 Python backend services and a React frontend, fully containerized with Docker.

## 🏗️ Architecture

### Services
1. **Auth & User Service** (Port 5001) - JWT authentication, registration, login
2. **Course Catalog Service** (Port 5002) - Course management and metadata
3. **Content & Lesson Service** (Port 5003) - Lesson content and resources
4. **Enrollment & Progress Service** (Port 5004) - User enrollment and progress tracking
5. **Quiz & Assessment Service** (Port 5005) - Quizzes, questions, and submissions
6. **Frontend** (Port 3000) - React + Tailwind CSS UI

### Tech Stack
- **Backend**: Python 3.11, Flask, SQLite
- **Frontend**: React 18, Tailwind CSS, Vite, Axios
- **Containerization**: Docker, Docker Compose
- **Authentication**: JWT tokens
- **Database**: SQLite (isolated per service with persistent volumes)

## 📁 Project Structure

```
MINI-project/
├── docker-compose.yml
├── auth-service/
│   ├── app.py
│   ├── Dockerfile
│   └── requirements.txt
├── course-service/
│   ├── app.py
│   ├── Dockerfile
│   └── requirements.txt
├── content-service/
│   ├── app.py
│   ├── Dockerfile
│   └── requirements.txt
├── enrollment-service/
│   ├── app.py
│   ├── Dockerfile
│   └── requirements.txt
├── quiz-service/
│   ├── app.py
│   ├── Dockerfile
│   └── requirements.txt
└── frontend/
    ├── Dockerfile
    ├── package.json
    ├── vite.config.js
    ├── tailwind.config.js
    ├── index.html
    └── src/
        ├── App.jsx
        ├── main.jsx
        └── index.css
```

## 🚀 Quick Start

### Prerequisites
- Docker Desktop (Windows/Mac) or Docker Engine (Linux)
- Docker Compose

### Launch the Application

1. **Clone or navigate to the project directory**:
   ```bash
   cd "D:\3rd Year\CCD\MINI-project"
   ```

2. **Build and start all services**:
   ```bash
   docker compose up --build
   ```

3. **Access the application**:
   - Frontend: http://localhost:3000
   - Auth Service: http://localhost:5001
   - Course Service: http://localhost:5002
   - Content Service: http://localhost:5003
   - Enrollment Service: http://localhost:5004
   - Quiz Service: http://localhost:5005

### Stop the Application

```bash
docker compose down
```

To remove volumes (reset databases):
```bash
docker compose down -v
```

## 📱 User Workflow

1. **Register/Login** - Create an account or login
2. **Dashboard** - View enrolled and available courses
3. **Enroll** - Click "Enroll Now" on available courses
4. **Learn** - Access course lessons and mark them complete
5. **Track Progress** - Progress is automatically saved

## 🔑 Sample Data

The application comes pre-seeded with sample courses:
- Introduction to Python
- Web Development Fundamentals
- Data Structures and Algorithms
- Machine Learning Basics

## 🌐 API Endpoints

### Auth Service (5001)
- `POST /register` - Register new user
- `POST /login` - User login
- `POST /verify` - Verify JWT token
- `GET /profile/<user_id>` - Get user profile

### Course Service (5002)
- `GET /courses` - List all courses
- `GET /courses/<course_id>` - Get course details
- `POST /courses` - Create new course

### Content Service (5003)
- `GET /lessons/course/<course_id>` - Get course lessons
- `GET /lessons/<lesson_id>` - Get lesson details
- `POST /lessons` - Create new lesson

### Enrollment Service (5004)
- `POST /enrollments` - Enroll in course
- `GET /enrollments/user/<user_id>` - Get user enrollments
- `POST /progress` - Mark lesson complete
- `GET /progress/user/<user_id>/course/<course_id>` - Get course progress

### Quiz Service (5005)
- `GET /quizzes/course/<course_id>` - Get course quizzes
- `GET /quizzes/<quiz_id>` - Get quiz details
- `POST /submissions` - Submit quiz answers

## 🐳 Docker Configuration

### Networks
- `e-learning-network` - Custom bridge network for inter-service communication

### Volumes
- `auth-data` - Auth service SQLite database
- `course-data` - Course service SQLite database
- `content-data` - Content service SQLite database
- `enrollment-data` - Enrollment service SQLite database
- `quiz-data` - Quiz service SQLite database

## ☁️ AWS ECS/ECR Deployment Notes

This application is designed to be ECS-ready:

1. **Build and push images to ECR**:
   ```bash
   # Login to ECR
   aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com
   
   # Tag and push each service
   docker tag auth-service:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/auth-service:latest
   docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/auth-service:latest
   ```

2. **ECS Deployment Considerations**:
   - Replace SQLite with RDS (PostgreSQL/MySQL) for production
   - Use AWS Secrets Manager for JWT_SECRET
   - Configure Application Load Balancer for service routing
   - Use ECS Service Discovery for inter-service communication
   - Configure CloudWatch for logging and monitoring
   - Set up Auto Scaling for services

3. **Environment Variables**:
   - Update service URLs to use ECS service discovery names
   - Configure CORS origins for production domain
   - Set appropriate database connection strings

## 🛠️ Development

### Running Individual Services

For development, you can run services individually:

```bash
# Backend service
cd auth-service
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py

# Frontend
cd frontend
npm install
npm run dev
```

### Adding New Features

1. Update the respective service's `app.py`
2. Rebuild the Docker image
3. Restart the service with `docker compose up --build <service-name>`

## 📝 Notes

- All services use isolated SQLite databases with persistent Docker volumes
- JWT tokens expire after 7 days
- CORS is configured to accept requests from `http://localhost:3000`
- Sample data is automatically seeded on first run
- Services communicate via Docker network using service names

## 🔒 Security Considerations

For production deployment:
- Change `JWT_SECRET` environment variable
- Use HTTPS/TLS for all communications
- Implement rate limiting
- Add input validation and sanitization
- Use secure password hashing (consider bcrypt)
- Implement proper session management
- Add API authentication/authorization layers

## 📄 License

This project is for educational purposes.
