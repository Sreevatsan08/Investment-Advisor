from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timezone
import google.generativeai as genai
import yfinance as yf
import requests
import pandas as pd
import numpy as np
from enum import Enum
import json
from database import database, connect_db, disconnect_db

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Initialize Gemini AI
gemini_api_key = os.environ.get('GEMINI_API_KEY')
if gemini_api_key:
    genai.configure(api_key=gemini_api_key)
    model = genai.GenerativeModel('gemini-2.0-flash')
else:
    raise ValueError("GEMINI_API_KEY not found in environment variables")

# Create the main app without a prefix
app = FastAPI(title="Investment Advisor API", version="1.0.0")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Enums
class RiskTolerance(str, Enum):
    CONSERVATIVE = "conservative"
    MODERATE = "moderate"
    AGGRESSIVE = "aggressive"

class InvestmentGoal(str, Enum):
    RETIREMENT = "retirement"
    WEALTH_CREATION = "wealth_creation"
    EMERGENCY_FUND = "emergency_fund"
    CHILD_EDUCATION = "child_education"
    HOME_PURCHASE = "home_purchase"
    TAX_SAVING = "tax_saving"

class InvestmentType(str, Enum):
    MUTUAL_FUND = "mutual_fund"
    STOCK = "stock"
    BOND = "bond"
    FD = "fixed_deposit"
    PPF = "ppf"
    ELSS = "elss"

# Pydantic Models
class UserProfileCreate(BaseModel):
    name: str
    age: int
    monthly_income: float
    monthly_expenses: float
    current_savings: float
    risk_tolerance: RiskTolerance
    investment_goals: List[InvestmentGoal]
    investment_horizon: str

class UserProfile(UserProfileCreate):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class RiskAssessmentCreate(BaseModel):
    user_id: str
    responses: Dict[str, Any]

class RiskAssessment(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    responses: Dict[str, Any]
    risk_score: int
    risk_category: RiskTolerance
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class InvestmentRecommendationItem(BaseModel):
    name: str
    type: InvestmentType
    allocation_percentage: float
    expected_return: float
    risk_level: str
    description: str
    current_amount: float = 0
    monthly_sip: float = 0
    investment_type: InvestmentType

class InvestmentRecommendation(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    recommendations: List[InvestmentRecommendationItem]
    portfolio_allocation: Dict[str, float]
    expected_return: float
    risk_level: str
    rationale: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class EducationalContent(BaseModel):
    topic: str
    content: str
    difficulty_level: str
    estimated_read_time: int

# Helper functions
def calculate_risk_score(responses: Dict[str, Any]) -> tuple[int, RiskTolerance]:
    """Calculate risk score from assessment responses"""
    score = 0
    total_questions = len(responses)
    
    for answer in responses.values():
        if isinstance(answer, int):
            score += answer
        elif isinstance(answer, str):
            # Convert string answers to numeric scores
            if answer.lower() in ['high', 'aggressive', 'yes']:
                score += 5
            elif answer.lower() in ['medium', 'moderate', 'maybe']:
                score += 3
            elif answer.lower() in ['low', 'conservative', 'no']:
                score += 1
    
    # Normalize to 100
    normalized_score = int((score / (total_questions * 5)) * 100)
    
    if normalized_score >= 70:
        risk_category = RiskTolerance.AGGRESSIVE
    elif normalized_score >= 40:
        risk_category = RiskTolerance.MODERATE
    else:
        risk_category = RiskTolerance.CONSERVATIVE
    
    return normalized_score, risk_category

def get_indian_market_data():
    """Fetch Indian market data using yfinance"""
    try:
        # Indian market indices and popular stocks
        symbols = [
            '^NSEI',  # Nifty 50
            '^BSESN',  # BSE Sensex
            'RELIANCE.NS',  # Reliance
            'TCS.NS',  # TCS
            'HDFCBANK.NS',  # HDFC Bank
            'INFY.NS',  # Infosys
            'ICICIBANK.NS',  # ICICI Bank
            'HINDUNILVR.NS',  # Hindustan Unilever
            'BHARTIARTL.NS',  # Bharti Airtel
            'KOTAKBANK.NS'  # Kotak Bank
        ]
        
        market_data = []
        for symbol in symbols:
            try:
                ticker = yf.Ticker(symbol)
                info = ticker.info
                hist = ticker.history(period='1d')
                
                if not hist.empty:
                    current_price = hist['Close'].iloc[-1]
                    prev_close = info.get('previousClose', current_price)
                    change = current_price - prev_close
                    change_percent = (change / prev_close) * 100 if prev_close else 0
                    
                    market_data.append({
                        'symbol': symbol,
                        'name': info.get('longName', symbol),
                        'current_price': float(current_price),
                        'change': float(change),
                        'change_percent': float(change_percent),
                        'volume': info.get('volume'),
                        'market_cap': info.get('marketCap'),
                        'pe_ratio': info.get('trailingPE')
                    })
            except Exception as e:
                print(f"Error fetching data for {symbol}: {e}")
                continue
        
        return market_data
    except Exception as e:
        print(f"Error fetching market data: {e}")
        return []

async def generate_investment_recommendations(
    user_profile: UserProfile, 
    risk_assessment: RiskAssessment
) -> InvestmentRecommendation:
    """Generate personalized investment recommendations using Gemini AI"""
    try:
        # Create prompt for Gemini
        prompt = f"""
        As a financial advisor specializing in the Indian market, provide investment recommendations for:
        
        User Profile:
        - Age: {user_profile.age}
        - Monthly Income: ₹{user_profile.monthly_income:,.2f}
        - Monthly Expenses: ₹{user_profile.monthly_expenses:,.2f}
        - Current Savings: ₹{user_profile.current_savings:,.2f}
        - Investment Goals: {', '.join(user_profile.investment_goals)}
        - Investment Horizon: {user_profile.investment_horizon}
        - Risk Tolerance: {user_profile.risk_tolerance}
        - Risk Score: {risk_assessment.risk_score}/100 ({risk_assessment.risk_category})
        
        Please provide:
        1. Specific investment recommendations with allocation percentages
        2. Expected returns for each recommendation
        3. Risk level for each investment
        4. Detailed rationale for recommendations
        5. Portfolio allocation across asset classes
        
        Focus on Indian investment products like:
        - Mutual Funds (Large Cap, Mid Cap, Small Cap, ELSS)
        - Direct Stocks from NSE/BSE
        - Government Bonds/Treasury Bills
        - Fixed Deposits
        - PPF/EPF
        - Gold ETFs
        
        Format your response as a structured recommendation with clear percentages and rationale.
        """
        
        response = model.generate_content(prompt)
        ai_recommendation = response.text
        
        # Parse AI response and create structured recommendation
        # For now, creating a sample structured response
        # In production, you might want to use more sophisticated parsing
        
        if risk_assessment.risk_category == RiskTolerance.CONSERVATIVE:
            recommendations = [
                InvestmentRecommendationItem(
                    name="HDFC Top 100 Fund",
                    type=InvestmentType.MUTUAL_FUND,
                    allocation_percentage=30.0,
                    expected_return=10.0,
                    risk_level="Low",
                    description="Large cap equity fund with consistent performance",
                    investment_type=InvestmentType.MUTUAL_FUND
                ),
                InvestmentRecommendationItem(
                    name="PPF",
                    type=InvestmentType.PPF,
                    allocation_percentage=40.0,
                    expected_return=7.5,
                    risk_level="Very Low",
                    description="Tax-saving long-term investment with guaranteed returns",
                    investment_type=InvestmentType.PPF
                ),
                InvestmentRecommendationItem(
                    name="Government Bonds",
                    type=InvestmentType.BOND,
                    allocation_percentage=30.0,
                    expected_return=6.8,
                    risk_level="Low",
                    description="Stable government-backed bonds",
                    investment_type=InvestmentType.BOND
                )
            ]
            portfolio_allocation = {"Equity": 30.0, "PPF": 40.0, "Bonds": 30.0}
            expected_return = 8.1
            
        elif risk_assessment.risk_category == RiskTolerance.MODERATE:
            recommendations = [
                InvestmentRecommendationItem(
                    name="SBI Bluechip Fund",
                    type=InvestmentType.MUTUAL_FUND,
                    allocation_percentage=40.0,
                    expected_return=12.0,
                    risk_level="Medium",
                    description="Diversified large cap fund",
                    investment_type=InvestmentType.MUTUAL_FUND
                ),
                InvestmentRecommendationItem(
                    name="HDFC Mid-Cap Opportunities Fund",
                    type=InvestmentType.MUTUAL_FUND,
                    allocation_percentage=25.0,
                    expected_return=14.0,
                    risk_level="Medium-High",
                    description="Mid cap fund for higher growth potential",
                    investment_type=InvestmentType.MUTUAL_FUND
                ),
                InvestmentRecommendationItem(
                    name="ELSS Funds",
                    type=InvestmentType.ELSS,
                    allocation_percentage=20.0,
                    expected_return=13.0,
                    risk_level="Medium",
                    description="Tax-saving equity funds",
                    investment_type=InvestmentType.ELSS
                ),
                InvestmentRecommendationItem(
                    name="Corporate Bonds",
                    type=InvestmentType.BOND,
                    allocation_percentage=15.0,
                    expected_return=8.0,
                    risk_level="Low-Medium",
                    description="Higher yield corporate bonds",
                    investment_type=InvestmentType.BOND
                )
            ]
            portfolio_allocation = {"Large Cap": 40.0, "Mid Cap": 25.0, "ELSS": 20.0, "Bonds": 15.0}
            expected_return = 11.8
            
        else:  # AGGRESSIVE
            recommendations = [
                InvestmentRecommendationItem(
                    name="Parag Parikh Flexi Cap Fund",
                    type=InvestmentType.MUTUAL_FUND,
                    allocation_percentage=35.0,
                    expected_return=15.0,
                    risk_level="High",
                    description="Flexi cap fund with international exposure",
                    investment_type=InvestmentType.MUTUAL_FUND
                ),
                InvestmentRecommendationItem(
                    name="Small Cap Funds",
                    type=InvestmentType.MUTUAL_FUND,
                    allocation_percentage=30.0,
                    expected_return=16.0,
                    risk_level="Very High",
                    description="High growth potential small cap funds",
                    investment_type=InvestmentType.MUTUAL_FUND
                ),
                InvestmentRecommendationItem(
                    name="Direct Equity Stocks",
                    type=InvestmentType.STOCK,
                    allocation_percentage=25.0,
                    expected_return=18.0,
                    risk_level="Very High",
                    description="Directly invest in promising stocks",
                    investment_type=InvestmentType.STOCK
                ),
                InvestmentRecommendationItem(
                    name="Gold ETF",
                    type=InvestmentType.MUTUAL_FUND,
                    allocation_percentage=10.0,
                    expected_return=8.0,
                    risk_level="Medium",
                    description="Hedge against inflation",
                    investment_type=InvestmentType.MUTUAL_FUND
                )
            ]
            portfolio_allocation = {"Flexi Cap": 35.0, "Small Cap": 30.0, "Stocks": 25.0, "Gold": 10.0}
            expected_return = 14.4
        
        recommendation = InvestmentRecommendation(
            user_id=user_profile.id,
            recommendations=recommendations,
            portfolio_allocation=portfolio_allocation,
            expected_return=expected_return,
            risk_level=risk_assessment.risk_category.value,
            rationale=ai_recommendation
        )
        
        return recommendation
        
    except Exception as e:
        print(f"Error generating recommendations: {e}")
        raise HTTPException(status_code=500, detail=f"Error generating recommendations: {str(e)}")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database connection events
@app.on_event("startup")
async def startup():
    await connect_db()

@app.on_event("shutdown")
async def shutdown():
    await disconnect_db()

# Routes
@api_router.get("/")
async def root():
    return {"message": "Investment Advisor API is running"}

@api_router.post("/users", response_model=UserProfile)
async def create_user_profile(user_data: UserProfileCreate):
    """Create a new user profile"""
    try:
        user_profile = UserProfile(**user_data.dict())
        
        # Store in PostgreSQL
        query = """
        INSERT INTO user_profiles (id, name, age, monthly_income, monthly_expenses, current_savings, 
                                 risk_tolerance, investment_goals, investment_horizon, created_at, updated_at)
        VALUES (:id, :name, :age, :monthly_income, :monthly_expenses, :current_savings, 
                :risk_tolerance, :investment_goals, :investment_horizon, :created_at, :updated_at)
        """
        
        values = {
            "id": user_profile.id,
            "name": user_profile.name,
            "age": user_profile.age,
            "monthly_income": user_profile.monthly_income,
            "monthly_expenses": user_profile.monthly_expenses,
            "current_savings": user_profile.current_savings,
            "risk_tolerance": user_profile.risk_tolerance.value,
            "investment_goals": [goal.value for goal in user_profile.investment_goals],
            "investment_horizon": user_profile.investment_horizon,
            "created_at": user_profile.created_at,
            "updated_at": user_profile.updated_at
        }
        
        await database.execute(query, values)
        return user_profile
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating user profile: {str(e)}")

@api_router.get("/users/{user_id}", response_model=UserProfile)
async def get_user_profile(user_id: str):
    """Get user profile by ID"""
    try:
        query = "SELECT * FROM user_profiles WHERE id = :user_id"
        profile = await database.fetch_one(query, {"user_id": user_id})
        
        if not profile:
            raise HTTPException(status_code=404, detail="User profile not found")
        
        # Convert database row to UserProfile
        profile_dict = dict(profile)
        profile_dict['risk_tolerance'] = RiskTolerance(profile_dict['risk_tolerance'])
        profile_dict['investment_goals'] = [InvestmentGoal(goal) for goal in profile_dict['investment_goals']]
        
        return UserProfile(**profile_dict)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching user profile: {str(e)}")

@api_router.post("/risk-assessment", response_model=RiskAssessment)
async def create_risk_assessment(assessment_data: RiskAssessmentCreate):
    """Create a risk assessment"""
    try:
        risk_score, risk_category = calculate_risk_score(assessment_data.responses)
        
        risk_assessment = RiskAssessment(
            user_id=assessment_data.user_id,
            responses=assessment_data.responses,
            risk_score=risk_score,
            risk_category=risk_category
        )
        
        # Store in PostgreSQL
        query = """
        INSERT INTO risk_assessments (id, user_id, responses, risk_score, risk_category, created_at, updated_at)
        VALUES (:id, :user_id, :responses, :risk_score, :risk_category, :created_at, :updated_at)
        """
        
        values = {
            "id": risk_assessment.id,
            "user_id": risk_assessment.user_id,
            "responses": json.dumps(risk_assessment.responses),
            "risk_score": risk_assessment.risk_score,
            "risk_category": risk_assessment.risk_category.value,
            "created_at": risk_assessment.created_at,
            "updated_at": risk_assessment.updated_at
        }
        
        await database.execute(query, values)
        return risk_assessment
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating risk assessment: {str(e)}")

@api_router.get("/risk-assessment/{user_id}", response_model=RiskAssessment)
async def get_risk_assessment(user_id: str):
    """Get latest risk assessment for user"""
    try:
        query = """
        SELECT * FROM risk_assessments 
        WHERE user_id = :user_id 
        ORDER BY created_at DESC 
        LIMIT 1
        """
        assessment = await database.fetch_one(query, {"user_id": user_id})
        
        if not assessment:
            raise HTTPException(status_code=404, detail="Risk assessment not found")
        
        # Convert database row to RiskAssessment
        assessment_dict = dict(assessment)
        assessment_dict['responses'] = json.loads(assessment_dict['responses'])
        assessment_dict['risk_category'] = RiskTolerance(assessment_dict['risk_category'])
        
        return RiskAssessment(**assessment_dict)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching risk assessment: {str(e)}")

@api_router.post("/recommendations", response_model=InvestmentRecommendation)
async def generate_recommendations(user_id: str):
    """Generate investment recommendations for user"""
    try:
        # Get user profile
        user_profile = await get_user_profile(user_id)
        
        # Get risk assessment
        risk_assessment = await get_risk_assessment(user_id)
        
        # Generate recommendations
        recommendation = await generate_investment_recommendations(user_profile, risk_assessment)
        
        # Store in PostgreSQL
        query = """
        INSERT INTO investment_recommendations (id, user_id, recommendations, portfolio_allocation, 
                                              expected_return, risk_level, rationale, created_at, updated_at)
        VALUES (:id, :user_id, :recommendations, :portfolio_allocation, :expected_return, 
                :risk_level, :rationale, :created_at, :updated_at)
        """
        
        values = {
            "id": recommendation.id,
            "user_id": recommendation.user_id,
            "recommendations": json.dumps([rec.dict() for rec in recommendation.recommendations]),
            "portfolio_allocation": json.dumps(recommendation.portfolio_allocation),
            "expected_return": recommendation.expected_return,
            "risk_level": recommendation.risk_level,
            "rationale": recommendation.rationale,
            "created_at": recommendation.created_at,
            "updated_at": recommendation.updated_at
        }
        
        await database.execute(query, values)
        return recommendation
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating recommendations: {str(e)}")

@api_router.get("/recommendations/{user_id}", response_model=List[InvestmentRecommendation])
async def get_recommendations(user_id: str):
    """Get investment recommendations for user"""
    try:
        query = """
        SELECT * FROM investment_recommendations 
        WHERE user_id = :user_id 
        ORDER BY created_at DESC
        """
        recommendations = await database.fetch_all(query, {"user_id": user_id})
        
        if not recommendations:
            raise HTTPException(status_code=404, detail="No recommendations found for user")
        
        result = []
        for rec in recommendations:
            rec_dict = dict(rec)
            rec_dict['recommendations'] = [InvestmentRecommendationItem(**item) for item in json.loads(rec_dict['recommendations'])]
            rec_dict['portfolio_allocation'] = json.loads(rec_dict['portfolio_allocation'])
            result.append(InvestmentRecommendation(**rec_dict))
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching recommendations: {str(e)}")

@api_router.get("/market-data")
async def get_market_data():
    """Get current Indian market data"""
    try:
        market_data = get_indian_market_data()
        return {"data": market_data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching market data: {str(e)}")

@api_router.post("/education", response_model=EducationalContent)
async def generate_educational_content(topic: str, difficulty_level: str = "beginner"):
    """Generate educational content on financial topics"""
    try:
        prompt = f"""
        Create educational content about '{topic}' for Indian investors.
        Difficulty level: {difficulty_level}
        
        Please provide:
        1. Clear explanation of the concept
        2. Indian context and examples
        3. Practical tips for Indian investors
        4. Common mistakes to avoid
        
        Keep it informative but easy to understand.
        """
        
        response = model.generate_content(prompt)
        content = response.text
        
        # Estimate reading time (average reading speed: 200 words per minute)
        word_count = len(content.split())
        estimated_read_time = max(1, word_count // 200)
        
        return EducationalContent(
            topic=topic,
            content=content,
            difficulty_level=difficulty_level,
            estimated_read_time=estimated_read_time
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating educational content: {str(e)}")

# Include the API router
app.include_router(api_router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)