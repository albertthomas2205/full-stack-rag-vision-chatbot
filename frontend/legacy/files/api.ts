const BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export const api = {
  async register(username: string, email: string, password: string) {
    const res = await fetch(`${BASE_URL}/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, email, password }),
    })
    if (!res.ok) throw new Error((await res.json()).detail || 'Registration failed')
    return res.json()
  },

  async login(email: string, password: string) {
    const res = await fetch(`${BASE_URL}/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password }),
    })
    if (!res.ok) throw new Error((await res.json()).detail || 'Login failed')
    return res.json()
  },

  async sendMessage(userId: number, message: string, conversationId?: number) {
    const res = await fetch(`${BASE_URL}/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ user_id: userId, message, conversation_id: conversationId }),
    })
    if (!res.ok) throw new Error('Failed to send message')
    return res.json()
  },

  async getConversations(userId: number) {
    const res = await fetch(`${BASE_URL}/conversations/${userId}`)
    if (!res.ok) throw new Error('Failed to fetch conversations')
    return res.json()
  },

  async getMessages(conversationId: number) {
    const res = await fetch(`${BASE_URL}/messages/${conversationId}`)
    if (!res.ok) throw new Error('Failed to fetch messages')
    return res.json()
  },
}
