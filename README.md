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
- Razorpay Webhooks

### Background Tasks
- Celery
- Redis / Memurai
- Gmail SMTP

### Development & Tunneling
- Ngrok (for exposing the local backend to Razorpay webhooks)

## Features

- User registration and login
- Secure authentication using Supabase
- Product listing and product details
- Product filtering by gender, season, and category
- Product search and sorting
- Product pagination
- Shopping cart management
- Checkout and online payments using Razorpay
- Payment status verification
- Automatic payment status updates using Razorpay Webhooks
- Refund processing and refund status tracking
- Order creation and order tracking
- Admin-only product and category management
- Password reset using Supabase
- Background email notifications using Celery
- Responsive user interface

## Project Structure

```text
│
├── backend/
│   ├── authFiles/
│   ├── database/
│   ├── migrations/
│   ├── PydanticModel/
│   ├── tasks/
│   │
│   ├── alembic.ini
│   ├── celery_config.py
│   ├── emailService.py
│   ├── main.py
│   ├── migrate_to_supabase.py
│   ├── passwordResetUtils.py
│   └── paymentConfig.py
│
├── frontend/
│   ├── src/
│   ├── .env.example
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json
│   ├── README.md
│   └── vite.config.js
│
├── static/
│   └── products/
│       ├── accessories/
│       ├── female/
│       └── male/
│
├── .env
├── .gitignore
├── README.md
├── requirements.txt
└── seed_products.py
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
RAZORPAY_WEBHOOK_SECRET=

EMAIL_ADDRESS=
GMAIL_APP_PASSWORD=
```

**Important:** `RAZORPAY_WEBHOOK_SECRET` is the webhook secret configured in the Razorpay Dashboard. It is different from `RAZORPAY_KEY_SECRET`.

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

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

### 6. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend:

http://localhost:5173

## Razorpay Payment Integration

NIVORA uses Razorpay for online payments.

Configure your Razorpay test or live API credentials in `.env` before using payment features.

### Payment Events

NIVORA uses Razorpay Webhooks to receive payment and refund status updates automatically.

The following webhook events are handled:

| Webhook Event | Description | Database Status |
|---|---|---|
| `payment.captured` | Payment successfully captured | `Paid` |
| `payment.failed` | Payment failed | `Failed` |
| `refund.processed` | Refund successfully processed | `Refunded` |
| `refund.failed` | Refund processing failed | `Refund Failed` |

The backend verifies the Razorpay webhook signature using HMAC-SHA256 before processing events.

The webhook endpoint is:

```text
POST /payments/webhook
```

### Ngrok Setup for Local Webhook Testing

Razorpay cannot directly access a backend running on `localhost`. Ngrok creates a public HTTPS URL that forwards requests to the local FastAPI server.

**Step 1: Start the FastAPI backend**

Open the first terminal from the project parent directory:

```bash
uvicorn ecommerce_02.backend.main:app --reload
```

**Step 2: Start Ngrok**

Open a second terminal:

```bash
ngrok http 8000
```

Ngrok generates a public HTTPS forwarding URL similar to:

```text
https://your-ngrok-url.ngrok-free.dev
```

**Step 3: Configure the Razorpay Webhook**

Open Razorpay Dashboard:

1. Navigate to **Account & Settings → Webhooks**.
2. Add a webhook URL using your current Ngrok HTTPS URL:

```text
https://your-ngrok-url.ngrok-free.dev/payments/webhook
```

3. Configure a webhook secret.
4. Add the following events:
   - `payment.captured`
   - `payment.failed`
   - `refund.processed`
   - `refund.failed`
5. Save the webhook configuration and ensure its status is enabled.

**Step 4: Configure the Webhook Secret**

Add the same webhook secret configured in Razorpay Dashboard to your project `.env` file:

```env
RAZORPAY_WEBHOOK_SECRET=your_webhook_secret
```

Restart the FastAPI backend after changing environment variables.

**Step 5: Test Webhook Delivery**

- Keep both FastAPI and Ngrok running.
- Complete a test payment or initiate a test refund.
- Check webhook delivery logs in the Razorpay Dashboard.
- Check incoming requests through the Ngrok inspection interface:

http://127.0.0.1:4040

- Verify that the webhook returns a successful HTTP `2xx` response.
- Verify the corresponding payment status in the database.

**Note:** Ngrok's free URL may change when a new tunnel is started. If it changes, update the webhook URL in the Razorpay Dashboard.

### Production Webhook Configuration

After deploying the FastAPI backend, Ngrok is no longer required.

Configure the Razorpay webhook using the deployed backend URL:

```text
https://your-backend-domain.com/payments/webhook
```

Keep the same webhook event configuration and securely configure `RAZORPAY_WEBHOOK_SECRET` in the production environment.

## Background Worker Setup

Start Redis-compatible Memurai locally and run the Celery worker from the project parent directory:

```bash
celery -A ecommerce_02.backend.celery_config:celery_app worker --pool=solo --loglevel=info
```

## Security

- Environment variables are used for sensitive configuration.
- `.env` and other secret files are excluded from Git.
- Authentication tokens are verified by the backend.
- Admin routes require admin authorization.
- Razorpay webhook signatures are verified before processing events.
- Payment and refund status updates are handled through verified webhook events.
- API credentials and webhook secrets must never be exposed publicly.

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
