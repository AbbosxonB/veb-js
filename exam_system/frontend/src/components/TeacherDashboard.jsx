import React, { useState, useEffect } from 'react';
import axios from 'axios';

const TeacherDashboard = ({ user, onLogout }) => {
  const [stats, setStats] = useState({});
  const [exams, setExams] = useState([]);
  const [activeTab, setActiveTab] = useState('dashboard');
  const [loading, setLoading] = useState(true);
  const [examForm, setExamForm] = useState({
    title: '',
    subject_id: '',
    duration_minutes: 60,
    points_per_question: 1,
    status: 'closed',
    start_date: '',
    end_date: ''
  });
  const [subjects, setSubjects] = useState([]);

  const apiUrl = 'http://localhost:8000/api';

  useEffect(() => {
    fetchDashboardData();
    fetchExams();
    fetchSubjects();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const response = await axios.get(`${apiUrl}/dashboard/`);
      setStats(response.data.stats);
      setLoading(false);
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
      setLoading(false);
    }
  };

  const fetchExams = async () => {
    try {
      const response = await axios.get(`${apiUrl}/exams/`);
      setExams(response.data.exams || []);
    } catch (error) {
      console.error('Error fetching exams:', error);
    }
  };

  const fetchSubjects = async () => {
    try {
      // Since there's no specific endpoint for subjects, we'll simulate
      const mockSubjects = [
        { id: 1, name: 'Matematika', teacher_id: user.id },
        { id: 2, name: 'Ingliz tili', teacher_id: user.id },
        { id: 3, name: 'Tarix', teacher_id: user.id },
      ];
      setSubjects(mockSubjects);
    } catch (error) {
      console.error('Error fetching subjects:', error);
    }
  };

  const handleCreateExam = async (e) => {
    e.preventDefault();
    try {
      const response = await axios.post(`${apiUrl}/exams/`, examForm);
      if (response.data.success) {
        setExams([...exams, response.data.exam]);
        setExamForm({
          title: '',
          subject_id: '',
          duration_minutes: 60,
          points_per_question: 1,
          status: 'closed',
          start_date: '',
          end_date: ''
        });
        setActiveTab('exams');
      }
    } catch (error) {
      console.error('Error creating exam:', error);
    }
  };

  const handleUpdateExam = async (examId, updates) => {
    try {
      const response = await axios.put(`${apiUrl}/exams/${examId}/`, updates);
      if (response.data.success) {
        setExams(exams.map(exam => 
          exam.id === examId ? { ...exam, ...response.data.exam } : exam
        ));
      }
    } catch (error) {
      console.error('Error updating exam:', error);
    }
  };

  const handleDeleteExam = async (examId) => {
    if (window.confirm('Haqiqatdan ham ushbu imtihonni o\'chirmoqchimisiz?')) {
      try {
        await axios.delete(`${apiUrl}/exams/${examId}/`);
        setExams(exams.filter(exam => exam.id !== examId));
      } catch (error) {
        console.error('Error deleting exam:', error);
      }
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-500"></div>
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
              <h1 className="text-xl font-semibold text-gray-900">O'qituvchi Paneli</h1>
            </div>
            <div className="flex items-center space-x-4">
              <span className="text-sm text-gray-600">Xush kelibsiz, {user.username}</span>
              <button
                onClick={onLogout}
                className="bg-red-600 text-white px-4 py-2 rounded-lg hover:bg-red-700 transition-colors"
              >
                Chiqish
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Navigation Tabs */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-6">
        <div className="border-b border-gray-200">
          <nav className="-mb-px flex space-x-8">
            {[
              { name: 'dashboard', label: 'Dashboard' },
              { name: 'exams', label: 'Imtihonlar' },
              { name: 'create', label: 'Imtihon yaratish' },
            ].map((tab) => (
              <button
                key={tab.name}
                onClick={() => setActiveTab(tab.name)}
                className={`whitespace-nowrap py-4 px-1 border-b-2 font-medium text-sm ${
                  activeTab === tab.name
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                {tab.label}
              </button>
            ))}
          </nav>
        </div>
      </div>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        {activeTab === 'dashboard' && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
            <div className="bg-white p-6 rounded-lg shadow">
              <h3 className="text-lg font-medium text-gray-900">Jami imtihonlar</h3>
              <p className="text-3xl font-bold text-blue-600">{stats.total_exams || 0}</p>
            </div>
            <div className="bg-white p-6 rounded-lg shadow">
              <h3 className="text-lg font-medium text-gray-900">Sizning fanningizdagi talabalar</h3>
              <p className="text-3xl font-bold text-green-600">{stats.total_students_in_subjects || 0}</p>
            </div>
          </div>
        )}

        {activeTab === 'exams' && (
          <div className="space-y-6">
            <div className="bg-white rounded-lg shadow overflow-hidden">
              <div className="px-6 py-4 border-b border-gray-200">
                <h2 className="text-lg font-medium text-gray-900">Imtihonlar ro'yxati</h2>
              </div>
              <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Nomi
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Fan
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Davomiyligi
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Status
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Actions
                      </th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {exams.map((exam) => (
                      <tr key={exam.id}>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                          {exam.title}
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                          {exam.subject}
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                          {exam.duration_minutes} daqiqa
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                          <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                            exam.status === 'open' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                          }`}>
                            {exam.status === 'open' ? 'Ochiq' : 'Yopiq'}
                          </span>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm font-medium space-x-2">
                          <button
                            onClick={() => handleUpdateExam(exam.id, { status: exam.status === 'open' ? 'closed' : 'open' })}
                            className={`${
                              exam.status === 'open' ? 'text-red-600 hover:text-red-900' : 'text-green-600 hover:text-green-900'
                            }`}
                          >
                            {exam.status === 'open' ? 'Yopish' : 'Ochish'}
                          </button>
                          <button
                            onClick={() => {
                              // Navigate to questions page or import
                              window.location.href = `/teacher/exam/${exam.id}/questions`;
                            }}
                            className="text-blue-600 hover:text-blue-900"
                          >
                            Savollar
                          </button>
                          <button
                            onClick={() => handleDeleteExam(exam.id)}
                            className="text-red-600 hover:text-red-900"
                          >
                            O'chirish
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'create' && (
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-lg font-medium text-gray-900 mb-6">Yangi imtihon yaratish</h2>
            <form onSubmit={handleCreateExam} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Imtihon nomi
                </label>
                <input
                  type="text"
                  value={examForm.title}
                  onChange={(e) => setExamForm({ ...examForm, title: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  required
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Fan
                </label>
                <select
                  value={examForm.subject_id}
                  onChange={(e) => setExamForm({ ...examForm, subject_id: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  required
                >
                  <option value="">Fan tanlang</option>
                  {subjects.map(subject => (
                    <option key={subject.id} value={subject.id}>
                      {subject.name}
                    </option>
                  ))}
                </select>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Davomiyligi (daqiqa)
                  </label>
                  <input
                    type="number"
                    value={examForm.duration_minutes}
                    onChange={(e) => setExamForm({ ...examForm, duration_minutes: parseInt(e.target.value) })}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    min="1"
                    required
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Har bir savol uchun ball
                  </label>
                  <input
                    type="number"
                    value={examForm.points_per_question}
                    onChange={(e) => setExamForm({ ...examForm, points_per_question: parseInt(e.target.value) })}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    min="1"
                    required
                  />
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Status
                </label>
                <select
                  value={examForm.status}
                  onChange={(e) => setExamForm({ ...examForm, status: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                >
                  <option value="closed">Yopiq</option>
                  <option value="open">Ochiq</option>
                </select>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Boshlanish sanasi
                  </label>
                  <input
                    type="datetime-local"
                    value={examForm.start_date}
                    onChange={(e) => setExamForm({ ...examForm, start_date: e.target.value })}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Tugash sanasi
                  </label>
                  <input
                    type="datetime-local"
                    value={examForm.end_date}
                    onChange={(e) => setExamForm({ ...examForm, end_date: e.target.value })}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                </div>
              </div>

              <button
                type="submit"
                className="w-full bg-blue-600 text-white py-3 rounded-lg hover:bg-blue-700 transition-colors mt-4"
              >
                Imtihon yaratish
              </button>
            </form>
          </div>
        )}
      </main>
    </div>
  );
};

export default TeacherDashboard;