import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate, Link, useNavigate, useParams } from 'react-router-dom';
import axios from 'axios';

const API_BASE = {
  auth: 'http://localhost:5001',
  course: 'http://localhost:5002',
  content: 'http://localhost:5003',
  enrollment: 'http://localhost:5004',
  quiz: 'http://localhost:5005',
};

// Auth Context
const AuthContext = React.createContext();

function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(localStorage.getItem('token'));

  useEffect(() => {
    if (token) {
      axios.post(`${API_BASE.auth}/verify`, { token })
        .then(res => setUser(res.data.user))
        .catch(() => {
          localStorage.removeItem('token');
          setToken(null);
        });
    }
  }, [token]);

  const login = (newToken, userData) => {
    localStorage.setItem('token', newToken);
    setToken(newToken);
    setUser(userData);
  };

  const logout = () => {
    localStorage.removeItem('token');
    setToken(null);
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, token, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

// Login Page
function LoginPage() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [isRegister, setIsRegister] = useState(false);
  const [error, setError] = useState('');
  const navigate = useNavigate();
  const { login } = React.useContext(AuthContext);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    
    try {
      const endpoint = isRegister ? '/register' : '/login';
      const res = await axios.post(`${API_BASE.auth}${endpoint}`, { email, password });
      login(res.data.token, res.data.user);
      navigate('/dashboard');
    } catch (err) {
      setError(err.response?.data?.error || 'Authentication failed');
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center p-4">
      <div className="bg-white rounded-lg shadow-xl p-8 w-full max-w-md">
        <h1 className="text-3xl font-bold text-center mb-6 text-gray-800">
          {isRegister ? 'Register' : 'Login'}
        </h1>
        
        {error && (
          <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-4">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Email</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              required
            />
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Password</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              required
            />
          </div>

          <button
            type="submit"
            className="w-full bg-blue-600 text-white py-2 rounded-lg hover:bg-blue-700 transition font-semibold"
          >
            {isRegister ? 'Register' : 'Login'}
          </button>
        </form>

        <p className="text-center mt-4 text-gray-600">
          {isRegister ? 'Already have an account?' : "Don't have an account?"}
          <button
            onClick={() => setIsRegister(!isRegister)}
            className="text-blue-600 hover:underline ml-1 font-medium"
          >
            {isRegister ? 'Login' : 'Register'}
          </button>
        </p>
      </div>
    </div>
  );
}

// Dashboard Page
function Dashboard() {
  const [courses, setCourses] = useState([]);
  const [enrolledCourseIds, setEnrolledCourseIds] = useState([]);
  const { user, logout } = React.useContext(AuthContext);
  const navigate = useNavigate();

  useEffect(() => {
    fetchCourses();
    fetchEnrollments();
  }, []);

  const fetchCourses = async () => {
    try {
      const res = await axios.get(`${API_BASE.course}/courses`);
      setCourses(res.data);
    } catch (err) {
      console.error('Failed to fetch courses', err);
    }
  };

  const fetchEnrollments = async () => {
    try {
      const res = await axios.get(`${API_BASE.enrollment}/enrollments/user/${user.user_id}`);
      setEnrolledCourseIds(res.data.map(e => e.course_id));
    } catch (err) {
      console.error('Failed to fetch enrollments', err);
    }
  };

  const handleEnroll = async (courseId) => {
    try {
      await axios.post(`${API_BASE.enrollment}/enrollments`, {
        user_id: user.user_id,
        course_id: courseId
      });
      fetchEnrollments();
    } catch (err) {
      alert(err.response?.data?.error || 'Enrollment failed');
    }
  };

  const enrolledCourses = courses.filter(c => enrolledCourseIds.includes(c.id));
  const availableCourses = courses.filter(c => !enrolledCourseIds.includes(c.id));

  return (
    <div className="min-h-screen bg-gray-100">
      <nav className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 flex justify-between items-center">
          <h1 className="text-2xl font-bold text-blue-600">E-Learning Platform</h1>
          <div className="flex items-center space-x-4">
            <span className="text-gray-700">{user?.email}</span>
            <button
              onClick={logout}
              className="bg-red-500 text-white px-4 py-2 rounded-lg hover:bg-red-600 transition"
            >
              Logout
            </button>
          </div>
        </div>
      </nav>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <section className="mb-12">
          <h2 className="text-3xl font-bold text-gray-800 mb-6">My Enrolled Courses</h2>
          {enrolledCourses.length === 0 ? (
            <p className="text-gray-600">You haven't enrolled in any courses yet.</p>
          ) : (
            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
              {enrolledCourses.map(course => (
                <div key={course.id} className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition">
                  <h3 className="text-xl font-semibold text-gray-800 mb-2">{course.title}</h3>
                  <p className="text-gray-600 mb-4">{course.description}</p>
                  <button
                    onClick={() => navigate(`/course/${course.id}`)}
                    className="w-full bg-blue-600 text-white py-2 rounded-lg hover:bg-blue-700 transition"
                  >
                    Continue Learning
                  </button>
                </div>
              ))}
            </div>
          )}
        </section>

        <section>
          <h2 className="text-3xl font-bold text-gray-800 mb-6">Available Courses</h2>
          {availableCourses.length === 0 ? (
            <p className="text-gray-600">No more courses available.</p>
          ) : (
            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
              {availableCourses.map(course => (
                <div key={course.id} className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition">
                  <h3 className="text-xl font-semibold text-gray-800 mb-2">{course.title}</h3>
                  <p className="text-gray-600 mb-4">{course.description}</p>
                  <button
                    onClick={() => handleEnroll(course.id)}
                    className="w-full bg-green-600 text-white py-2 rounded-lg hover:bg-green-700 transition"
                  >
                    Enroll Now
                  </button>
                </div>
              ))}
            </div>
          )}
        </section>
      </div>
    </div>
  );
}

// Course Detail Page
function CourseDetail() {
  const { courseId } = useParams();
  const [course, setCourse] = useState(null);
  const [lessons, setLessons] = useState([]);
  const [progress, setProgress] = useState({});
  const { user } = React.useContext(AuthContext);
  const navigate = useNavigate();

  useEffect(() => {
    fetchCourse();
    fetchLessons();
    fetchProgress();
  }, [courseId]);

  const fetchCourse = async () => {
    try {
      const res = await axios.get(`${API_BASE.course}/courses/${courseId}`);
      setCourse(res.data);
    } catch (err) {
      console.error('Failed to fetch course', err);
    }
  };

  const fetchLessons = async () => {
    try {
      const res = await axios.get(`${API_BASE.content}/lessons/course/${courseId}`);
      setLessons(res.data);
    } catch (err) {
      console.error('Failed to fetch lessons', err);
    }
  };

  const fetchProgress = async () => {
    try {
      const res = await axios.get(`${API_BASE.enrollment}/progress/user/${user.user_id}/course/${courseId}`);
      const progressMap = {};
      res.data.forEach(p => {
        progressMap[p.lesson_id] = p.completed;
      });
      setProgress(progressMap);
    } catch (err) {
      console.error('Failed to fetch progress', err);
    }
  };

  const markComplete = async (lessonId) => {
    try {
      await axios.post(`${API_BASE.enrollment}/progress`, {
        user_id: user.user_id,
        lesson_id: lessonId,
        completed: true
      });
      setProgress({ ...progress, [lessonId]: true });
    } catch (err) {
      console.error('Failed to mark progress', err);
    }
  };

  if (!course) return <div className="p-8">Loading...</div>;

  return (
    <div className="min-h-screen bg-gray-100">
      <nav className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <button
            onClick={() => navigate('/dashboard')}
            className="text-blue-600 hover:underline"
          >
            ← Back to Dashboard
          </button>
        </div>
      </nav>

      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <h1 className="text-4xl font-bold text-gray-800 mb-4">{course.title}</h1>
        <p className="text-gray-600 mb-8">{course.description}</p>

        <h2 className="text-2xl font-bold text-gray-800 mb-4">Lessons</h2>
        <div className="space-y-4">
          {lessons.map(lesson => (
            <div key={lesson.id} className="bg-white rounded-lg shadow-md p-6">
              <div className="flex justify-between items-start">
                <div className="flex-1">
                  <h3 className="text-xl font-semibold text-gray-800 mb-2">{lesson.title}</h3>
                  <p className="text-sm text-gray-500 mb-2">Type: {lesson.content_type}</p>
                  {lesson.content_type === 'text' && (
                    <p className="text-gray-700">{lesson.content_data}</p>
                  )}
                  {lesson.content_type === 'video' && (
                    <a href={lesson.content_data} target="_blank" rel="noopener noreferrer" className="text-blue-600 hover:underline">
                      Watch Video
                    </a>
                  )}
                </div>
                <div className="ml-4">
                  {progress[lesson.id] ? (
                    <span className="bg-green-100 text-green-800 px-3 py-1 rounded-full text-sm font-medium">
                      ✓ Completed
                    </span>
                  ) : (
                    <button
                      onClick={() => markComplete(lesson.id)}
                      className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition"
                    >
                      Mark Complete
                    </button>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

// Protected Route
function ProtectedRoute({ children }) {
  const { user } = React.useContext(AuthContext);
  return user ? children : <Navigate to="/login" />;
}

// Main App
function App() {
  return (
    <AuthProvider>
      <Router>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/dashboard" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
          <Route path="/course/:courseId" element={<ProtectedRoute><CourseDetail /></ProtectedRoute>} />
          <Route path="/" element={<Navigate to="/dashboard" />} />
        </Routes>
      </Router>
    </AuthProvider>
  );
}

export default App;
