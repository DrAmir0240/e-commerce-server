# E-Commerce Backend API

A comprehensive Django REST Framework backend for an e-commerce website with React frontend. This backend provides fully dynamic content, JWT authentication, and complete admin/customer management functionality.

## Features

- **JWT Authentication**: Secure user authentication with JWT tokens
- **Dynamic Content**: Banners, products, categories, navigation, footer, and About Us sections
- **Product Management**: Full CRUD operations for products with image galleries
- **Shopping Cart**: Complete cart management with quantity updates
- **Order Processing**: Order creation, status tracking, and transaction management
- **Customer Dashboard**: Profile management, order history, transactions, and balance
- **Admin Dashboard**: Complete admin panel for managing all entities
- **API Documentation**: Auto-generated Swagger/OpenAPI documentation
- **Search & Filters**: Product search and category filtering

## Technology Stack

- Django 4.2.7
- Django REST Framework 3.14.0
- JWT Authentication (djangorestframework-simplejwt)
- drf-spectacular (Swagger/OpenAPI)
- django-filter (for advanced filtering)
- Pillow (for image handling)

## Installation

1. **Clone the repository** (or navigate to the project directory)

2. **Create a virtual environment**:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Run migrations**:
```bash
python manage.py makemigrations
python manage.py migrate
```

5. **Create a superuser** (for admin access):
```bash
python manage.py createsuperuser
```

6. **Run the development server**:
```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000/`

## API Documentation

Once the server is running, access the interactive API documentation:

- **Swagger UI**: http://localhost:8000/api/docs/
- **ReDoc**: http://localhost:8000/api/redoc/
- **OpenAPI Schema**: http://localhost:8000/api/schema/

## API Endpoints

### Authentication (`/api/auth/`)
- `POST /api/auth/register/` - User registration
- `POST /api/auth/login/` - User login (JWT token)
- `POST /api/auth/refresh/` - Refresh JWT token
- `GET /api/auth/profile/` - Get user profile
- `PUT /api/auth/profile/update/` - Update user profile
- `POST /api/auth/change-password/` - Change password

### Store (`/api/`)
- `GET /api/categories/` - List all categories
- `GET /api/products/` - List all products (with filters and search)
- `GET /api/products/{id}/` - Get product details with image gallery
- `GET /api/products/bestsellers/` - Get top 4 best-selling products
- `GET /api/products/newest/` - Get top 4 newest products
- `GET /api/banners/` - List all active banners
- `GET /api/navigation/` - Get navigation items
- `GET /api/footer/info/` - Get footer information
- `GET /api/about/content/` - Get About Us content

### Cart (`/api/orders/`)
- `GET /api/orders/cart/` - Get user's cart
- `POST /api/orders/cart/items/` - Add item to cart
- `PUT /api/orders/cart/items/` - Update cart item quantity
- `DELETE /api/orders/cart/items/` - Remove item from cart
- `DELETE /api/orders/cart/clear/` - Clear entire cart

### Orders (`/api/orders/`)
- `POST /api/orders/orders/` - Create order from cart
- `GET /api/orders/orders/` - List user's orders
- `GET /api/orders/orders/{id}/` - Get order details
- `PATCH /api/orders/orders/{id}/update_status/` - Update order status (Admin)
- `GET /api/orders/transactions/` - List user's transactions

### Admin Endpoints
- `GET /api/auth/admin/users/` - List all users
- `GET /api/auth/admin/users/customers/` - List all customers
- `GET /api/auth/admin/users/admins/` - List all admins
- `PATCH /api/auth/admin/users/{id}/update_balance/` - Update user balance
- `GET /api/admin/products/` - List all products (Admin)
- `PATCH /api/admin/products/{id}/update_stock/` - Update product stock
- `GET /api/admin/categories/` - List all categories (Admin)

## Project Structure

```
e-commerce-server/
├── apps/
│   ├── accounts/          # User management and authentication
│   ├── store/             # Products, categories, banners, etc.
│   └── orders/            # Cart, orders, transactions
├── ecommerce/             # Main project settings
├── manage.py
├── requirements.txt
└── README.md
```

## Models

### User Model
- Custom user model with roles (customer/admin)
- Balance tracking
- Profile information (phone, address)

### Store Models
- **Category**: Product categories
- **Product**: Products with pricing, stock, and metadata
- **ProductImage**: Image gallery for products
- **Banner**: Home page banners
- **NavigationItem**: Navigation menu items
- **Footer**: Footer contact information
- **AboutUs**: About Us section content

### Order Models
- **Cart**: User shopping cart
- **CartItem**: Individual cart items
- **Order**: Customer orders
- **OrderItem**: Order line items
- **Transaction**: Payment/refund transactions

## Usage Examples

### Register a User
```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "securepassword123",
    "password2": "securepassword123",
    "first_name": "John",
    "last_name": "Doe"
  }'
```

### Login
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "password": "securepassword123"
  }'
```

### Get Products (with search)
```bash
curl http://localhost:8000/api/products/?search=laptop
```

### Add to Cart
```bash
curl -X POST http://localhost:8000/api/orders/cart/items/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "product_id": 1,
    "quantity": 2
  }'
```

### Create Order
```bash
curl -X POST http://localhost:8000/api/orders/orders/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "shipping_address": "123 Main St, City, Country",
    "phone": "+1234567890",
    "notes": "Please deliver in the morning"
  }'
```

## Admin Access

Access the Django admin panel at `http://localhost:8000/admin/` using the superuser credentials created during setup.

## Configuration

Key settings in `ecommerce/settings.py`:
- **JWT Token Lifetime**: 1 day (access), 7 days (refresh)
- **CORS**: Configured for React frontend on localhost:3000
- **Media Files**: Served from `/media/` directory
- **Pagination**: 20 items per page

## Development

### Running Tests
```bash
python manage.py test
```

### Creating Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Collecting Static Files
```bash
python manage.py collectstatic
```

## Notes

- The backend uses SQLite by default (for development)
- For production, configure a proper database (PostgreSQL recommended)
- Update `SECRET_KEY` and `DEBUG` settings for production
- Configure proper CORS origins for production
- Set up proper media file storage (AWS S3, etc.) for production

## License

This project is open source and available for use.

