# 📱 Campus Lost & Found Portal

A full-stack web application that helps students report lost and found items on campus, with automatic matching and notifications to reunite belongings with their owners.

## 🌟 Features

- **User Authentication**: Secure signup, login, and session management
- **Report Lost Items**: Detailed forms with image upload support
- **Report Found Items**: Easy reporting with location tracking
- **Smart Matching**: Automatic text-based matching algorithm
- **Real-time Notifications**: Dashboard alerts for potential matches
- **Responsive Design**: Works perfectly on desktop, tablet, and mobile
- **Image Support**: Upload photos to help identify items
- **User Dashboard**: Manage reports, view matches, and track status
- **Search & Browse**: Find items across the entire campus database

## 🛠️ Technology Stack

### Backend
- **Flask** - Python web framework
- **SQLAlchemy** - Database ORM
- **Flask-Login** - User authentication
- **Flask-WTF** - Form handling and validation
- **PostgreSQL/SQLite** - Database
- **Pillow** - Image processing

### Frontend
- **HTML5 & CSS3** - Modern web standards
- **JavaScript** - Interactive functionality
- **Responsive Design** - Mobile-first approach
- **Custom CSS** - Clean, professional styling

## 📋 Prerequisites

- Python 3.8 or higher
- pip (Python package installer)
- Git

## 🚀 Quick Start

### 1. Clone the Repository
```bash
git clone <repository-url>
cd campus-lost-found-portal
```

### 2. Set Up Virtual Environment (Recommended)
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Initialize Database
```bash
flask init-db
```

### 5. Create Sample Data (Optional)
```bash
flask create-sample-data
```

### 6. Run the Application
```bash
flask run
```

The application will be available at `http://localhost:5000`

## 📊 Database Schema

### Users Table
- `id` - Primary key
- `name` - User's full name
- `email` - University email (unique)
- `password_hash` - Encrypted password
- `created_at` - Registration timestamp
- `is_active` - Account status

### Lost Items Table
- `id` - Primary key
- `name` - Item name
- `description` - Detailed description
- `date_lost` - When item was lost
- `location` - Where item was lost
- `image_filename` - Optional image file
- `status` - active, found, closed
- `user_id` - Foreign key to Users
- `created_at`, `updated_at` - Timestamps

### Found Items Table
- `id` - Primary key
- `name` - Item name
- `description` - Detailed description
- `date_found` - When item was found
- `location` - Where item is located
- `image_filename` - Optional image file
- `status` - available, claimed, returned
- `user_id` - Foreign key to Users
- `created_at`, `updated_at` - Timestamps

### Matches Table
- `id` - Primary key
- `lost_item_id` - Foreign key to Lost Items
- `found_item_id` - Foreign key to Found Items
- `similarity_score` - Matching confidence (0.0-1.0)
- `status` - pending, confirmed, rejected
- `created_at`, `updated_at` - Timestamps

## 🤖 Matching Algorithm

The application uses a smart matching system that:

1. **Text Normalization**: Converts text to lowercase, removes special characters
2. **Similarity Calculation**: Uses sequence matching for item names and descriptions
3. **Keyword Overlap**: Analyzes common words between items
4. **Weighted Scoring**: Combines name similarity (60%) and description similarity (40%)
5. **Threshold Filtering**: Only shows matches with >30% confidence
6. **Automatic Creation**: Creates match records when items are reported

## 🔧 Configuration

### Environment Variables (.env file)
```bash
SECRET_KEY=your-secret-key-here
FLASK_APP=run.py
FLASK_ENV=development
DATABASE_URL=sqlite:///campus_lost_found.db
UPLOAD_FOLDER=app/static/uploads
MAX_CONTENT_LENGTH=16777216
```

### Database Configuration
- **Development**: SQLite database (default)
- **Production**: PostgreSQL (recommended)

To use PostgreSQL:
```bash
pip install psycopg2-binary
```
Update DATABASE_URL:
```bash
DATABASE_URL=postgresql://username:password@localhost/campus_lost_found
```

## 📱 Usage Guide

### For Students Who Lost Items:
1. **Create Account**: Sign up with your university email
2. **Report Lost Item**: Provide detailed description, location, date
3. **Upload Photo**: Add image if available (highly recommended)
4. **Check Dashboard**: Monitor for potential matches
5. **Review Matches**: Confirm or reject potential matches
6. **Coordinate Return**: Contact finder when match is confirmed

### For Students Who Found Items:
1. **Create Account**: Sign up with your university email
2. **Report Found Item**: Describe item and current location
3. **Upload Photo**: Add image to help identification
4. **Check Dashboard**: See potential matches with lost items
5. **Confirm Matches**: Verify if found item matches lost reports
6. **Coordinate Return**: Arrange safe return with owner

### For Administrators:
- Monitor system usage through database queries
- Moderate reports if needed
- Export statistics for campus reporting

## 🛡️ Security Features

- **Password Hashing**: Secure password storage using Werkzeug
- **Session Management**: Flask-Login handles user sessions
- **CSRF Protection**: Forms protected against cross-site request forgery
- **File Upload Validation**: Image type and size restrictions
- **Input Sanitization**: All user inputs are validated and sanitized

## 📂 Project Structure

```
campus-lost-found-portal/
├── app/
│   ├── __init__.py           # Application factory
│   ├── models.py             # Database models
│   ├── forms.py              # WTForms definitions
│   ├── utils.py              # Utility functions
│   ├── auth/                 # Authentication blueprint
│   ├── items/                # Items management blueprint
│   ├── main/                 # Main application routes
│   ├── static/               # CSS, JS, images
│   │   ├── css/
│   │   ├── js/
│   │   ├── img/
│   │   └── uploads/          # User uploaded images
│   └── templates/            # Jinja2 templates
├── instance/                 # Instance-specific files
├── migrations/               # Database migrations
├── tests/                    # Unit tests
├── config.py                 # Configuration settings
├── run.py                   # Application entry point
├── requirements.txt         # Python dependencies
├── .env                     # Environment variables
└── README.md               # This file
```

## 🧪 Testing

### Run Tests
```bash
python -m pytest tests/
```

### Test Coverage
```bash
pip install coverage
coverage run -m pytest
coverage report
```

## 🚀 Deployment

### Local Development
```bash
export FLASK_ENV=development
flask run --debug
```

### Production Deployment
1. Set environment variables for production
2. Use PostgreSQL database
3. Configure web server (nginx + gunicorn)
4. Set up SSL certificates
5. Configure file upload limits
6. Set up backup procedures

### Environment Setup
```bash
export FLASK_ENV=production
export DATABASE_URL=postgresql://user:pass@host/db
export SECRET_KEY=production-secret-key
```

## 🔄 API Endpoints

### Authentication
- `GET/POST /auth/login` - User login
- `GET/POST /auth/register` - User registration
- `GET /auth/logout` - User logout

### Items Management
- `GET/POST /items/report-lost` - Report lost item
- `GET/POST /items/report-found` - Report found item
- `GET /items/lost/<id>` - View lost item details
- `GET /items/found/<id>` - View found item details
- `POST /items/update-lost-status/<id>` - Update lost item status
- `POST /items/update-found-status/<id>` - Update found item status
- `POST /items/delete-lost/<id>` - Delete lost item
- `POST /items/delete-found/<id>` - Delete found item

### Main Application
- `GET /` - Home page
- `GET /dashboard` - User dashboard
- `GET /browse` - Browse all items
- `GET /search` - Search items
- `GET /about` - About page

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-feature`)
3. Commit your changes (`git commit -am 'Add new feature'`)
4. Push to the branch (`git push origin feature/new-feature`)
5. Create a Pull Request

## 📝 Sample Data

The application includes sample data creation:
- 2 test users (john@university.edu, jane@university.edu)
- Sample lost and found items
- Example matches

**Demo Credentials:**
- Email: `john@university.edu` / Password: `password123`
- Email: `jane@university.edu` / Password: `password123`

## 🐛 Troubleshooting

### Common Issues

**Database Issues:**
```bash
flask init-db --drop-first  # Reset database
```

**File Upload Issues:**
- Check upload folder permissions
- Verify file size limits
- Ensure supported image formats

**Matching Not Working:**
- Check similarity threshold settings
- Verify text normalization
- Review algorithm parameters

**Performance Issues:**
- Enable database indexing
- Optimize image sizes
- Consider caching for frequent queries

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙋‍♂️ Support

For support and questions:
- Check the documentation above
- Review the troubleshooting section
- Create an issue in the repository
- Contact the development team

## 🎯 Future Enhancements

- Email notifications for matches
- Mobile app development
- Integration with campus security systems
- Advanced search filters
- Geolocation features
- Multi-campus support
- Analytics dashboard
- API for third-party integrations

---

**Built with ❤️ for campus communities everywhere!**