# EduTrack Pro

EduTrack Pro is a Smart Course Management System (CMS) designed to simplify academic administration, including course enrolment, assignment handling, and grading, for students, instructors, and administrators. 

Built with the Django web framework, EduTrack Pro provides a centralized, secure, and user-friendly digital platform for modern educational institutions.

## Features

- **🔐 Authentication & Role-Based Access**
  - Secure user registration, login, and logout.
  - Three distinct user roles: Student, Instructor, and Admin.
  
- **📚 Course Management**
  - Instructors can create, manage, and overview courses.
  - Students can easily browse and enrol in available active courses.
  - Support for uploading course materials and posting announcements.
  
- **📝 Assignments**
  - Instructors can create assignments with due dates, instructions, and max marks.
  - Students can submit files with comments and resubmit if necessary.
  
- **🏆 Grading System**
  - Instructors can evaluate submissions, assign marks, and provide written feedback.
  - Students have a dedicated dashboard to track their performance, showing marks and calculated letter grades.
  
- **🔔 Notifications**
  - Built-in alert system to notify users about new assignments, grades, enrollments, and announcements.

## Tech Stack

- **Backend:** Django (Python)
- **Database:** SQLite
- **Frontend:** HTML, CSS (Bootstrap 5), JavaScript (Django Templates)
- **Containerization:** Docker & Docker Compose
- **Hosting:** AWS (Ready for deployment)

## Getting Started Locally

### Prerequisites
- Python 3.10+
- Git

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/edutrack-pro.git
   cd edutrack-pro
   ```

2. **Create and activate a virtual environment:**
   ```bash
   # On Windows
   python -m venv venv
   .\venv\Scripts\activate
   
   # On macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run database migrations:**
   ```bash
   python manage.py migrate
   ```

5. **Create a superuser (Admin account):**
   ```bash
   python manage.py createsuperuser
   # Note: An initial admin account (admin / admin123) might already exist in your local db.sqlite3.
   ```

6. **Start the development server:**
   ```bash
   python manage.py runserver
   ```
   Open `http://127.0.0.1:8000/` in your browser.

## Running with Docker

Ensure Docker and Docker Compose are installed on your machine.

1. **Build and start the container:**
   ```bash
   docker-compose up --build -d
   ```
2. **Access the application:**
   The application will be running at `http://localhost:8000/`.
3. **Stop the container:**
   ```bash
   docker-compose down
   ```

## Default Accounts (If testing locally with provided DB)
- **Admin**: `admin` / `admin123`
