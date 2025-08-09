# Overview

This is a Flask-based Arabic financial investment platform that provides a VIP investment system with multi-level referrals, daily check-ins, gift codes, and comprehensive administrative management. The application operates as a tiered investment platform where users can purchase VIP products, earn daily income, and receive commissions from referrals.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Backend Architecture
- **Framework**: Flask (Python web framework) with session-based authentication
- **Data Storage**: JSON file-based storage system with separate files for users, transactions, gift codes, and used payment codes
- **Authentication**: Session management using Flask sessions with werkzeug password hashing
- **Security**: Phone number validation, captcha generation, and secure password storage

### Frontend Architecture
- **UI Framework**: Bootstrap 5 RTL (Right-to-Left) with custom CSS styling
- **Language**: Arabic interface with RTL layout optimization
- **Design**: Mobile-first responsive design optimized for max-width 450px
- **Icons**: Font Awesome 6.4.0 for consistent iconography
- **Interactivity**: Vanilla JavaScript for countdown timers, form validation, and dynamic content

### Core Features
- **VIP Investment System**: Three-tier VIP levels (VIP 1-3) with different pricing, duration, and daily returns
- **Multi-level Referral Program**: Two-level commission structure for user referrals
- **Daily Check-in System**: Users receive daily bonuses for platform engagement
- **Gift Code System**: Admin-created promotional codes for user rewards
- **Transaction Management**: Complete deposit, withdrawal, and transaction history tracking with 10% withdrawal fee
- **Order Management**: Automatic progress tracking with countdown timers and completion status
- **Welcome Modal System**: Database-persistent welcome message for new users with dismissal functionality

### Data Architecture
- **Users Data**: User profiles, authentication, VIP levels, balances, and referral trees
- **Transactions**: Complete transaction history with type categorization and status tracking
- **Gift Codes**: Admin-managed promotional codes with usage tracking
- **Orders**: Investment product purchases with progress tracking and automated completion

### Administrative System
- **Admin Panel**: Comprehensive dashboard accessible via `/secret/admin/login`
- **User Management**: Account blocking/unblocking, balance modifications, and user statistics
- **Transaction Control**: Approval/rejection of deposits and withdrawals
- **Gift Code Management**: Creation and monitoring of promotional codes
- **System Statistics**: Real-time platform metrics and financial summaries

## External Dependencies

### Frontend Dependencies
- **Bootstrap 5 RTL**: `https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.rtl.min.css`
- **Font Awesome 6.4.0**: `https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css`
- **Google Fonts Cairo**: `https://fonts.googleapis.com/css2?family=Cairo:wght@300;400;600;700&display=swap`
- **Bootstrap JS**: `https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js`

### Python Dependencies
- **Flask**: Main web framework for application routing and templating
- **Werkzeug**: Password hashing and security utilities
- **datetime**: Date/time handling for transaction timestamps and order management
- **uuid**: Unique identifier generation for users and transactions
- **json**: Data persistence and configuration management
- **random**: Captcha generation and payment phone selection
- **re**: Phone number validation and input sanitization

### Deployment Configuration
- **Gunicorn**: WSGI HTTP Server configured with autoscaling capabilities
- **Environment Variables**: SESSION_SECRET for secure session management
- **File Storage**: JSON-based data persistence for users, transactions, and system data