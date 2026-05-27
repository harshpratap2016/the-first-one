import React, { useState } from 'react'
import { login } from '../api'

export default function Login() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [message, setMessage] = useState(null)

  const submit = async (e) => {
    e.preventDefault()
    try {
      const data = await login({ email, password })
      localStorage.setItem('access_token', data.access_token)
      setMessage('Logged in — token saved to localStorage')
    } catch (err) {
      setMessage(JSON.stringify(err))
    }
  }

  return (
    <section>
      <h2>Login</h2>
      <form onSubmit={submit} className="form">
        <label>Email<input value={email} onChange={e => setEmail(e.target.value)} required /></label>
        <label>Password<input type="password" value={password} onChange={e => setPassword(e.target.value)} required /></label>
        <button type="submit">Login</button>
      </form>
      {message && <div className="message">{message}</div>}
    </section>
  )
}
