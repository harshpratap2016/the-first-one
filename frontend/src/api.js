const jsonHeaders = { 'Content-Type': 'application/json' }

export async function register(payload) {
  const res = await fetch('/api/auth/register', {
    method: 'POST',
    headers: jsonHeaders,
    body: JSON.stringify(payload),
  })
  if (!res.ok) throw await res.json()
  return res.json()
}

export async function login(form) {
  const body = new URLSearchParams()
  body.append('username', form.email)
  body.append('password', form.password)
  const res = await fetch('/api/auth/login', {
    method: 'POST',
    body,
  })
  if (!res.ok) throw await res.json()
  return res.json()
}

export async function getMe(token) {
  const res = await fetch('/api/auth/me', {
    headers: { Authorization: `Bearer ${token}` },
  })
  if (!res.ok) throw await res.json()
  return res.json()
}
