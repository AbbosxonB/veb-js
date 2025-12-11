import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { useNavigate } from 'react-router-dom';

const TestCreateForm = ({ user, onLogout }) => {
  const navigate = useNavigate();
  const [formData, setFormData] = useState({
    title: '',
    subject_id: '',
    duration_minutes: 60,
    points_per_question: 1,
    status: 'closed'
  });
  const [subjects, setSubjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  useEffect(() => {
    fetchSubjects();
  }, []);

  const fetchSubjects = async () => {
    try {
      // In a real system, we'd fetch subjects assigned to this teacher
      // For now, we'll create a mock response
      const mockSubjects = [
        { id: 1, name: 'Matematika', teacher_name: user?.username },
        { id: 2, name: 'Ingliz tili', teacher_name: user?.username },
        { id: 3, name: 'Fizika', teacher_name: user?.username }
      ];
      setSubjects(mockSubjects);
    } catch (error) {
      console.error('Error fetching subjects:', error);
      setError('Fanlar ro\'yxatini olishda xatolik yuz berdi');
    } finally {
      setLoading(false);
    }
  };

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData({
      ...formData,
      [name]: value
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    setError('');
    setSuccess('');

    try {
      const response = await axios.post('http://localhost:8000/api/exams/', formData);
      if (response.data.success) {
        setSuccess('Imtihon muvaffaqiyatli yaratildi!');
        // Reset form
        setFormData({
          title: '',
          subject_id: '',
          duration_minutes: 60,
          points_per_question: 1,
          status: 'closed'
        });
        
        // Optionally redirect after a delay
        setTimeout(() => {
          navigate('/teacher/dashboard');
        }, 2000);
      }
    } catch (error) {
      console.error('Error creating exam:', error);
      setError(error.response?.data?.error || 'Imtihon yaratishda xatolik yuz berdi');
    } finally {
      setSubmitting(false);
    }
  };

  const handleLogoutClick = () => {
    onLogout();
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Yuklanmoqda...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center">
              <h1 className="text-xl font-semibold text-gray-900">Imtihon yaratish</h1>
            </div>
            <div className="flex items-center space-x-4">
              <span className="text-sm text-gray-600">Xush kelibsiz, {user?.username}</span>
              <button
                onClick={handleLogoutClick}
                className="bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded-lg text-sm font-medium transition"
              >
                Chiqish
              </button>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="bg-white rounded-lg shadow-sm border p-6">
          <h2 className="text-2xl font-bold text-gray-900 mb-6">Yangi imtihon yaratish</h2>
          
          {error && (
            <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg mb-6">
              {error}
            </div>
          )}
          
          {success && (
            <div className="bg-green-50 border border-green-200 text-green-700 px-4 py-3 rounded-lg mb-6">
              {success}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-6">
            <div>
              <label htmlFor="title" className="block text-sm font-medium text-gray-700 mb-2">
                Imtihon nomi *
              </label>
              <input
                type="text"
                id="title"
                name="title"
                value={formData.title}
                onChange={handleInputChange}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition"
                placeholder="Imtihon nomini kiriting"
                required
              />
            </div>

            <div>
              <label htmlFor="subject_id" className="block text-sm font-medium text-gray-700 mb-2">
                Fan *
              </label>
              <select
                id="subject_id"
                name="subject_id"
                value={formData.subject_id}
                onChange={handleInputChange}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition"
                required
              >
                <option value="">Fan tanlang</option>
                {subjects.map((subject) => (
                  <option key={subject.id} value={subject.id}>
                    {subject.name} - {subject.teacher_name}
                  </option>
                ))}
              </select>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <label htmlFor="duration_minutes" className="block text-sm font-medium text-gray-700 mb-2">
                  Davomiyligi (daqiqa) *
                </label>
                <input
                  type="number"
                  id="duration_minutes"
                  name="duration_minutes"
                  value={formData.duration_minutes}
                  onChange={handleInputChange}
                  min="1"
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition"
                  required
                />
              </div>

              <div>
                <label htmlFor="points_per_question" className="block text-sm font-medium text-gray-700 mb-2">
                  Har bir savol uchun ball *
                </label>
                <input
                  type="number"
                  id="points_per_question"
                  name="points_per_question"
                  value={formData.points_per_question}
                  onChange={handleInputChange}
                  min="1"
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition"
                  required
                />
              </div>
            </div>

            <div>
              <label htmlFor="status" className="block text-sm font-medium text-gray-700 mb-2">
                Holati
              </label>
              <select
                id="status"
                name="status"
                value={formData.status}
                onChange={handleInputChange}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition"
              >
                <option value="closed">Yopiq (imtihon hali boshlanmagan)</option>
                <option value="open">Ochiq (talabalar imtihonga kirishi mumkin)</option>
              </select>
            </div>

            <div className="flex justify-end space-x-4 pt-4">
              <button
                type="button"
                onClick={() => navigate('/teacher/dashboard')}
                className="bg-gray-200 hover:bg-gray-300 text-gray-800 px-6 py-3 rounded-lg font-medium transition"
              >
                Bekor qilish
              </button>
              <button
                type="submit"
                disabled={submitting}
                className={`bg-indigo-600 hover:bg-indigo-700 text-white px-6 py-3 rounded-lg font-medium transition ${
                  submitting ? 'opacity-50 cursor-not-allowed' : ''
                }`}
              >
                {submitting ? 'Yaratilmoqda...' : 'Imtihon yaratish'}
              </button>
            </div>
          </form>

          <div className="mt-8 pt-8 border-t">
            <h3 className="text-lg font-medium text-gray-900 mb-4">Qo'shimcha funksiyalar</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <button
                onClick={() => navigate('/teacher/dashboard')}
                className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-3 rounded-lg font-medium transition text-left"
              >
                <div className="font-semibold">Savollar import qilish</div>
                <div className="text-sm opacity-90 mt-1">Excel fayl orqali savollar qo'shish</div>
              </button>
              <button
                onClick={() => navigate('/teacher/dashboard')}
                className="bg-purple-600 hover:bg-purple-700 text-white px-4 py-3 rounded-lg font-medium transition text-left"
              >
                <div className="font-semibold">Imtihon statistikasi</div>
                <div className="text-sm opacity-90 mt-1">Imtihon natijalarini ko'rish</div>
              </button>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
};

export default TestCreateForm;