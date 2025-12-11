import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { useParams, useNavigate } from 'react-router-dom';

const ExamView = ({ user }) => {
  const { examId } = useParams();
  const navigate = useNavigate();
  const [examData, setExamData] = useState(null);
  const [questions, setQuestions] = useState([]);
  const [answers, setAnswers] = useState({});
  const [currentQuestion, setCurrentQuestion] = useState(0);
  const [timeLeft, setTimeLeft] = useState(0);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    startExam();
  }, [examId]);

  useEffect(() => {
    let timer;
    if (timeLeft > 0 && examData) {
      timer = setTimeout(() => {
        setTimeLeft(timeLeft - 1);
      }, 1000);
    } else if (timeLeft === 0 && examData) {
      handleSubmitExam();
    }
    return () => clearTimeout(timer);
  }, [timeLeft, examData]);

  const startExam = async () => {
    try {
      const response = await axios.post(`http://localhost:8000/api/exams/${examId}/start/`);
      if (response.data.success) {
        setExamData(response.data);
        setQuestions(response.data.questions);
        setTimeLeft(response.data.duration_minutes * 60); // Convert to seconds
        setAnswers({});
      }
    } catch (error) {
      console.error('Error starting exam:', error);
      setError(error.response?.data?.error || 'Imtihonni boshlashda xatolik yuz berdi');
      setTimeout(() => navigate('/student/dashboard'), 3000);
    } finally {
      setLoading(false);
    }
  };

  const handleAnswerSelect = (questionId, option) => {
    setAnswers({
      ...answers,
      [questionId]: option
    });
  };

  const handleQuestionNavigation = (index) => {
    setCurrentQuestion(index);
  };

  const handleSubmitExam = async () => {
    if (submitting) return;
    
    setSubmitting(true);
    try {
      const response = await axios.post(
        `http://localhost:8000/api/results/${examData.result_id}/submit/`,
        {
          answers: questions.map(q => ({
            question_id: q.id,
            selected_option: answers[q.id] || ''
          })),
          time_spent: (examData.duration_minutes * 60) - timeLeft
        }
      );
      
      if (response.data.success) {
        navigate(`/results/${examData.result_id}`);
      }
    } catch (error) {
      console.error('Error submitting exam:', error);
      setError(error.response?.data?.error || 'Imtihonni yuborishda xatolik yuz berdi');
      setSubmitting(false);
    }
  };

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Imtihon yuklanmoqda...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="bg-white p-6 rounded-lg shadow-sm border max-w-md w-full mx-4">
          <div className="text-center">
            <div className="text-red-600 mb-4">
              <svg className="mx-auto h-12 w-12" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L3.732 16.5c-.77.833.192 2.5 1.732 2.5z" />
              </svg>
            </div>
            <h3 className="text-lg font-medium text-gray-900 mb-2">Xatolik yuz berdi</h3>
            <p className="text-gray-600 mb-4">{error}</p>
            <button
              onClick={() => navigate('/student/dashboard')}
              className="bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded-lg font-medium transition"
            >
              Bosh sahifaga qaytish
            </button>
          </div>
        </div>
      </div>
    );
  }

  if (!examData || questions.length === 0) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <p className="text-gray-600">Imtihon ma'lumotlari topilmadi</p>
          <button
            onClick={() => navigate('/student/dashboard')}
            className="mt-4 bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded-lg font-medium transition"
          >
            Bosh sahifaga qaytish
          </button>
        </div>
      </div>
    );
  }

  const currentQuestionData = questions[currentQuestion];
  const answeredCount = Object.keys(answers).length;

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header with Timer */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div>
              <h1 className="text-lg font-semibold text-gray-900">{examData.exam_title}</h1>
              <p className="text-sm text-gray-600">Urinish: {examData.attempt_number}</p>
            </div>
            <div className="flex items-center space-x-6">
              <div className={`text-lg font-mono font-bold ${timeLeft < 300 ? 'text-red-600' : 'text-gray-900'}`}>
                {formatTime(timeLeft)}
              </div>
              <button
                onClick={handleSubmitExam}
                disabled={submitting}
                className={`bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded-lg font-medium transition ${
                  submitting ? 'opacity-50 cursor-not-allowed' : ''
                }`}
              >
                {submitting ? 'Yuborilmoqda...' : 'Imtihonni yakunlash'}
              </button>
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="flex flex-col lg:flex-row gap-8">
          {/* Question Navigation Sidebar */}
          <div className="lg:w-1/4">
            <div className="bg-white rounded-lg shadow-sm border p-4 sticky top-8">
              <h3 className="font-medium text-gray-900 mb-4">Savollar</h3>
              <div className="grid grid-cols-5 gap-2 mb-6">
                {questions.map((_, index) => (
                  <button
                    key={index}
                    onClick={() => handleQuestionNavigation(index)}
                    className={`w-10 h-10 rounded-lg text-sm font-medium transition ${
                      currentQuestion === index
                        ? 'bg-indigo-600 text-white'
                        : answers[questions[index].id]
                        ? 'bg-green-100 text-green-800'
                        : 'bg-gray-100 text-gray-800 hover:bg-gray-200'
                    }`}
                  >
                    {index + 1}
                  </button>
                ))}
              </div>
              
              <div className="text-sm text-gray-600">
                <p>Javob berildi: {answeredCount}/{questions.length}</p>
              </div>
            </div>
          </div>

          {/* Main Question Area */}
          <div className="lg:w-3/4">
            <div className="bg-white rounded-lg shadow-sm border p-6">
              <div className="mb-6">
                <h2 className="text-xl font-semibold text-gray-900 mb-2">
                  {currentQuestion + 1}. {currentQuestionData.text}
                </h2>
              </div>

              <div className="space-y-3">
                {currentQuestionData.options.map((option, index) => (
                  <label
                    key={option.key}
                    className={`flex items-center p-4 rounded-lg border cursor-pointer transition ${
                      answers[currentQuestionData.id] === option.key
                        ? 'border-indigo-500 bg-indigo-50'
                        : 'border-gray-200 hover:border-gray-300'
                    }`}
                  >
                    <input
                      type="radio"
                      name={`question-${currentQuestionData.id}`}
                      value={option.key}
                      checked={answers[currentQuestionData.id] === option.key}
                      onChange={() => handleAnswerSelect(currentQuestionData.id, option.key)}
                      className="sr-only"
                    />
                    <div
                      className={`w-4 h-4 rounded-full border mr-3 flex items-center justify-center ${
                        answers[currentQuestionData.id] === option.key
                          ? 'border-indigo-500'
                          : 'border-gray-300'
                      }`}
                    >
                      {answers[currentQuestionData.id] === option.key && (
                        <div className="w-2 h-2 bg-indigo-500 rounded-full"></div>
                      )}
                    </div>
                    <span className="text-gray-900">{option.key}. {option.text}</span>
                  </label>
                ))}
              </div>

              {/* Navigation Buttons */}
              <div className="flex justify-between mt-8 pt-6 border-t">
                <button
                  onClick={() => setCurrentQuestion(Math.max(0, currentQuestion - 1))}
                  disabled={currentQuestion === 0}
                  className={`px-4 py-2 rounded-lg font-medium transition ${
                    currentQuestion === 0
                      ? 'bg-gray-100 text-gray-400 cursor-not-allowed'
                      : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
                  }`}
                >
                  Oldingi
                </button>
                
                <button
                  onClick={() => setCurrentQuestion(Math.min(questions.length - 1, currentQuestion + 1))}
                  disabled={currentQuestion === questions.length - 1}
                  className={`px-4 py-2 rounded-lg font-medium transition ${
                    currentQuestion === questions.length - 1
                      ? 'bg-gray-100 text-gray-400 cursor-not-allowed'
                      : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
                  }`}
                >
                  Keyingi
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ExamView;