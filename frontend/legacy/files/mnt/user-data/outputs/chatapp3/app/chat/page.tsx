'use client'
import { useState, useEffect, useRef } from 'react'
import { useRouter } from 'next/navigation'
import { api } from '@/lib/api'
import { User, Message, Conversation } from '@/lib/types'
import Sidebar from '@/components/layout/Sidebar'
import TopBar from '@/components/layout/TopBar'
import MessageBubble from '@/components/chat/MessageBubble'
import TypingIndicator from '@/components/chat/TypingIndicator'
import WelcomeScreen from '@/components/chat/WelcomeScreen'
import ChatInput from '@/components/chat/ChatInput'
import TypingDots from '@/components/chat/TypingDots'

export default function ChatPage() {
  const router = useRouter()
  const [user, setUser] = useState<User | null>(null)
  const [conversations, setConversations] = useState<Conversation[]>([])
  const [activeConvId, setActiveConvId] = useState<number | null>(null)
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [convLoading, setConvLoading] = useState(false)
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  // Auth check + load conversations
  useEffect(() => {
    const stored = localStorage.getItem('user')
    if (!stored) { router.push('/login'); return }
    const u: User = JSON.parse(stored)
    setUser(u)
    loadConversations(u.id)
  }, [router])

  // Auto scroll on new messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  const loadConversations = async (userId: number) => {
    try {
      const convs = await api.getConversations(userId)
      setConversations(convs)
    } catch {
      // silently fail
    }
  }

  const handleSelectConversation = async (convId: number) => {
    setConvLoading(true)
    try {
      const msgs = await api.getMessages(convId)
      setMessages(msgs)
      setActiveConvId(convId)
    } catch {
      // silently fail
    } finally {
      setConvLoading(false)
    }
  }

  const handleNewChat = () => {
    setActiveConvId(null)
    setMessages([])
  }

  const handleSend = async () => {
    if (!input.trim() || loading || !user) return

    const userMsg: Message = { role: 'user', content: input.trim() }
    setMessages(prev => [...prev, userMsg])
    setInput('')
    setLoading(true)

    try {
      const res = await api.sendMessage(user.id, userMsg.content, activeConvId ?? undefined)
      const aiMsg: Message = { role: 'assistant', content: res.response }
      setMessages(prev => [...prev, aiMsg])
      setActiveConvId(res.conversation_id)
      await loadConversations(user.id)
    } catch {
      setMessages(prev => [
        ...prev,
        { role: 'assistant', content: 'Sorry, something went wrong. Please try again.' },
      ])
    } finally {
      setLoading(false)
    }
  }

  const handleSuggestionClick = (text: string) => {
    setInput(text)
  }

  const handleLogout = () => {
    localStorage.removeItem('user')
    router.push('/login')
  }

  if (!user) return null

  return (
    <div style={{ display: 'flex', height: '100vh', overflow: 'hidden', fontFamily: 'DM Sans, sans-serif' }}>

      {/* LEFT — Sidebar */}
      <Sidebar
        isOpen={sidebarOpen}
        user={user}
        conversations={conversations}
        activeConvId={activeConvId}
        onNewChat={handleNewChat}
        onSelectConversation={handleSelectConversation}
        onLogout={handleLogout}
      />

      {/* RIGHT — Main area */}
      <main style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>

        {/* Top bar */}
        <TopBar
          activeConvId={activeConvId}
          onToggleSidebar={() => setSidebarOpen(prev => !prev)}
        />

        {/* Messages area */}
        <div style={{ flex: 1, overflowY: 'auto', padding: '24px' }}>

          {/* Welcome screen when no messages */}
          {messages.length === 0 && !convLoading && (
            <WelcomeScreen
              username={user.username}
              onSuggestionClick={handleSuggestionClick}
            />
          )}

          {/* Loading spinner when switching conversations */}
          {convLoading && (
            <div style={{ display: 'flex', justifyContent: 'center', padding: 40 }}>
              <TypingDots />
            </div>
          )}

          {/* Message list */}
          {messages.map((msg, i) => (
            <MessageBubble key={i} message={msg} />
          ))}

          {/* AI typing indicator */}
          {loading && <TypingIndicator />}

          <div ref={messagesEndRef} />
        </div>

        {/* Input bar */}
        <ChatInput
          value={input}
          onChange={setInput}
          onSend={handleSend}
          disabled={loading}
        />
      </main>
    </div>
  )
}
