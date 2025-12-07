import { useEffect, useRef, useState, useCallback } from 'react'

interface WebSocketMessage {
  type: string
  data: any
}

interface UseWebSocketReturn {
  isConnected: boolean
  sendMessage: (message: WebSocketMessage) => void
  lastMessage: WebSocketMessage | null
  error: string | null
  connect: (url: string) => Promise<void>
  disconnect: () => void
}

export const useWebSocket = (): UseWebSocketReturn => {
  const [isConnected, setIsConnected] = useState(false)
  const [lastMessage, setLastMessage] = useState<WebSocketMessage | null>(null)
  const [error, setError] = useState<string | null>(null)
  const wsRef = useRef<WebSocket | null>(null)

  const connect = useCallback((url: string): Promise<void> => {
    return new Promise((resolve, reject) => {
      try {
        const ws = new WebSocket(url)
        let resolved = false
        
        const timeout = setTimeout(() => {
          if (!resolved) {
            resolved = true
            ws.close()
            const error = 'WebSocket connection timeout'
            setError(error)
            reject(new Error(error))
          }
        }, 10000)
        
        ws.onopen = () => {
          if (!resolved) {
            resolved = true
            clearTimeout(timeout)
            setIsConnected(true)
            setError(null)
            console.log('WebSocket connected')
            resolve()
          }
        }
        
        ws.onmessage = (event) => {
          try {
            const message = JSON.parse(event.data)
            setLastMessage(message)
          } catch (err) {
            console.error('Error parsing WebSocket message:', err)
          }
        }
        
        ws.onerror = (err) => {
          if (!resolved) {
            resolved = true
            clearTimeout(timeout)
            const error = 'WebSocket connection failed'
            setError(error)
            console.error('WebSocket error:', err)
            reject(new Error(error))
          } else {
            setError('WebSocket error occurred')
            console.error('WebSocket error:', err)
          }
        }
        
        ws.onclose = () => {
          setIsConnected(false)
          console.log('WebSocket disconnected')
        }
        
        wsRef.current = ws
      } catch (err) {
        const error = 'Failed to connect WebSocket'
        setError(error)
        console.error('WebSocket connection error:', err)
        reject(err)
      }
    })
  }, [])

  const disconnect = useCallback(() => {
    if (wsRef.current) {
      wsRef.current.close()
      wsRef.current = null
      setIsConnected(false)
    }
  }, [])

  const sendMessage = useCallback((message: WebSocketMessage) => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      try {
        wsRef.current.send(JSON.stringify(message))
      } catch (err) {
        console.error('Error sending message:', err)
        setError('Failed to send message')
      }
    } else {
      console.error('WebSocket is not connected')
      setError('WebSocket is not connected')
    }
  }, [])

  useEffect(() => {
    return () => {
      disconnect()
    }
  }, [disconnect])

  return {
    isConnected,
    sendMessage,
    lastMessage,
    error,
    connect,
    disconnect
  }
}


