import { useState, useEffect, useRef } from 'react'
import { useAudioRecorder } from '../hooks/useAudioRecorder'
import { useWebSocket } from '../hooks/useWebSocket'
import { createLiveMeeting, endLiveMeeting } from '../services/api'
import type { Meeting, ActionItem } from '../types'

interface LiveMeetingViewProps {
  onMeetingEnded: (meeting: Meeting) => void
}

const LiveMeetingView = ({ onMeetingEnded }: LiveMeetingViewProps) => {
  const [meeting, setMeeting] = useState<Meeting | null>(null)
  const [subject, setSubject] = useState('')
  const [transcript, setTranscript] = useState<string[]>([])
  const [discussedPoints, setDiscussedPoints] = useState<string[]>([])
  const [actionItems, setActionItems] = useState<ActionItem[]>([])
  const [isStarting, setIsStarting] = useState(false)
  const [isRecording, setIsRecording] = useState(false)
  const [audioChunksSent, setAudioChunksSent] = useState(0)
  const transcriptEndRef = useRef<HTMLDivElement>(null)
  
  const { error: audioError } = useAudioRecorder()
  const { isConnected, sendMessage, lastMessage, error: wsError, connect, disconnect } = useWebSocket()
  
  const mediaRecorderRef = useRef<MediaRecorder | null>(null)
  const streamRef = useRef<MediaStream | null>(null)
  const meetingIdRef = useRef<string | null>(null)
  const isConnectedRef = useRef<boolean>(false)

  // Update connection ref when state changes
  useEffect(() => {
    isConnectedRef.current = isConnected
  }, [isConnected])

  // Handle WebSocket messages
  useEffect(() => {
    if (!lastMessage) return

    switch (lastMessage.type) {
      case 'connected':
        console.log('Connected to meeting:', lastMessage.data)
        isConnectedRef.current = true
        break
      
      case 'transcript':
        const transcriptText = lastMessage.data.text
        if (transcriptText) {
          console.log('Received transcript:', transcriptText)
          setTranscript(prev => [...prev, transcriptText])
        }
        break
      
      case 'mom_update':
        if (lastMessage.data.discussedPoints) {
          setDiscussedPoints(lastMessage.data.discussedPoints)
        }
        if (lastMessage.data.actionItems) {
          setActionItems(lastMessage.data.actionItems)
        }
        break
      
      case 'meeting_ended':
        if (lastMessage.data) {
          const finalMeeting: Meeting = {
            id: meetingIdRef.current!,
            subject: subject,
            date: new Date().toISOString().split('T')[0],
            time: new Date().toTimeString().slice(0, 5),
            status: 'completed',
            discussedPoints: lastMessage.data.discussedPoints || [],
            actionItems: lastMessage.data.actionItems || [],
            transcript: lastMessage.data.transcript || '',
            created_at: new Date().toISOString(),
            updated_at: new Date().toISOString()
          }
          onMeetingEnded(finalMeeting)
        }
        break
      
      case 'error':
        console.error('WebSocket error:', lastMessage.data)
        break
    }
  }, [lastMessage, subject, onMeetingEnded])

  // Auto-scroll transcript
  useEffect(() => {
    transcriptEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [transcript])

  const startLiveMeeting = async () => {
    if (!subject.trim()) {
      alert('Please enter a meeting subject')
      return
    }

    setIsStarting(true)
    try {
      // Create live meeting
      console.log('Creating live meeting...')
      const newMeeting = await createLiveMeeting(subject)
      meetingIdRef.current = newMeeting.id
      setMeeting(newMeeting)
      console.log('Meeting created:', newMeeting.id)

      // Connect WebSocket
      const wsUrl = `ws://localhost:8000/ws/meetings/${newMeeting.id}/stream`
      console.log('Connecting to WebSocket:', wsUrl)
      await connect(wsUrl)
      console.log('WebSocket connected successfully!')

      // Request microphone access
      console.log('Requesting microphone access...')
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          sampleRate: 16000,
          channelCount: 1,
          echoCancellation: true,
          noiseSuppression: true,
        }
      })

      console.log('Microphone access granted')
      streamRef.current = stream

      // Check available MIME types
      const mimeTypes = [
        'audio/webm;codecs=opus',
        'audio/webm',
        'audio/ogg;codecs=opus',
        'audio/mp4'
      ]
      
      let selectedMimeType = ''
      for (const mimeType of mimeTypes) {
        if (MediaRecorder.isTypeSupported(mimeType)) {
          selectedMimeType = mimeType
          console.log('Using MIME type:', mimeType)
          break
        }
      }

      if (!selectedMimeType) {
        throw new Error('No supported audio format found')
      }

      const mediaRecorder = new MediaRecorder(stream, {
        mimeType: selectedMimeType
      })

      const audioChunks: Blob[] = []
      
      mediaRecorder.ondataavailable = async (event) => {
        if (event.data && event.data.size > 0) {
          console.log('Audio chunk received, size:', event.data.size, 'bytes')
          audioChunks.push(event.data)
          
          // Check if WebSocket is connected
          if (!isConnectedRef.current) {
            console.warn('WebSocket not connected, skipping audio chunk')
            return
          }

          // Convert blob to base64
          const reader = new FileReader()
          reader.onerror = (error) => {
            console.error('Error reading audio blob:', error)
          }
          reader.onloadend = () => {
            try {
              const base64data = reader.result as string
              const base64 = base64data.split(',')[1] // Remove data:audio/webm;base64, prefix
              
              console.log('Sending audio chunk to server...')
              sendMessage({
                type: 'audio_chunk',
                data: base64
              })
              setAudioChunksSent(prev => prev + 1)
            } catch (error) {
              console.error('Error sending audio chunk:', error)
            }
          }
          reader.readAsDataURL(event.data)
        } else {
          console.warn('Empty audio chunk received')
        }
      }

      mediaRecorder.onerror = (event) => {
        console.error('MediaRecorder error:', event)
      }

      mediaRecorder.onstart = () => {
        console.log('MediaRecorder started')
      }

      mediaRecorder.onstop = () => {
        console.log('MediaRecorder stopped')
      }

      mediaRecorderRef.current = mediaRecorder
      
      // Start recording with larger chunks for better transcription
      mediaRecorder.start(5000) // Capture chunks every 5 seconds for better audio quality
      setIsRecording(true)
      console.log('MediaRecorder started with 5-second chunks...')
      
      // Also set up interval to manually request data if ondataavailable doesn't fire
      const chunkInterval = setInterval(() => {
        if (mediaRecorder.state === 'recording') {
          console.log('Manually requesting data from MediaRecorder...')
          try {
            mediaRecorder.requestData()
          } catch (e) {
            console.error('Error requesting data:', e)
          }
        } else {
          console.warn('MediaRecorder not in recording state:', mediaRecorder.state)
        }
      }, 5000)
      
      // Store interval ref for cleanup
      ;(mediaRecorder as any).chunkInterval = chunkInterval
      
    } catch (error) {
      console.error('Error starting live meeting:', error)
      const errorMessage = error instanceof Error ? error.message : 'Unknown error'
      alert(`Failed to start live meeting: ${errorMessage}\n\nPlease check:\n1. Microphone permissions\n2. Backend server is running\n3. Browser console for details`)
      
      // Cleanup on error
      if (streamRef.current) {
        streamRef.current.getTracks().forEach(track => track.stop())
        streamRef.current = null
      }
      if (mediaRecorderRef.current) {
        mediaRecorderRef.current.stop()
        mediaRecorderRef.current = null
      }
      disconnect()
    } finally {
      setIsStarting(false)
    }
  }

  const endMeeting = async () => {
    try {
      // Stop recording
      if (mediaRecorderRef.current) {
        // Clear chunk interval
        const chunkInterval = (mediaRecorderRef.current as any).chunkInterval
        if (chunkInterval) {
          clearInterval(chunkInterval)
        }
        mediaRecorderRef.current.stop()
        mediaRecorderRef.current = null
      }
      
      if (streamRef.current) {
        streamRef.current.getTracks().forEach(track => track.stop())
        streamRef.current = null
      }

      // Send end meeting message
      if (isConnected && meetingIdRef.current) {
        sendMessage({ type: 'end_meeting', data: null })
        
        // Wait a bit for final processing
        await new Promise(resolve => setTimeout(resolve, 2000))
        // End meeting via API
        if (meetingIdRef.current) {
          await endLiveMeeting(meetingIdRef.current)
        }
      }

      disconnect()
      setMeeting(null)
      setTranscript([])
      setDiscussedPoints([])
      setActionItems([])
      setIsRecording(false)
      setAudioChunksSent(0)
      meetingIdRef.current = null
    } catch (error) {
      console.error('Error ending meeting:', error)
    }
  }

  if (!meeting) {
    return (
      <div className="bg-white rounded-lg shadow-md p-6">
        <h2 className="text-xl font-semibold mb-4">Start Live Meeting</h2>
        <div className="space-y-4">
          <div>
            <label htmlFor="live-subject" className="block text-sm font-medium text-gray-700 mb-2">
              Meeting Subject *
            </label>
            <input
              id="live-subject"
              type="text"
              value={subject}
              onChange={(e) => setSubject(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
              placeholder="Enter meeting subject"
              disabled={isStarting}
            />
          </div>
          <button
            onClick={startLiveMeeting}
            disabled={isStarting || !subject.trim()}
            className="w-full bg-green-600 text-white py-2 px-4 rounded-md hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-green-500 focus:ring-offset-2 disabled:bg-gray-400 disabled:cursor-not-allowed"
          >
            {isStarting ? 'Starting...' : 'Start Live Meeting'}
          </button>
          {(audioError || wsError) && (
            <div className="text-red-600 text-sm">
              {audioError || wsError}
            </div>
          )}
        </div>
      </div>
    )
  }

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <div className="flex justify-between items-center mb-4">
        <h2 className="text-xl font-semibold">Live Meeting: {subject}</h2>
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2">
            <span className={`w-3 h-3 rounded-full ${isConnected ? 'bg-green-500' : 'bg-red-500'}`}></span>
            <span className="text-sm text-gray-600">
              {isConnected ? 'Connected' : 'Disconnected'}
            </span>
          </div>
          <div className="flex items-center gap-2">
            <span className={`w-3 h-3 rounded-full ${isRecording ? 'bg-red-500 animate-pulse' : 'bg-gray-400'}`}></span>
            <span className="text-sm text-gray-600">
              {isRecording ? 'Recording' : 'Not Recording'}
            </span>
          </div>
          {audioChunksSent > 0 && (
            <span className="text-xs text-gray-500">
              {audioChunksSent} chunks sent
            </span>
          )}
        </div>
      </div>

      <div className="mb-4">
        <button
          onClick={endMeeting}
          className="bg-red-600 text-white py-2 px-4 rounded-md hover:bg-red-700 focus:outline-none focus:ring-2 focus:ring-red-500 focus:ring-offset-2"
        >
          End Meeting
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Live Transcript */}
        <div>
          <h3 className="font-semibold text-gray-700 mb-2">Live Transcript</h3>
          <div className="border border-gray-200 rounded-md p-4 h-96 overflow-y-auto bg-gray-50">
            {transcript.length === 0 ? (
              <div className="text-center space-y-2">
                <p className="text-gray-500">Waiting for audio...</p>
                {!isRecording && (
                  <p className="text-xs text-red-500">Recording not started. Check browser console for errors.</p>
                )}
                {isRecording && audioChunksSent === 0 && (
                  <p className="text-xs text-yellow-500">Recording started. Speak into your microphone...</p>
                )}
                {isRecording && audioChunksSent > 0 && (
                  <p className="text-xs text-blue-500">Audio chunks sent. Speak continuously for 5+ seconds...</p>
                )}
              </div>
            ) : (
              transcript.map((text, index) => (
                <p key={index} className="mb-2 text-sm">
                  {text}
                </p>
              ))
            )}
            <div ref={transcriptEndRef} />
          </div>
        </div>

        {/* Live MOM Updates */}
        <div>
          <h3 className="font-semibold text-gray-700 mb-2">Meeting Summary (Live Updates)</h3>
          <div className="space-y-4">
            <div>
              <h4 className="font-medium text-gray-600 mb-2">Discussed Points</h4>
              {discussedPoints.length > 0 ? (
                <ul className="list-disc list-inside space-y-1 text-sm">
                  {discussedPoints.map((point, index) => (
                    <li key={index}>{point}</li>
                  ))}
                </ul>
              ) : (
                <p className="text-gray-500 text-sm">No points yet...</p>
              )}
            </div>

            <div>
              <h4 className="font-medium text-gray-600 mb-2">Action Items</h4>
              {actionItems.length > 0 ? (
                <div className="space-y-2">
                  {actionItems.map((item, index) => (
                    <div key={index} className="text-sm border-l-2 border-blue-500 pl-2">
                      <p className="font-medium">{item.description}</p>
                      <p className="text-gray-600">Owner: {item.owner}</p>
                      <p className="text-gray-600">Due: {item.dueDate}</p>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-gray-500 text-sm">No action items yet...</p>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default LiveMeetingView

