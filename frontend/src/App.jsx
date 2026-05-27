import React, { useState, useEffect } from 'react'
import Register from './pages/Register'
import Login from './pages/Login'
import Profile from './pages/Profile'

function App() {
  const [route, setRoute] = useState(window.location.hash.replace('#', '') || '/')

  useEffect(() => {
    const onHash = () => setRoute(window.location.hash.replace('#', '') || '/')
    window.addEventListener('hashchange', onHash)
    return () => window.removeEventListener('hashchange', onHash)
  }, [])

  return (
    <div className="app">
      <header>
        <h1>The First One</h1>
        <nav>
          <a href="#/">Home</a>
          <a href="#/register">Register</a>
          <a href="#/login">Login</a>
          <a href="#/profile">Profile</a>
        </nav>
      </header>
      <main>
        {route === '/register' && <Register />}
        {route === '/login' && <Login />}
        {route === '/profile' && <Profile />}
        {route === '/' && (
          <div>
            <p>Welcome — use the links to register or login.</p>
          </div>
        )}
      </main>
    </div>
  )
}

export default App
