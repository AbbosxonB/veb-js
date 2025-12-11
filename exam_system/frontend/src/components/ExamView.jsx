import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import axios from 'axios';

const ExamView = ({ user }) => {
  const { examId } = useParams();
  const [examData, setExamData] = useState(null);
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [answers, setAnswers] = useState({});
  const [timeLeft, setTimeLeft] = useState(0);
  const [loading, setLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [examStarted, setExamStarted] = useState(false);

  const apiUrl = 'http://localhost:8000/api';

  // Start exam
  const startExam = async () => {
    try {
      const response = await axios.post(`${apiUrl}/exams/${examId}/start/`);
      if (response.data.success) {
        setExamData(response.data);
        setTimeLeft(response.data.duration_minutes * 60); // Convert to seconds
        setExamStarted(true);
        setLoading(false);
      }
    } catch (error) {
      console.error('Error starting exam:', error);
      setLoading(false);
    }
  };

  // Timer effect
  useEffect(() => {
    let timer;
    if (examStarted && timeLeft > 0) {
      timer = setInterval(() => {
        setTimeLeft(prev => {
          if (prev <= 1) {
            clearInterval(timer);
            handleSubmitExam();
            return 0;
          }
          return prev - 1;
        });
      }, 1000);
    }
    return () => clearInterval(timer);
  }, [examStarted, timeLeft]);

  // Handle answer selection
  const handleAnswerSelect = (questionId, option) => {
    setAnswers(prev => ({
      ...prev,
      [questionId]: option
    }));
  };

  // Navigate between questions
  const goToQuestion = (index) => {
    setCurrentQuestionIndex(index);
  };

  // Submit exam
  const handleSubmitExam = async () => {
    if (isSubmitting) return;
    
    setIsSubmitting(true);
    try {
      const response = await axios.post(`${apiUrl}/results/${examData.result_id}/submit/`, {
        answers: Object.entries(answers).map(([question_id, selected_option]) => ({
          question_id: parseInt(question_id),
          selected_option
        })),
        time_spent: examData.duration_minutes * 60 - timeLeft
      });

      if (response.data.success) {
        // Redirect to results page
        window.location.href = `/results/${examData.result_id}`;
      }
    } catch (error) {
      console.error('Error submitting exam:', error);
      setIsSubmitting(false);
    }
  };

  // Format time as MM:SS
  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-500"></div>
      </div>
    );
  }

  if (!examStarted) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="bg-white p-8 rounded-lg shadow-xl max-w-md w-full mx-4">
          <h1 className="text-2xl font-bold text-center text-gray-800 mb-6">
            {examData?.exam_title || 'Imtihon'}
          </h1>
          <div className="text-center mb-6">
            <p className="text-gray-600 mb-2">Davomiyligi: {examData?.duration_minutes || 'N/A'} daqiqa</p>
            <p className="text-gray-600">Savollar soni: {examData?.questions?.length || 'N/A'}</p>
          </div>
          <button
            onClick={startExam}
            className="w-full bg-blue-600 text-white py-3 rounded-lg hover:bg-blue-700 transition-colors"
          >
            Imtihonga kirish
          </button>
        </div>
      </div>
    );
  }

  const currentQuestion = examData.questions[currentQuestionIndex];
  const answeredQuestions = Object.keys(answers).length;

  return (
    <div className="exam-container">
      {/* Header with timer */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <h1 className="text-lg font-semibold text-gray-900">
              {examData.exam_title}
            </h1>
            <div className="flex items-center space-x-4">
              <div className="timer-display">
                {formatTime(timeLeft)}
              </div>
              <button
                onClick={handleSubmitExam}
                disabled={isSubmitting}
                className="bg-red-600 text-white px-4 py-2 rounded-lg hover:bg-red-700 transition-colors disabled:opacity-50"
              >
                {isSubmitting ? 'Yuborilmoqda...' : 'Topshirish'}
              </button>
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        <div className="flex flex-col lg:flex-row gap-6">
          {/* Question navigation sidebar */}
          <div className="lg:w-1/4">
            <div className="bg-white rounded-lg shadow p-4">
              <h3 className="font-medium text-gray-900 mb-4">Savollar</h3>
              <div className="grid grid-cols-5 gap-2">
                {examData.questions.map((_, index) => (
                  <button
                    key={index}
                    onClick={() => goToQuestion(index)}
                    className={`nav-dot ${
                      index === currentQuestionIndex 
                        ? 'nav-dot.active' 
                        : answers[examData.questions[index].id] 
                          ? 'nav-dot.answered' 
                          : 'nav-dot.unanswered'
                    }`}
                  >
                    {index + 1}
                  </button>
                ))}
              </div>
              <div className="mt-4 text-sm text-gray-600">
                <p>Javob berilgan: {answeredQuestions}</p>
                <p>Jami: {examData.questions.length}</p>
              </div>
            </div>
          </div>

          {/* Main exam content */}
          <div className="lg:w-3/4">
            <div className="exam-question">
              <div className="flex items-start space-x-3">
                <span className="font-medium text-gray-700">
                  {currentQuestionIndex + 1}. 
                </span>
                <div>
                  <h3 className="text-lg font-medium text-gray-900 mb-4">
                    {currentQuestion.text}
                  </h3>
                  
                  <div className="space-y-2">
                    {currentQuestion.options.map((option, idx) => (
                      <button
                        key={idx}
                        onClick={() => handleAnswerSelect(currentQuestion.id, option.key)}
                        className={`exam-option w-full text-left ${
                          answers[currentQuestion.id] === option.key 
                            ? 'exam-option.selected' 
                            : ''
                        }`}
                      >
                        <span className="font-medium">{option.key}.</span> {option.text}
                      </button>
                    ))}
                  </div>
                </div>
              </div>
            </div>

            {/* Navigation buttons */}
            <div className="flex justify-between mt-6">
              <button
                onClick={() => setCurrentQuestionIndex(prev => Math.max(0, prev - 1))}
                disabled={currentQuestionIndex === 0}
                className="bg-gray-200 text-gray-800 px-4 py-2 rounded-lg hover:bg-gray-300 transition-colors disabled:opacity-50"
              >
                Oldingi
              </button>
              <button
                onClick={() => setCurrentQuestionIndex(prev => Math.min(examData.questions.length - 1, prev + 1))}
                disabled={currentQuestionIndex === examData.questions.length - 1}
                className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50"
              >
                Keyingi
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ExamView;