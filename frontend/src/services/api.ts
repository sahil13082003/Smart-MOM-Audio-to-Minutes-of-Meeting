import axios from 'axios'
import type { Meeting } from '../types'

const API_BASE_URL = 'http://localhost:8000/api'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

export const createMeeting = async (
  audioFile: File,
  subject: string,
  date?: string,
  time?: string
): Promise<Meeting> => {
  const formData = new FormData()
  formData.append('audio', audioFile)
  formData.append('subject', subject)
  if (date) formData.append('date', date)
  if (time) formData.append('time', time)

  const response = await api.post<Meeting>('/meetings', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  })
  return response.data
}

export const getMeetings = async (): Promise<Meeting[]> => {
  const response = await api.get<Meeting[]>('/meetings')
  return response.data
}

export const getMeeting = async (id: string): Promise<Meeting> => {
  const response = await api.get<Meeting>(`/meetings/${id}`)
  return response.data
}

export const downloadPDF = async (id: string): Promise<void> => {
  const response = await api.get(`/meetings/${id}/download/pdf`, {
    responseType: 'blob',
  })
  const url = window.URL.createObjectURL(new Blob([response.data]))
  const link = document.createElement('a')
  link.href = url
  link.setAttribute('download', `MOM_${id}.pdf`)
  document.body.appendChild(link)
  link.click()
  link.remove()
  window.URL.revokeObjectURL(url)
}

export const downloadDOCX = async (id: string): Promise<void> => {
  const response = await api.get(`/meetings/${id}/download/docx`, {
    responseType: 'blob',
  })
  const url = window.URL.createObjectURL(new Blob([response.data]))
  const link = document.createElement('a')
  link.href = url
  link.setAttribute('download', `MOM_${id}.docx`)
  document.body.appendChild(link)
  link.click()
  link.remove()
  window.URL.revokeObjectURL(url)
}

export const createLiveMeeting = async (
  subject: string,
  date?: string,
  time?: string
): Promise<Meeting> => {
  const formData = new FormData()
  formData.append('subject', subject)
  if (date) formData.append('date', date)
  if (time) formData.append('time', time)

  const response = await api.post<Meeting>('/meetings/live', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  })
  return response.data
}

export const endLiveMeeting = async (id: string): Promise<void> => {
  await api.post(`/meetings/${id}/end`)
}

export const deleteMeeting = async (id: string): Promise<void> => {
  await api.delete(`/meetings/${id}`)
}

