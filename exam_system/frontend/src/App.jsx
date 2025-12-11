import React, { useState, useEffect } from 'react';
import { Routes, Route, Navigate, useLocation } from 'react-router-dom';
import AuthPage from './components/AuthPage';
import AdminDashboard from './components/AdminDashboard';
import TeacherDashboard from './components/TeacherDashboard';
import StudentDashboard from './components/StudentDashboard';
import ExamView from './components/ExamView';
import ResultsPage from './components/ResultsPage';

const App = () => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  // Check if user is logged in on initial load
  useEffect(() => {
    const storedUser = localStorage.getItem('currentUser');
    if (storedUser) {
      setUser(JSON.parse(storedUser));
    }
    setLoading(false);
  }, []);

  const handleLogin = (userData) => {
    setUser(userData);
    localStorage.setItem('currentUser', JSON.stringify(userData));
  };

  const handleLogout = () => {
    setUser(null);
    localStorage.removeItem('currentUser');
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-500"></div>
      </div>
    );
  }

  return (
    <Routes>
      <Route 
        path="/" 
        element={
          user ? (
            user.role === 'admin' ? 
              <Navigate to="/admin/dashboard" /> :
            user.role === 'teacher' ?
              <Navigate to="/teacher/dashboard" /> :
            <Navigate to="/student/dashboard" />
          ) : (
            <AuthPage onLogin={handleLogin} />
          )
        } 
      />
      
      <Route 
        path="/admin/*" 
        element={
          user?.role === 'admin' ? 
            <AdminDashboard user={user} onLogout={handleLogout} /> : 
            <Navigate to="/" />
        } 
      />
      
      <Route 
        path="/teacher/*" 
        element={
          user?.role === 'teacher' ? 
            <TeacherDashboard user={user} onLogout={handleLogout} /> : 
            <Navigate to="/" />
        } 
      />
      
      <Route 
        path="/student/*" 
        element={
          user?.role === 'student' ? 
            <StudentDashboard user={user} onLogout={handleLogout} /> : 
            <Navigate to="/" />
        } 
      />
      
      <Route 
        path="/exam/:examId" 
        element={
          user?.role === 'student' ? 
            <ExamView user={user} /> : 
            <Navigate to="/" />
        } 
      />
      
      <Route 
        path="/results/:resultId" 
        element={
          user ? 
            <ResultsPage user={user} /> : 
            <Navigate to="/" />
        } 
      />
    </Routes>
  );
};

export default App;