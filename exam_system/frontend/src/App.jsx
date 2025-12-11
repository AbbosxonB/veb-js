import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import AuthPage from './components/AuthPage';
import AdminDashboard from './components/AdminDashboard';
import TeacherDashboard from './components/TeacherDashboard';
import StudentDashboard from './components/StudentDashboard';
import ExamView from './components/ExamView';
import TestCreateForm from './components/TestCreateForm';
import ResultsPage from './components/ResultsPage';

function App() {
  const [user, setUser] = React.useState(null);

  // Check if user is logged in from localStorage
  React.useEffect(() => {
    const storedUser = localStorage.getItem('user');
    if (storedUser) {
      setUser(JSON.parse(storedUser));
    }
  }, []);

  const handleLogin = (userData) => {
    setUser(userData);
    localStorage.setItem('user', JSON.stringify(userData));
  };

  const handleLogout = () => {
    setUser(null);
    localStorage.removeItem('user');
  };

  return (
    <Router>
      <div className="App">
        <Routes>
          <Route 
            path="/" 
            element={
              user ? (
                user.role === 'admin' ? <Navigate to="/admin/dashboard" /> :
                user.role === 'teacher' ? <Navigate to="/teacher/dashboard" /> :
                <Navigate to="/student/dashboard" />
              ) : <AuthPage onLogin={handleLogin} />
            } 
          />
          <Route 
            path="/admin/dashboard" 
            element={user?.role === 'admin' ? <AdminDashboard user={user} onLogout={handleLogout} /> : <Navigate to="/" />} 
          />
          <Route 
            path="/teacher/dashboard" 
            element={user?.role === 'teacher' ? <TeacherDashboard user={user} onLogout={handleLogout} /> : <Navigate to="/" />} 
          />
          <Route 
            path="/student/dashboard" 
            element={user?.role === 'student' ? <StudentDashboard user={user} onLogout={handleLogout} /> : <Navigate to="/" />} 
          />
          <Route 
            path="/test/create" 
            element={user?.role === 'teacher' ? <TestCreateForm user={user} onLogout={handleLogout} /> : <Navigate to="/" />} 
          />
          <Route 
            path="/exam/:examId" 
            element={<ExamView user={user} />} 
          />
          <Route 
            path="/results/:resultId" 
            element={<ResultsPage user={user} />} 
          />
          <Route 
            path="/login" 
            element={<AuthPage onLogin={handleLogin} />} 
          />
        </Routes>
      </div>
    </Router>
  );
}

export default App;