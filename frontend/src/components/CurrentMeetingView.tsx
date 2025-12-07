import { downloadPDF, downloadDOCX } from '../services/api'
import type { Meeting } from '../types'

interface CurrentMeetingViewProps {
  meeting: Meeting | null
}

const CurrentMeetingView = ({ meeting }: CurrentMeetingViewProps) => {
  const getStatusBadgeColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'bg-green-100 text-green-800'
      case 'processing':
        return 'bg-yellow-100 text-yellow-800'
      case 'failed':
        return 'bg-red-100 text-red-800'
      default:
        return 'bg-gray-100 text-gray-800'
    }
  }

  const getStatusLabel = (status: string) => {
    switch (status) {
      case 'completed':
        return 'Completed'
      case 'processing':
        return 'Processing'
      case 'failed':
        return 'Failed'
      default:
        return 'Idle'
    }
  }

  const handleDownloadPDF = async () => {
    if (!meeting) return
    try {
      await downloadPDF(meeting.id)
    } catch (error) {
      console.error('Failed to download PDF:', error)
      alert('Failed to download PDF')
    }
  }

  const handleDownloadDOCX = async () => {
    if (!meeting) return
    try {
      await downloadDOCX(meeting.id)
    } catch (error) {
      console.error('Failed to download Word:', error)
      alert('Failed to download Word document')
    }
  }

  if (!meeting) {
    return (
      <div>
        <h2 className="text-xl font-semibold mb-4">Current Meeting</h2>
        <div className="text-gray-500 text-center py-8">
          No meeting selected. Upload a new meeting or select one from the list below.
        </div>
      </div>
    )
  }

  return (
    <div>
      <h2 className="text-xl font-semibold mb-4">Current Meeting</h2>
      
      <div className="mb-4">
        <span className={`inline-block px-3 py-1 rounded-full text-sm font-medium ${getStatusBadgeColor(meeting.status)}`}>
          {getStatusLabel(meeting.status)}
        </span>
      </div>

      {meeting.status === 'completed' && (
        <>
          <div className="space-y-4">
            <div>
              <h3 className="font-semibold text-gray-700">DATE</h3>
              <p className="text-gray-900">{meeting.date}</p>
            </div>

            <div>
              <h3 className="font-semibold text-gray-700">TIME</h3>
              <p className="text-gray-900">{meeting.time}</p>
            </div>

            <div>
              <h3 className="font-semibold text-gray-700">SUBJECT</h3>
              <p className="text-gray-900">{meeting.subject}</p>
            </div>

            <div>
              <h3 className="font-semibold text-gray-700 mb-2">DISCUSSED POINTS</h3>
              {meeting.discussedPoints && meeting.discussedPoints.length > 0 ? (
                <ul className="list-disc list-inside space-y-1 text-gray-900">
                  {meeting.discussedPoints.map((point, index) => (
                    <li key={index}>{point}</li>
                  ))}
                </ul>
              ) : (
                <p className="text-gray-500">No points discussed</p>
              )}
            </div>

            <div>
              <h3 className="font-semibold text-gray-700 mb-2">ACTION ITEMS</h3>
              {meeting.actionItems && meeting.actionItems.length > 0 ? (
                <div className="overflow-x-auto">
                  <table className="min-w-full divide-y divide-gray-200">
                    <thead className="bg-gray-50">
                      <tr>
                        <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                          Task
                        </th>
                        <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                          Owner
                        </th>
                        <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                          Due Date
                        </th>
                      </tr>
                    </thead>
                    <tbody className="bg-white divide-y divide-gray-200">
                      {meeting.actionItems.map((item, index) => (
                        <tr key={index}>
                          <td className="px-4 py-2 whitespace-nowrap text-sm text-gray-900">
                            {item.description}
                          </td>
                          <td className="px-4 py-2 whitespace-nowrap text-sm text-gray-900">
                            {item.owner}
                          </td>
                          <td className="px-4 py-2 whitespace-nowrap text-sm text-gray-900">
                            {item.dueDate}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              ) : (
                <p className="text-gray-500">No action items</p>
              )}
            </div>
          </div>

          <div className="mt-6 flex gap-4">
            <button
              onClick={handleDownloadPDF}
              className="flex-1 bg-red-600 text-white py-2 px-4 rounded-md hover:bg-red-700 focus:outline-none focus:ring-2 focus:ring-red-500 focus:ring-offset-2"
            >
              Download PDF
            </button>
            <button
              onClick={handleDownloadDOCX}
              className="flex-1 bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2"
            >
              Download Word
            </button>
          </div>
        </>
      )}

      {meeting.status === 'processing' && (
        <div className="text-center py-8">
          <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
          <p className="mt-4 text-gray-600">Processing meeting audio...</p>
        </div>
      )}

      {meeting.status === 'failed' && (
        <div className="text-center py-8">
          <p className="text-red-600">Failed to process meeting. Please try again.</p>
        </div>
      )}
    </div>
  )
}

export default CurrentMeetingView

