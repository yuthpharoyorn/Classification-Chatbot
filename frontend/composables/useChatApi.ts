export type TicketInfo = {
  reference: string
  status: string
  issue_category: string
  module_name: string
  description: string
  created_at: string
}

export type ApiChatRow = {
  id: number
  message: string
  intent: string
  confidence: number
  response: string
  language: string
  status: string
  created_at: string
  ticket?: TicketInfo | null
  workflow_step?: string | null
}

export function useChatApi() {
  const { public: { apiBase } } = useRuntimeConfig()
  const send = (session_id: string, message: string, language: string) =>
    $fetch<any>(`${apiBase}/api/chat`, { method: 'POST', body: { session_id, message, language } })
  const history = (session_id: string) =>
    $fetch<{ messages: ApiChatRow[] }>(`${apiBase}/api/chat/history/${encodeURIComponent(session_id)}`)
  const feedback = (message_id: number, is_helpful: boolean, comment?: string) =>
    $fetch(`${apiBase}/api/feedback`, { method: 'POST', body: { message_id, is_helpful, comment } })
  const knowledge = () => $fetch<any[]>(`${apiBase}/api/knowledge`)
  const ticket = (reference: string, session_id: string) =>
    $fetch<TicketInfo>(`${apiBase}/api/support-tickets/${encodeURIComponent(reference)}?session_id=${encodeURIComponent(session_id)}`)
  const previewBulk = (file: File) => {
    const form = new FormData(); form.append('file', file)
    return $fetch<any>(`${apiBase}/api/support-requests/bulk-preview`, { method: 'POST', body: form })
  }
  const supportLimits = () => $fetch<any>(`${apiBase}/api/support-requests/limits`)
  const submitSupportRequest = (payload: unknown, files: File[]) => {
    const form = new FormData(); form.append('payload', JSON.stringify(payload))
    files.forEach(file => form.append('attachments', file, file.name))
    return $fetch<any>(`${apiBase}/api/support-requests`, { method: 'POST', body: form })
  }
  const bulkTemplateUrl = `${apiBase}/api/support-requests/bulk-template.csv`
  return { send, history, feedback, knowledge, ticket, previewBulk, supportLimits, submitSupportRequest, bulkTemplateUrl }
}
