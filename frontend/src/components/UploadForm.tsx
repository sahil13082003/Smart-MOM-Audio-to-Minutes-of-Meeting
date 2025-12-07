import { useState } from 'react'
import { createMeeting } from '../services/api'

interface UploadFormProps {
  onMeetingCreated: (meetingId: string) => void
  isLoading: boolean
}

const UploadForm = ({ onMeetingCreated, isLoading }: UploadFormProps) => {
  const [audioFile, setAudioFile] = useState<File | null>(null)
  const [subject, setSubject] = useState('')
  const [date, setDate] = useState('')
  const [time, setTime] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0]
      // Check file size (max 2 hours - assuming ~1MB per minute, so ~120MB for 2 hours)
      // Actually, let's be more generous - audio files can vary
      if (file.size > 200 * 1024 * 1024) { // 200MB
        alert('File size exceeds 200MB. Please upload a smaller file.')
        return
      }
      setAudioFile(file)
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!audioFile || !subject.trim()) {
      alert('Please select an audio file and enter a subject')
      return
    }

    setIsSubmitting(true)
    try {
      const meeting = await createMeeting(
        audioFile,
        subject,
        date || undefined,
        time || undefined
      )
      onMeetingCreated(meeting.id)
      // Reset form
      setAudioFile(null)
      setSubject('')
      setDate('')
      setTime('')
      const fileInput = document.getElementById('audio-file') as HTMLInputElement
      if (fileInput) fileInput.value = ''
    } catch (error) {
      console.error('Failed to create meeting:', error)
      alert('Failed to create meeting. Please try again.')
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <div>
      <h2 className="text-xl font-semibold mb-4">Upload Meeting Audio</h2>
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label htmlFor="audio-file" className="block text-sm font-medium text-gray-700 mb-2">
            Audio File (max 2 hours)
          </label>
          <input
            id="audio-file"
            type="file"
            accept="audio/*"
            onChange={handleFileChange}
            className="block w-full text-sm text-gray-500
              file:mr-4 file:py-2 file:px-4
              file:rounded-full file:border-0
              file:text-sm file:font-semibold
              file:bg-blue-50 file:text-blue-700
              hover:file:bg-blue-100"
            disabled={isSubmitting || isLoading}
          />
          {audioFile && (
            <p className="mt-1 text-sm text-gray-500">
              Selected: {audioFile.name} ({(audioFile.size / 1024 / 1024).toFixed(2)} MB)
            </p>
          )}
        </div>

        <div>
          <label htmlFor="subject" className="block text-sm font-medium text-gray-700 mb-2">
            Subject *
          </label>
          <input
            id="subject"
            type="text"
            value={subject}
            onChange={(e) => setSubject(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
            required
            disabled={isSubmitting || isLoading}
          />
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <label htmlFor="date" className="block text-sm font-medium text-gray-700 mb-2">
              Date (optional)
            </label>
            <input
              id="date"
              type="date"
              value={date}
              onChange={(e) => setDate(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
              disabled={isSubmitting || isLoading}
            />
          </div>

          <div>
            <label htmlFor="time" className="block text-sm font-medium text-gray-700 mb-2">
              Time (optional)
            </label>
            <input
              id="time"
              type="time"
              value={time}
              onChange={(e) => setTime(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
              disabled={isSubmitting || isLoading}
            />
          </div>
        </div>

        <button
          type="submit"
          disabled={isSubmitting || isLoading || !audioFile || !subject.trim()}
          className="w-full bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:bg-gray-400 disabled:cursor-not-allowed"
        >
          {isSubmitting || isLoading ? 'Processing...' : 'Generate MOM'}
        </button>
      </form>
    </div>
  )
}

export default UploadForm

