# NIVORA frontend

React + Vite storefront for the ecommerce_02 FastAPI backend.

## Run
1. Open this folder in a terminal.
2. Run `npm install`.
3. Copy `.env.example` to `.env` and set `VITE_API_URL`.
4. Run `npm run dev`.

## Backend integration
All endpoint paths and request payload assumptions are centralized in `src/services/api.js`.
Review that file against `ecommerce_02/backend/main.py` before relying on live data.
The UI has graceful fallback demo products when the API is unavailable; demo data is not saved to your database.

## Product images
The API returns paths such as `/static/products/male/summer/classic_white_tshirt.jpg`.
The frontend resolves relative image paths against `VITE_API_URL`.

## Razorpay
Checkout currently creates an order through the backend and expects the backend to return Razorpay checkout fields.
Set `VITE_ENABLE_RAZORPAY=true` only after configuring and verifying your backend payment contract and loading the official Razorpay checkout script.
