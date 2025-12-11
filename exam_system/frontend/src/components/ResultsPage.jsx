import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import axios from 'axios';

const ResultsPage = ({ user }) => {
  const { resultId } = useParams();
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(true);

  const apiUrl = 'http://localhost:8000/api';

  useEffect(() => {
    fetchResult();
  }, []);

  const fetchResult = async () => {
    try {
      // Since we don't have a specific endpoint for getting results by ID, 
      // we'll simulate the data or redirect to dashboard
      // In a real implementation, there would be an endpoint like /api/results/{id}/
      
      // For now, let's redirect to the dashboard
      setTimeout(() => {
        window.location.href = `/${user.role}/dashboard`;
      }, 3000);
      
      setLoading(false);
    } catch (error) {
      console.error('Error fetching result:', error);
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-500 mx-auto mb-4"></div>
          <p className="text-gray-600">Natijalar yuklanmoqda...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="bg-white rounded-lg shadow-lg p-8">
          <div className="text-center mb-8">
            <h1 className="text-3xl font-bold text-gray-900 mb-2">Imtihon natijalari</h1>
            <p className="text-gray-600">Sizning imtihon natijalaringiz quyida keltirilgan</p>
          </div>

          {result ? (
            <div className="space-y-6">
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <div className="bg-blue-50 p-6 rounded-lg text-center">
                  <div className="text-3xl font-bold text-blue-600">{result.score}</div>
                  <div className="text-gray-600 mt-1">Umumiy ball</div>
                </div>
                <div className="bg-green-50 p-6 rounded-lg text-center">
                  <div className="text-3xl font-bold text-green-600">{result.correct_answers}</div>
                  <div className="text-gray-600 mt-1">To'g'ri javoblar</div>
                </div>
                <div className="bg-purple-50 p-6 rounded-lg text-center">
                  <div className="text-3xl font-bold text-purple-600">{result.total_questions}</div>
                  <div className="text-gray-600 mt-1">Jami savollar</div>
                </div>
              </div>

              <div className="border-t pt-6">
                <h2 className="text-xl font-semibold text-gray-900 mb-4">Tafsilotlar</h2>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <p className="text-gray-600"><span className="font-medium">Imtihon:</span> {result.exam_title}</p>
                    <p className="text-gray-600"><span className="font-medium">Fan:</span> {result.exam_subject}</p>
                  </div>
                  <div>
                    <p className="text-gray-600"><span className="font-medium">Urinish:</span> #{result.attempt_number}</p>
                    <p className="text-gray-600"><span className="font-medium">Sana:</span> {result.completed_at}</p>
                  </div>
                </div>
              </div>
            </div>
          ) : (
            <div className="text-center py-8">
              <div className="text-2xl font-bold text-gray-900 mb-2">Natijalar tez orada!</div>
              <p className="text-gray-600 mb-4">Sizning natijalaringiz tizimda saqlanmoqda. Birozdan keyin sahifa avtomatik yangilanadi.</p>
              <p className="text-gray-500">Agar sahifa yangilanmasa, <a href={`/${user.role}/dashboard`} className="text-blue-600 hover:underline">bosh sahifaga qayting</a>.</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default ResultsPage;