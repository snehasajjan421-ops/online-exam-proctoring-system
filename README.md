# Online Exam Proctoring System

A comprehensive AI-powered online exam proctoring system built with Django, featuring real-time monitoring, face detection, and security measures.

## Features

- **User Roles**: Admin, Examiner, Student with role-based access
- **Authentication**: Secure login with JWT-like session auth
- **Exam Management**: Create, schedule, and assign exams with MCQ and subjective questions
- **Student Interface**: Fullscreen exam mode with timer and auto-submit
- **AI Proctoring**: Face detection, eye tracking, head pose estimation, multiple face detection, object detection
- **Live Dashboard**: Real-time monitoring with alerts
- **Logging & Reports**: Violation logs with timestamps, PDF reports
- **Security**: Disable right-click, prevent tab switching, secure APIs
- **WebSockets**: Real-time communication for alerts
- **Deployment**: Docker setup for easy deployment

## Tech Stack

- **Backend**: Django with Django Channels
- **Database**: PostgreSQL (Docker) / SQLite (dev)
- **AI/ML**: OpenCV, MediaPipe, TensorFlow
- **Frontend**: HTML, CSS, JavaScript
- **Real-time**: WebSockets
- **Deployment**: Docker, Docker Compose

## Installation

### Local Development

1. **Clone the repository**
   ```bash
   git clone <repo-url>
   cd online-exam-proctoring-system
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   # source venv/bin/activate  # Linux/Mac
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Database setup**
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

5. **Seed sample data**
   ```bash
   python manage.py seed_sample_data
   ```

6. **Run the server**
   ```bash
   python manage.py runserver
   ```

6. **Access the application**
   - Open http://127.0.0.1:8000
   - Admin: http://127.0.0.1:8000/admin

### Docker Deployment

1. **Build and run with Docker Compose**
   ```bash
   docker-compose up --build
   ```

2. **Access the application**
   - Web: http://localhost:8000

## Usage

### Creating Users and Exams

1. Login as admin
2. Create examiners and students
3. Examiners can create exams and assign to students

### Taking Exams

1. Students login and see assigned exams
2. Click to take exam - enters fullscreen mode
3. AI proctoring runs in background (run separately)

### AI Proctoring

To run AI proctoring for a session:

```bash
python ai_module/proctoring_ai.py <session_id>
```

This will open webcam and monitor for violations.

### Monitoring

Examiners can view live dashboard at `/proctoring/dashboard/<session_id>/`

## Project Structure

```
online-exam-proctoring-system/
├── manage.py
├── proctoring_system/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── users/
│   ├── models.py
│   ├── views.py
│   └── ...
├── exams/
│   ├── models.py
│   ├── views.py
│   └── ...
├── proctoring/
│   ├── models.py
│   ├── consumers.py
│   └── ...
├── ai_module/
│   └── proctoring_ai.py
├── templates/
├── static/
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## Sample Data

After setup, create:

- Admin user
- Examiner user
- Student users
- Sample exam with questions

## Security Features

- Fullscreen mode
- Disabled right-click and dev tools
- Tab switching detection
- Webcam monitoring
- Face verification

## API Endpoints

- `/api/` - API root
- `/admin/` - Django admin
- `/login/` - User login
- `/register/` - User registration

## Contributing

1. Fork the repo
2. Create feature branch
3. Commit changes
4. Push and create PR

## License

MIT License