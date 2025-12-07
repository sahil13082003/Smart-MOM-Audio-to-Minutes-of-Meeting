import { useState, useEffect } from 'react'
import Navbar from './components/Navbar'
import UploadForm from './components/UploadForm'
import CurrentMeetingView from './components/CurrentMeetingView'
import LiveMeetingView from './components/LiveMeetingView'
import MeetingsList from './components/MeetingsList'
import { getMeetings, getMeeting } from './services/api'
import type { Meeting } from './types'

function App() {
  const [currentMeeting, setCurrentMeeting] = useState<Meeting | null>(null)
  const [meetings, setMeetings] = useState<Meeting[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [mode, setMode] = useState<'upload' | 'live'>('upload')

  useEffect(() => {
    loadMeetings()
  }, [])

  const loadMeetings = async () => {
    try {
      const data = await getMeetings()
      setMeetings(data)
    } catch (error) {
      console.error('Failed to load meetings:', error)
    }
  }

  const handleMeetingCreated = async (meetingId: string) => {
    setIsLoading(true)
    // Poll for meeting status
    const pollInterval = setInterval(async () => {
      try {
        const meeting = await getMeeting(meetingId)
        setCurrentMeeting(meeting)
        if (meeting.status === 'completed' || meeting.status === 'failed') {
          clearInterval(pollInterval)
          setIsLoading(false)
          loadMeetings()
        }
      } catch (error) {
        console.error('Failed to poll meeting:', error)
        clearInterval(pollInterval)
        setIsLoading(false)
      }
    }, 3000)
  }

  const handleMeetingSelect = async (meetingId: string) => {
    try {
      const meeting = await getMeeting(meetingId)
      setCurrentMeeting(meeting)
      setMode('upload') // Switch to upload mode to view the meeting
    } catch (error) {
      console.error('Failed to load meeting:', error)
    }
  }

  const handleLiveMeetingEnded = async (meeting: Meeting) => {
    setCurrentMeeting(meeting)
    setMode('upload')
    loadMeetings()
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
      <Navbar />
      <div className="container mx-auto px-4 py-8">
        {/* Mode Toggle */}
        <div className="mb-8 flex gap-4 justify-center">
          <button
            onClick={() => setMode('upload')}
            className={`px-6 py-3 rounded-lg font-semibold shadow-md transition-all duration-200 ${
              mode === 'upload'
                ? 'bg-gradient-to-r from-blue-600 to-blue-700 text-white scale-105'
                : 'bg-white text-gray-700 hover:bg-gray-50 hover:shadow-lg'
            }`}
          >
            🎧 Upload Audio File
          </button>
          <button
            onClick={() => setMode('live')}
            className={`px-6 py-3 rounded-lg font-semibold shadow-md transition-all duration-200 ${
              mode === 'live'
                ? 'bg-gradient-to-r from-green-600 to-green-700 text-white scale-105'
                : 'bg-white text-gray-700 hover:bg-gray-50 hover:shadow-lg'
            }`}
          >
            🎙️ Live Meeting
          </button>
        </div>

        {mode === 'upload' ? (
          <>
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
              <div className="bg-white rounded-xl shadow-lg p-6 border border-gray-100">
                <UploadForm 
                  onMeetingCreated={handleMeetingCreated}
                  isLoading={isLoading}
                />
              </div>
              <div className="bg-white rounded-xl shadow-lg p-6 border border-gray-100">
                <CurrentMeetingView meeting={currentMeeting} />
              </div>
            </div>
          </>
        ) : (
          <div className="mb-8">
            <LiveMeetingView onMeetingEnded={handleLiveMeetingEnded} />
          </div>
        )}

        <div className="bg-white rounded-xl shadow-lg p-6 border border-gray-100">
          <MeetingsList 
            meetings={meetings}
            onMeetingSelect={handleMeetingSelect}
            onRefresh={loadMeetings}
          />
        </div>
      </div>
    </div>
  )
}

export default App

