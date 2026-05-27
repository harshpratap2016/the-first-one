import React, { useState } from 'react'
import { register } from '../api'

export default function Register() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [fullName, setFullName] = useState('')
  const [message, setMessage] = useState(null)

  const submit = async (e) => {
    e.preventDefault()
    try {
      await register({ email, password, full_name: fullName })
      setMessage('Registered successfully — you can now log in')
    } catch (err) {
      setMessage(JSON.stringify(err))
    }
  }

  return (
    <section>
      <h2>Register</h2>
      <form onSubmit={submit} className="form">
        <label>Email<input value={email} onChange={e => setEmail(e.target.value)} required /></label>
        <label>Full name<input value={fullName} onChange={e => setFullName(e.target.value)} /></label>
        <label>Password<input type="password" value={password} onChange={e => setPassword(e.target.value)} required /></label>
        <button type="submit">Register</button>
      </form>
      {message && <div className="message">{message}</div>}
    </section>
  )
}
