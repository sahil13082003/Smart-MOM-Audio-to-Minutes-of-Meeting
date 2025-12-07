export interface ActionItem {
  description: string
  owner: string
  dueDate: string
}

export interface Meeting {
  id: string
  subject: string
  date: string
  time: string
  status: 'processing' | 'completed' | 'failed' | 'idle' | 'live'
  discussedPoints?: string[]
  actionItems?: ActionItem[]
  transcript?: string
  created_at: string
  updated_at: string
}

