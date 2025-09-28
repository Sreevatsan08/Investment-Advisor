import React, { useState, useEffect } from "react";
import "./App.css";
import axios from "axios";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

console.log('BACKEND_URL:', BACKEND_URL);
console.log('API:', API);

function App() {
  const [currentStep, setCurrentStep] = useState('welcome');
  const [userProfile, setUserProfile] = useState(null);
  const [riskAssessment, setRiskAssessment] = useState(null);
  const [recommendations, setRecommendations] = useState(null);
  const [marketData, setMarketData] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  // Form states
  const [profileForm, setProfileForm] = useState({
    name: '',
    age: '',
    monthly_income: '',
    monthly_expenses: '',
    current_savings: '',
    risk_tolerance: 'moderate',
    investment_goals: [],
    investment_horizon: ''
  });

  const [riskForm, setRiskForm] = useState({
    investment_experience: '',
    market_volatility_comfort: '',
    loss_tolerance: '',
    investment_priority: '',
    economic_downturn_action: ''
  });

  const investmentGoalOptions = [
    { value: 'retirement', label: 'Retirement Planning' },
    { value: 'wealth_creation', label: 'Wealth Creation' },
    { value: 'child_education', label: 'Child Education' },
    { value: 'home_purchase', label: 'Home Purchase' },
    { value: 'emergency_fund', label: 'Emergency Fund' },
    { value: 'tax_saving', label: 'Tax Saving' }
  ];

  const riskQuestions = [
    {
      key: 'investment_experience',
      question: 'How much investment experience do you have?',
      options: [
        { value: 'beginner', label: 'Beginner (Less than 1 year)', score: 1 },
        { value: 'intermediate', label: 'Intermediate (1-5 years)', score: 3 },
        { value: 'experienced', label: 'Experienced (5+ years)', score: 5 }
      ]
    },
    {
      key: 'market_volatility_comfort',
      question: 'How comfortable are you with market volatility?',
      options: [
        { value: 'uncomfortable', label: 'Very uncomfortable', score: 1 },
        { value: 'somewhat_comfortable', label: 'Somewhat comfortable', score: 3 },
        { value: 'very_comfortable', label: 'Very comfortable', score: 5 }
      ]
    },
    {
      key: 'loss_tolerance',
      question: 'What is the maximum loss you can tolerate in a year?',
      options: [
        { value: 'low', label: 'Less than 5%', score: 1 },
        { value: 'medium', label: '5-15%', score: 3 },
        { value: 'high', label: 'More than 15%', score: 5 }
      ]
    },
    {
      key: 'investment_priority',
      question: 'What is your primary investment priority?',
      options: [
        { value: 'capital_preservation', label: 'Capital Preservation', score: 1 },
        { value: 'balanced_growth', label: 'Balanced Growth', score: 3 },
        { value: 'high_growth', label: 'High Growth', score: 5 }
      ]
    },
    {
      key: 'economic_downturn_action',
      question: 'During market downturns, you would likely:',
      options: [
        { value: 'sell_immediately', label: 'Sell immediately to avoid losses', score: 1 },
        { value: 'hold_position', label: 'Hold your position', score: 3 },
        { value: 'buy_more', label: 'Buy more at lower prices', score: 5 }
      ]
    }
  ];

  useEffect(() => {
    fetchMarketData();
  }, []);

  const fetchMarketData = async () => {
    try {
      console.log('Fetching market data from:', `${API}/market-data`);
      const response = await axios.get(`${API}/market-data`);
      console.log('Market data response:', response.data);
      
      // The API returns {data: [...]} so we need response.data.data
      if (response.data && response.data.data && Array.isArray(response.data.data)) {
        setMarketData(response.data.data.slice(0, 5)); // Show top 5
      } else {
        console.error('Unexpected market data structure:', response.data);
        setMarketData([]);
      }
    } catch (error) {
      console.error('Error fetching market data:', error);
      setMarketData([]);
    }
  };

  const handleProfileSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      // Validate required fields
      if (!profileForm.name || !profileForm.age || !profileForm.monthly_income || 
          !profileForm.monthly_expenses || !profileForm.current_savings || 
          !profileForm.investment_horizon || profileForm.investment_goals.length === 0) {
        setError('Please fill in all required fields and select at least one investment goal.');
        setLoading(false);
        return;
      }

      const profileData = {
        ...profileForm,
        age: parseInt(profileForm.age),
        monthly_income: parseFloat(profileForm.monthly_income),
        monthly_expenses: parseFloat(profileForm.monthly_expenses),
        current_savings: parseFloat(profileForm.current_savings)
      };

      console.log('Sending profile data:', profileData);
      const response = await axios.post(`${API}/users`, profileData);
      setUserProfile(response.data);
      setCurrentStep('risk-assessment');
    } catch (error) {
      console.error('Error creating profile:', error.response?.data || error);
      setError(`Error creating profile: ${error.response?.data?.detail || 'Please try again.'}`);
    } finally {
      setLoading(false);
    }
  };

  const handleRiskAssessment = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const assessmentData = {
        user_id: userProfile.id,
        responses: riskForm
      };

      const response = await axios.post(`${API}/risk-assessment`, assessmentData);
      setRiskAssessment(response.data);
      setCurrentStep('recommendations');
      
      // Auto-generate recommendations
      await generateRecommendations();
    } catch (error) {
      setError('Error completing risk assessment. Please try again.');
      console.error('Error in risk assessment:', error);
    } finally {
      setLoading(false);
    }
  };

  const generateRecommendations = async () => {
    setLoading(true);
    try {
      const response = await axios.post(`${API}/recommendations?user_id=${userProfile.id}`);
      setRecommendations(response.data);
    } catch (error) {
      setError('Error generating recommendations. Please try again.');
      console.error('Error generating recommendations:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleGoalChange = (goalValue) => {
    const currentGoals = profileForm.investment_goals;
    if (currentGoals.includes(goalValue)) {
      setProfileForm({
        ...profileForm,
        investment_goals: currentGoals.filter(g => g !== goalValue)
      });
    } else {
      setProfileForm({
        ...profileForm,
        investment_goals: [...currentGoals, goalValue]
      });
    }
  };

  const renderWelcome = () => (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center p-4">
      <div className="max-w-4xl w-full">
        <div className="text-center mb-8">
          <h1 className="text-4xl md:text-6xl font-bold text-gray-800 mb-4">
            AI Investment Advisor
          </h1>
          <p className="text-xl text-gray-600 mb-8">
            Personalized investment recommendations powered by AI for Indian retail investors
          </p>
          <button
            onClick={() => setCurrentStep('profile')}
            className="bg-indigo-600 text-white px-8 py-3 rounded-lg text-lg font-semibold hover:bg-indigo-700 transition-colors"
          >
            Get Started
          </button>
        </div>

        {/* Market Data Preview */}
        <div className="bg-white rounded-lg shadow-lg p-6 mt-8">
          <h2 className="text-2xl font-bold text-gray-800 mb-4">Live Market Data</h2>
          {marketData.length === 0 ? (
            <div className="text-center py-8">
              <p className="text-gray-500">Loading market data...</p>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {marketData.map((stock, index) => (
                <div key={index} className="bg-gray-50 p-4 rounded-lg">
                  <h3 className="font-semibold text-sm text-gray-800">{stock.name}</h3>
                  <p className="text-lg font-bold text-gray-900">₹{stock.current_price?.toFixed(2)}</p>
                  <p className={`text-sm ${stock.change >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                    {stock.change >= 0 ? '+' : ''}{stock.change_percent?.toFixed(2)}%
                  </p>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );

  const renderProfile = () => (
    <div className="min-h-screen bg-gray-50 p-4">
      <div className="max-w-2xl mx-auto">
        <div className="bg-white rounded-lg shadow-lg p-6">
          <h2 className="text-2xl font-bold text-gray-800 mb-6">Create Your Investment Profile</h2>
          
          {error && (
            <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-4">
              {error}
            </div>
          )}

          <form onSubmit={handleProfileSubmit} className="space-y-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Full Name</label>
              <input
                type="text"
                required
                value={profileForm.name}
                onChange={(e) => setProfileForm({...profileForm, name: e.target.value})}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Age</label>
                <input
                  type="number"
                  required
                  min="18"
                  max="100"
                  value={profileForm.age}
                  onChange={(e) => setProfileForm({...profileForm, age: e.target.value})}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Investment Horizon (Years)</label>
                <input
                  type="number"
                  required
                  min="1"
                  max="50"
                  value={profileForm.investment_horizon}
                  onChange={(e) => setProfileForm({...profileForm, investment_horizon: e.target.value})}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
                />
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Monthly Income (₹)</label>
                <input
                  type="number"
                  required
                  min="0"
                  value={profileForm.monthly_income}
                  onChange={(e) => setProfileForm({...profileForm, monthly_income: e.target.value})}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Monthly Expenses (₹)</label>
                <input
                  type="number"
                  required
                  min="0"
                  value={profileForm.monthly_expenses}
                  onChange={(e) => setProfileForm({...profileForm, monthly_expenses: e.target.value})}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
                />
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Current Savings (₹)</label>
              <input
                type="number"
                required
                min="0"
                value={profileForm.current_savings}
                onChange={(e) => setProfileForm({...profileForm, current_savings: e.target.value})}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Risk Tolerance</label>
              <select
                value={profileForm.risk_tolerance}
                onChange={(e) => setProfileForm({...profileForm, risk_tolerance: e.target.value})}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
              >
                <option value="conservative">Conservative</option>
                <option value="moderate">Moderate</option>
                <option value="aggressive">Aggressive</option>
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Investment Goals (Select multiple)</label>
              <div className="grid grid-cols-2 gap-2">
                {investmentGoalOptions.map((goal) => (
                  <label key={goal.value} className="flex items-center space-x-2">
                    <input
                      type="checkbox"
                      checked={profileForm.investment_goals.includes(goal.value)}
                      onChange={() => handleGoalChange(goal.value)}
                      className="rounded"
                    />
                    <span className="text-sm">{goal.label}</span>
                  </label>
                ))}
              </div>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full bg-indigo-600 text-white py-3 px-4 rounded-md hover:bg-indigo-700 disabled:opacity-50 font-semibold"
            >
              {loading ? 'Creating Profile...' : 'Continue to Risk Assessment'}
            </button>
          </form>
        </div>
      </div>
    </div>
  );

  const renderRiskAssessment = () => (
    <div className="min-h-screen bg-gray-50 p-4">
      <div className="max-w-2xl mx-auto">
        <div className="bg-white rounded-lg shadow-lg p-6">
          <h2 className="text-2xl font-bold text-gray-800 mb-6">Risk Assessment</h2>
          
          {error && (
            <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-4">
              {error}
            </div>
          )}

          <form onSubmit={handleRiskAssessment} className="space-y-6">
            {riskQuestions.map((q, index) => (
              <div key={q.key}>
                <label className="block text-sm font-medium text-gray-700 mb-3">
                  {index + 1}. {q.question}
                </label>
                <div className="space-y-2">
                  {q.options.map((option) => (
                    <label key={option.value} className="flex items-center space-x-2">
                      <input
                        type="radio"
                        name={q.key}
                        value={option.value}
                        checked={riskForm[q.key] === option.value}
                        onChange={(e) => setRiskForm({...riskForm, [q.key]: e.target.value})}
                        required
                        className="text-indigo-600"
                      />
                      <span className="text-sm">{option.label}</span>
                    </label>
                  ))}
                </div>
              </div>
            ))}

            <button
              type="submit"
              disabled={loading}
              className="w-full bg-indigo-600 text-white py-3 px-4 rounded-md hover:bg-indigo-700 disabled:opacity-50 font-semibold"
            >
              {loading ? 'Analyzing Risk Profile...' : 'Get Investment Recommendations'}
            </button>
          </form>
        </div>
      </div>
    </div>
  );

  const renderRecommendations = () => {
    console.log('Rendering recommendations:', recommendations);
    console.log('Risk assessment:', riskAssessment);
    
    return (
    <div className="min-h-screen bg-gray-50 p-4">
      <div className="max-w-4xl mx-auto">
        <div className="bg-white rounded-lg shadow-lg p-6 mb-6">
          <h2 className="text-2xl font-bold text-gray-800 mb-4">Your Personalized Investment Recommendations</h2>
          
          {userProfile && (
            <div className="bg-indigo-50 p-4 rounded-lg mb-6">
              <h3 className="font-semibold text-indigo-800 mb-2">Profile Summary</h3>
              <p className="text-sm text-indigo-700">
                <strong>{userProfile.name}</strong> | Age: {userProfile.age} | 
                Risk Tolerance: {userProfile.risk_tolerance} | 
                Investment Horizon: {userProfile.investment_horizon} years
              </p>
              {riskAssessment && (
                <p className="text-sm text-indigo-700 mt-1">
                  Risk Score: {riskAssessment.risk_score}/100 ({riskAssessment.risk_category})
                </p>
              )}
            </div>
          )}

          {loading && (
            <div className="text-center py-8">
              <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600"></div>
              <p className="mt-2 text-gray-600">Generating personalized recommendations...</p>
            </div>
          )}

          {error && (
            <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-4">
              {error}
            </div>
          )}

          {recommendations && (
            <div className="space-y-6">
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
                <div className="bg-green-50 p-4 rounded-lg text-center">
                  <h4 className="font-semibold text-green-800">Expected Return</h4>
                  <p className="text-2xl font-bold text-green-600">{recommendations.expected_return}%</p>
                  <p className="text-sm text-green-700">Per annum</p>
                </div>
                <div className="bg-blue-50 p-4 rounded-lg text-center">
                  <h4 className="font-semibold text-blue-800">Diversification Score</h4>
                  <p className="text-2xl font-bold text-blue-600">
                    {Object.keys(recommendations.portfolio_allocation).length * 20}/100
                  </p>
                  <p className="text-sm text-blue-700">Portfolio balance</p>
                </div>
                <div className="bg-purple-50 p-4 rounded-lg text-center">
                  <h4 className="font-semibold text-purple-800">Risk Level</h4>
                  <p className="text-2xl font-bold text-purple-600">
                    {userProfile?.risk_tolerance.charAt(0).toUpperCase() + userProfile?.risk_tolerance.slice(1)}
                  </p>
                  <p className="text-sm text-purple-700">Risk category</p>
                </div>
              </div>

              <div>
                <h3 className="text-xl font-semibold text-gray-800 mb-4">Recommended Asset Allocation</h3>
                <div className="space-y-3">
                  {recommendations.recommendations.map((rec, index) => (
                    <div key={index} className="border border-gray-200 rounded-lg p-4">
                      <div className="flex justify-between items-center mb-2">
                        <h4 className="font-semibold text-gray-800">{rec.name}</h4>
                        <span className="text-lg font-bold text-indigo-600">{rec.allocation_percentage}%</span>
                      </div>
                      <div className="w-full bg-gray-200 rounded-full h-2">
                        <div 
                          className="bg-indigo-600 h-2 rounded-full" 
                          style={{width: `${rec.allocation_percentage}%`}}
                        ></div>
                      </div>
                      <p className="text-sm text-gray-600 mt-2">
                        Expected Return: {rec.expected_return}% per annum
                      </p>
                    </div>
                  ))}
                </div>
              </div>

              <div className="bg-gray-50 p-6 rounded-lg">
                <h3 className="text-xl font-semibold text-gray-800 mb-3">AI Rationale</h3>
                <p className="text-gray-700 whitespace-pre-line">{recommendations.rationale}</p>
              </div>

              <div className="bg-yellow-50 p-6 rounded-lg">
                <h3 className="text-xl font-semibold text-yellow-800 mb-3">Risk Analysis</h3>
                <div className="space-y-3">
                  <div className="flex justify-between items-center">
                    <span className="font-medium text-yellow-800">Risk Level:</span>
                    <span className="text-yellow-700 capitalize">{recommendations.risk_level}</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="font-medium text-yellow-800">Expected Return:</span>
                    <span className="text-yellow-700">{recommendations.expected_return}% per annum</span>
                  </div>
                  {riskAssessment && (
                    <div className="flex justify-between items-center">
                      <span className="font-medium text-yellow-800">Your Risk Score:</span>
                      <span className="text-yellow-700">{riskAssessment.risk_score}/100 ({riskAssessment.risk_category})</span>
                    </div>
                  )}
                  <div className="mt-3 p-3 bg-yellow-100 rounded">
                    <p className="text-yellow-800 text-sm">
                      Based on your risk profile, this portfolio is designed to match your {recommendations.risk_level.toLowerCase()} risk tolerance 
                      with an expected annual return of {recommendations.expected_return}%.
                    </p>
                  </div>
                </div>
              </div>

              <div className="text-center">
                <button
                  onClick={() => {
                    setCurrentStep('welcome');
                    setUserProfile(null);
                    setRiskAssessment(null);
                    setRecommendations(null);
                    setProfileForm({
                      name: '',
                      age: '',
                      monthly_income: '',
                      monthly_expenses: '',
                      current_savings: '',
                      risk_tolerance: 'moderate',
                      investment_goals: [],
                      investment_horizon: ''
                    });
                    setRiskForm({
                      investment_experience: '',
                      market_volatility_comfort: '',
                      loss_tolerance: '',
                      investment_priority: '',
                      economic_downturn_action: ''
                    });
                  }}
                  className="bg-gray-600 text-white px-6 py-2 rounded-lg hover:bg-gray-700"
                >
                  Start New Assessment
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
    );
  };

  const renderCurrentStep = () => {
    switch (currentStep) {
      case 'welcome':
        return renderWelcome();
      case 'profile':
        return renderProfile();
      case 'risk-assessment':
        return renderRiskAssessment();
      case 'recommendations':
        return renderRecommendations();
      default:
        return renderWelcome();
    }
  };

  return (
    <div className="App">
      {renderCurrentStep()}
    </div>
  );
}

export default App;
