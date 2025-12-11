import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { useParams, useNavigate } from 'react-router-dom';

const ResultsPage = ({ user }) => {
  const { resultId } = useParams();
  const navigate = useNavigate();
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchResult();
  }, [resultId]);

  const fetchResult = async () => {
    try {
      // Since we don't have a specific API endpoint for individual results in the backend,
      // we'll simulate the result data
      const mockResult = {
        id: resultId,
        exam_title: 'Matematika asoslari',
        exam_subject: 'Matematika',
        score: 85,
        total_questions: 25,
        correct_answers: 21,
        time_spent_seconds: 2847, // 47 minutes 27 seconds
        started_at: new Date().toISOString(),
        completed_at: new Date(Date.now() - 2847000).toISOString(),
        attempt_number: 1,
        answers: [
          { question_id: 1, question_text: '2+2=?', correct_option: 'A', selected_option: 'A', is_correct: true },
          { question_id: 2, question_text: '5*5=?', correct_option: 'C', selected_option: 'B', is_correct: false },
          { question_id: 3, question_text: '10/2=?', correct_option: 'B', selected_option: 'B', is_correct: true },
          // More mock answers would be here in a real implementation
        ]
      };
      setResult(mockResult);
    } catch (error) {
      console.error('Error fetching result:', error);
      setError(error.response?.data?.error || 'Natijani olishda xatolik yuz berdi');
    } finally {
      setLoading(false);
    }
  };

  const formatTime = (seconds) => {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;
    
    if (hours > 0) {
      return `${hours} soat ${minutes} daqiqa ${secs} soniya`;
    } else if (minutes > 0) {
      return `${minutes} daqiqa ${secs} soniya`;
    } else {
      return `${secs} soniya`;
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Natijalar yuklanmoqda...</p>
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

  if (!result) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <p className="text-gray-600">Natija topilmadi</p>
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

  const percentage = Math.round((result.correct_answers / result.total_questions) * 100);

  return (
    <div className="min-h-screen bg-gray-50">
      <main className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="bg-white rounded-lg shadow-sm border p-6 mb-6">
          <div className="flex justify-between items-start mb-6">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">{result.exam_title}</h1>
              <p className="text-gray-600">{result.exam_subject}</p>
              <p className="text-sm text-gray-500 mt-1">Urinish: {result.attempt_number}</p>
            </div>
            <button
              onClick={() => navigate('/student/dashboard')}
              className="bg-gray-200 hover:bg-gray-300 text-gray-800 px-4 py-2 rounded-lg font-medium transition"
            >
              Bosh sahifa
            </button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
            <div className="bg-blue-50 p-4 rounded-lg text-center">
              <div className="text-3xl font-bold text-blue-600">{result.score}</div>
              <div className="text-sm text-blue-800">Umumiy ball</div>
            </div>
            <div className="bg-green-50 p-4 rounded-lg text-center">
              <div className="text-3xl font-bold text-green-600">{result.correct_answers}/{result.total_questions}</div>
              <div className="text-sm text-green-800">To'g'ri javoblar</div>
            </div>
            <div className="bg-purple-50 p-4 rounded-lg text-center">
              <div className="text-3xl font-bold text-purple-600">{percentage}%</div>
              <div className="text-sm text-purple-800">Bajarish foizi</div>
            </div>
          </div>

          <div className="border-t pt-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Imtihon tafsilotlari</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="bg-gray-50 p-4 rounded-lg">
                <div className="text-sm text-gray-600">Boshlanish vaqti</div>
                <div className="font-medium">
                  {new Date(result.started_at).toLocaleString('uz-UZ')}
                </div>
              </div>
              <div className="bg-gray-50 p-4 rounded-lg">
                <div className="text-sm text-gray-600">Tugash vaqti</div>
                <div className="font-medium">
                  {new Date(result.completed_at).toLocaleString('uz-UZ')}
                </div>
              </div>
              <div className="bg-gray-50 p-4 rounded-lg">
                <div className="text-sm text-gray-600">Sarflangan vaqt</div>
                <div className="font-medium">{formatTime(result.time_spent_seconds)}</div>
              </div>
              <div className="bg-gray-50 p-4 rounded-lg">
                <div className="text-sm text-gray-600">Holat</div>
                <div className="font-medium">
                  <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${
                    percentage >= 50 ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                  }`}>
                    {percentage >= 50 ? 'O\'tdi' : 'O\'tmadi'}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Detailed answers section - would be implemented in a real system */}
        <div className="bg-white rounded-lg shadow-sm border p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Savol tafsilotlari</h2>
          <div className="text-gray-600 text-center py-8">
            <p>Savol tafsilotlari yaqinda qo'shiladi</p>
            <p className="text-sm mt-2">Bu bo'limda har bir savol uchun to'g'ri javoblar va talabaning javoblari ko'rsatiladi</p>
          </div>
        </div>
      </main>
    </div>
  );
};

export default ResultsPage;