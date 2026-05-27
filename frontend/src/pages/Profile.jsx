import React, { useState, useEffect } from 'react'
import { getMe } from '../api'

export default function Profile() {
  const [profile, setProfile] = useState(null)
  const [message, setMessage] = useState(null)

  useEffect(() => {
    const load = async () => {
      const token = localStorage.getItem('access_token')
      if (!token) {
        setMessage('Not logged in')
        return
      }
      try {
        const data = await getMe(token)
        setProfile(data)
      } catch (err) {
        setMessage(JSON.stringify(err))
      }
    }
    load()
  }, [])

  if (message) return <div className="message">{message}</div>
  if (!profile) return <div>Loading...</div>

  return (
    <section>
      <h2>Profile</h2>
      <pre>{JSON.stringify(profile, null, 2)}</pre>
    </section>
  )
}
