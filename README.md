                                           .Electronic Gadget Store.
python manage.py migratepython manage.py migratepython manage.py migrate# Real-Time E-Commerce Django Application

A full-featured e-commerce application with real-time updates using Django Channels and WebSockets.

## Features

- **User Authentication**: Registration, login, logout
- **Product Catalog**: Search, sort, pagination, categories
- **Shopping Cart**: Session-based cart with real-time updates
- **Order Management**: Order history, order details
- **Real-Time Features**:
  - Live cart updates across browser tabs
  - Real-time order notifications
  - Live inventory updates
  - Stock management
- **Inventory Management**: Stock tracking with automatic updates
- **Responsive Design**: Mobile-friendly interface

## Prerequisites

- Python 3.8+
- Git

## Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd ecommerce
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv venv
   venv\Scripts\activate  # On Windows
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations**:
   ```bash
   python manage.py migrate
   ```

5. **Populate sample data**:
   ```bash
   python manage.py populate_db
   ```

6. **Create superuser** (optional):
   ```bash
   python manage.py createsuperuser
   ```

7. **Collect static files**:
   ```bash
   python manage.py collectstatic
   ```

## Running the Application

**Start Django server**:
```bash
python manage.py runserver
```

**Access the application**:
- Main site: http://127.0.0.1:8000/
- Admin panel: http://127.0.0.1:8000/admin/

## Real-Time Features

### WebSocket Connections
- Cart updates: `ws://127.0.0.1:8000/ws/cart/{user_id}/`
- Notifications: `ws://127.0.0.1:8000/ws/notifications/{user_id}/`

### Real-Time Events
- **Cart Updates**: When items are added/removed from cart
- **Order Notifications**: When orders are placed
- **Inventory Updates**: When stock levels change

## Project Structure

```
ecommerce/
├── ecommerce/              # Main Django project
│   ├── settings.py        # Django settings with Channels config
│   ├── urls.py           # Main URL configuration
│   ├── asgi.py           # ASGI application for Channels
│   └── wsgi.py           # WSGI application
├── shop/                  # Main app
│   ├── models.py         # Product, Order, Cart models
│   ├── views.py          # All views with real-time features
│   ├── consumers.py      # WebSocket consumers
│   ├── routing.py        # WebSocket URL routing
│   ├── signals.py        # Real-time signal handlers
│   ├── cart.py           # Shopping cart functionality
│   └── forms.py          # Django forms
├── templates/            # HTML templates
├── static/               # CSS, JS files
└── manage.py            # Django management script
```

## Key Technologies

- **Django**: Web framework
- **Django Channels**: WebSocket support for real-time features
- **SQLite**: Development database (easily switchable to PostgreSQL)
- **In-Memory Channels**: Development message broker (easily switchable to Redis)
- **WebSockets**: Real-time communication
- **JavaScript**: Frontend real-time updates

## API Endpoints

### Products
- `GET /` - Product listing with search/sort/pagination
- `GET /category/<slug>/` - Products by category
- `GET /product/<id>/<slug>/` - Product detail

### Cart
- `GET /cart/` - View cart
- `POST /cart/add/<product_id>/` - Add to cart
- `POST /cart/remove/<product_id>/` - Remove from cart

### Orders
- `GET /checkout/` - Checkout page
- `GET /orders/` - Order history
- `GET /order/<order_id>/` - Order detail

### Authentication
- `GET /login/` - Login page
- `GET /register/` - Registration page
- `POST /logout/` - Logout

## Real-Time Implementation

### Backend (Django Channels)
- **Consumers**: Handle WebSocket connections
- **Signals**: Trigger real-time updates on model changes
- **Groups**: Broadcast messages to connected clients

### Frontend (JavaScript)
- **WebSocket Connection**: Automatic connection for authenticated users
- **Real-time Updates**: Live cart count, notifications, inventory alerts
- **Responsive Notifications**: Toast-style messages for user feedback

## Development

### Adding New Real-Time Features

1. Create a new consumer in `shop/consumers.py`
2. Add routing in `shop/routing.py`
3. Update JavaScript in `static/shop/js/realtime.js`
4. Add signal handlers in `shop/signals.py` if needed

### Database Schema

- **Product**: id, name, price, stock, category, etc.
- **Order**: user, shipping info, payment status
- **OrderItem**: order, product, quantity, price
- **Category**: name, slug

## Production Deployment

For production deployment:

1. Set `DEBUG = False` in settings.py
2. Configure proper database credentials
3. Use Daphne or similar ASGI server
4. Set up Redis cluster for scalability
5. Configure static file serving
6. Set up proper logging and monitoring

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License.