# NIVORA – E-Commerce Website

NIVORA is a full-stack e-commerce web application built using **React, FastAPI, and PostgreSQL**. It provides a shopping experience with user authentication, product browsing, cart management, secure online payments, and order tracking.

## Tech Stack

### Frontend
- React.js
- Vite
- JavaScript
- Axios
- React Router

### Backend
- Python
- FastAPI
- SQLAlchemy
- Pydantic
- PostgreSQL
- Alembic

### Authentication & Payments
- Supabase Authentication
- JWT-based access token verification
- Razorpay Payment Gateway

### Background Tasks
- Celery
- Redis / Memurai
- Gmail SMTP

## Features

- User registration and login
- Secure authentication using Supabase
- Product listing and product details
- Product filtering by gender, season, and category
- Product search and sorting
- Product pagination
- Shopping cart management
- Checkout and online payments using Razorpay
- Order creation and order tracking
- Admin-only product and category management
- Password reset using Supabase
- Background email notifications using Celery
- Responsive user interface

## Project Structure

```text
ecommerce_02/
│
├── backend/
│   ├── authFiles/
│   ├── migrations/
│   ├── tasks/
│   ├── main.py
│   ├── models.py
│   ├── database.py
│   ├── celery_config.py
│   └── paymentConfig.py
│
├── frontend/
│   ├── public/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
│
├── static/
│   └── products/
│
├── seed_products.py
├── requirements.txt
├── .env.example
└── .gitignore
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/yuvrajgusain01/NIVORA-Ecommerce.git
cd NIVORA-Ecommerce
```

### 2. Backend Setup

Create and activate a virtual environment:

```powershell
python -m venv myenv
.\myenv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Environment Variables

Create a `.env` file in the project root.

Configure the following variables using your own credentials:

```env
DATABASE_URL=
SECRET_KEY=

SUPABASE_URL=
SUPABASE_PUBLISHABLE_KEY=

RAZORPAY_KEY_ID=
RAZORPAY_KEY_SECRET=

EMAIL_ADDRESS=
GMAIL_APP_PASSWORD=
```

Never commit your actual `.env` file or expose secret credentials.

### 4. Database Migration

Apply database migrations:

```bash
alembic -c ecommerce_02/backend/alembic.ini upgrade head
```

Run the product seeding script if you want to populate the database:

```bash
python -m ecommerce_02.seed_products
```

### 5. Start the Backend

From the directory containing `ecommerce_02`, run:

```bash
uvicorn ecommerce_02.backend.main:app --reload
```

Backend API:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### 6. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend:

`http://localhost:5173`

## Background Worker Setup

Start Redis-compatible Memurai locally and run the Celery worker from the project parent directory:

```bash
celery -A ecommerce_02.backend.celery_config:celery_app worker --pool=solo --loglevel=info
```

## Payment Integration

NIVORA uses Razorpay for online payments. Configure your Razorpay test or live API credentials in `.env` before using payment features.

## Security

- Environment variables are used for sensitive configuration.
- `.env` and other secret files are excluded from Git.
- Authentication tokens are verified by the backend.
- Admin routes require admin authorization.

## Future Improvements

- Product reviews and ratings
- Wishlist functionality
- Advanced analytics dashboard
- Improved order notifications
- Deployment and CI/CD automation

## Author

Developed as a full-stack e-commerce project using React and FastAPI.

---

**NIVORA – Your Style, Your Choice.**
