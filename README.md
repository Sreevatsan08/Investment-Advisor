# Investment Advisor - AI-Powered Financial Planning

A GenAI-powered investment advisor that provides personalized investment recommendations and financial literacy education for Indian retail investors. The system analyzes user's risk profile, financial goals, and market conditions to suggest suitable investment products like mutual funds, stocks, and government bonds.

## 🚀 Features

- **User Profiling**: Create detailed investment profiles with risk assessment
- **AI Recommendations**: Personalized investment advice using Google Gemini AI
- **Market Data**: Real-time Indian stock market data (NSE/BSE)
- **Educational Content**: AI-generated financial literacy content
- **Risk Assessment**: Comprehensive risk profiling system
- **Portfolio Visualization**: Beautiful charts and allocation displays

## 🛠️ Tech Stack

### Backend
- **Framework**: FastAPI with Python
- **Database**: PostgreSQL with async support
- **AI Integration**: Google Gemini AI
- **Market Data**: Yahoo Finance API
- **Authentication**: JWT tokens

### Frontend
- **Framework**: React 19 with TypeScript support
- **UI Library**: Radix UI components
- **Styling**: Tailwind CSS
- **Build Tool**: CRACO (Create React App Configuration Override)
- **State Management**: React Hooks

## 📋 Prerequisites

- **Python 3.8+**
- **Node.js 16+**
- **PostgreSQL** (or Docker)
- **Google Gemini API Key**

## 🏃‍♂️ Quick Start

### 1. Clone and Setup
```bash
git clone <repository-url>
cd fin-ai-main
```

### 2. Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv
# Windows
.\venv\Scripts\Activate.ps1
# Linux/Mac
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Setup environment variables
echo "DATABASE_URL=postgresql://postgres:password@localhost:5432/investment_advisor" > .env
echo "GEMINI_API_KEY=your_gemini_api_key_here" >> .env

# Start PostgreSQL (using Docker)
docker run -d --name postgres -e POSTGRES_PASSWORD=password -e POSTGRES_DB=investment_advisor -p 5432:5432 postgres:15

# Create database tables
docker exec -i postgres psql -U postgres -d investment_advisor -f database_schema.sql

# Run the server
uvicorn server:app --reload --host 0.0.0.0 --port 8000
```

### 3. Frontend Setup
```bash
cd frontend

# Set backend URL
echo "REACT_APP_BACKEND_URL=http://localhost:8000" > .env

# Install dependencies
npm install
# or
yarn install

# Start development server
npm start
# or
yarn start
```

### 4. Access Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## 🔧 Configuration

### Environment Variables

#### Backend (.env)
```env
DATABASE_URL=postgresql://username:password@host:port/database
GEMINI_API_KEY=your_gemini_api_key
```

#### Frontend (.env)
```env
REACT_APP_BACKEND_URL=http://localhost:8000
```

### Database Setup
Run the provided SQL schema to create all necessary tables:
```bash
psql -U postgres -d investment_advisor -f backend/database_schema.sql
```

## 📊 API Endpoints

### User Management
- `POST /api/users` - Create user profile
- `GET /api/users/{user_id}` - Get user profile

### Risk Assessment
- `POST /api/risk-assessment` - Create risk assessment
- `GET /api/risk-assessment/{user_id}` - Get user risk assessment

### Investment Recommendations
- `POST /api/recommendations?user_id={user_id}` - Generate recommendations
- `GET /api/recommendations/{user_id}` - Get user recommendations

### Market Data
- `GET /api/market-data` - Get live Indian market data

### Educational Content
- `POST /api/education` - Generate educational content

## 🏗️ Project Structure

```
fin-ai-main/
├── backend/
│   ├── server.py              # Main FastAPI application
│   ├── database.py            # Database configuration
│   ├── database_schema.sql    # PostgreSQL schema
│   ├── requirements.txt       # Python dependencies
│   └── .env                   # Environment variables
├── frontend/
│   ├── src/
│   │   ├── App.js            # Main React application
│   │   ├── components/       # Reusable UI components
│   │   └── lib/             # Utility functions
│   ├── public/              # Static assets
│   ├── package.json         # Node.js dependencies
│   └── .env                 # Frontend environment variables
└── README.md               # This file
```

## 🎯 Usage Flow

1. **Welcome Page**: View live market data and get started
2. **Profile Creation**: Enter personal and financial details
3. **Risk Assessment**: Complete questionnaire to determine risk profile
4. **Get Recommendations**: Receive AI-powered investment suggestions
5. **Portfolio Analysis**: View detailed allocation and risk analysis

## 🔒 Security Features

- Input validation and sanitization
- SQL injection prevention
- CORS protection
- Environment variable protection
- Secure API key management

## 🚀 Deployment

### Backend Deployment
- Use `uvicorn server:app --host 0.0.0.0 --port 8000` for production
- Configure PostgreSQL with proper security
- Set environment variables securely

### Frontend Deployment
- Run `npm run build` to create production build
- Deploy to static hosting (Vercel, Netlify, etc.)
- Update `REACT_APP_BACKEND_URL` for production

## 📝 License

This project is licensed under the MIT License.

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📞 Support

For support, please create an issue in the repository or contact the development team.

---

