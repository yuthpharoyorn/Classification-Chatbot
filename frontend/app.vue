<script setup lang="ts">
import type { ApiChatRow, TicketInfo } from './composables/useChatApi'

type ChatItem = {
  role: 'user' | 'assistant'
  text: string
  time: string
  messageId?: number
  intent?: string
  confidence?: number
  language?: string
  status?: string
  workflowStep?: string | null
  ticket?: TicketInfo | null
  feedbackComment?: string
}
type Conversation = { id: string; title: string; updatedAt: string }
const api = useChatApi()
const messages = ref<ChatItem[]>([])
const input = ref('')
const language = ref('en')
const loading = ref(false)
const error = ref('')
const selected = ref<'chat' | 'knowledge' | 'tickets' | 'support-request'>('chat')
const showInfo = ref(false)
const sidebarOpen = ref(false)
const dark = ref(false)
const showHelp = ref(false)
const showSettings = ref(false)
const knowledgeRows = ref<any[]>([])
const ticketRows = ref<TicketInfo[]>([])
const conversations = ref<Conversation[]>([])
const sessionKey = 'support-chat-session'
const listKey = 'support-chat-conversations'
const themeKey = 'support-chat-theme'
const sessionId = ref('')
const transcript = ref<HTMLElement | null>(null)
const composer = ref<HTMLTextAreaElement | null>(null)
const feedbackDraft = ref<number | null>(null)
const lastAssistant = computed(() => [...messages.value].reverse().find(m => m.role === 'assistant'))
function onGlobalShortcut(event: KeyboardEvent) {
  if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') { event.preventDefault(); newConversation() }
}

const uiText: Record<string, Record<string, string>> = {
  en: { brandSub:'Your workplace help center', newChat:'New conversation', workspace:'WORKSPACE', assistant:'Assistant', knowledge:'Knowledge base', tickets:'Support tickets', recent:'RECENT CONVERSATIONS', historyEmpty:'Your conversations will appear here.', help:'Help & information', guest:'Guest session', workspaceGuest:'Internal workspace', assistantSub:'Traditional ML · Internal systems assistant', clear:'Clear', eyebrow:'YOUR WORKPLACE HELP CENTER', welcome:'How can I help you today?', welcomeSub:'Ask me anything about your internal workflow system. I can help you find a clear next step.', privacy:'Answers come from the internal knowledge base. No production requests are changed.', input:'Ask me anything about the internal system…', thinking:'Assistant is thinking', details:'Details', feedbackThanks:'Thanks for your feedback', today:'CONVERSATION', helpTitle:'Your workplace help center', helpCopy:'Ask about creating, tracking, or managing workflow requests. The assistant can also guide you through a demo IT support ticket.', settings:'Settings', done:'Done', confirmSubmission:'Confirm submission', cancel:'Cancel', ticketSaved:'Support request created', ticketSavedSub:'Your request has been saved successfully', reference:'REFERENCE', issueCategory:'Issue category', area:'Affected area', description:'Description', created:'Created' },
  km: { brandSub:'មជ្ឈមណ្ឌលជំនួយកន្លែងធ្វើការ', newChat:'ការសន្ទនាថ្មី', workspace:'កន្លែងធ្វើការ', assistant:'ជំនួយការ', knowledge:'មូលដ្ឋានចំណេះដឹង', tickets:'សំណើជំនួយ IT', recent:'ការសន្ទនាថ្មីៗ', historyEmpty:'ការសន្ទនារបស់អ្នកនឹងបង្ហាញនៅទីនេះ។', help:'ជំនួយ និងព័ត៌មាន', guest:'អ្នកប្រើសាកល្បង', workspaceGuest:'កន្លែងធ្វើការខាងក្នុង', assistantSub:'ប្រព័ន្ធជំនួយប្រើ Traditional ML', clear:'សម្អាត', eyebrow:'មជ្ឈមណ្ឌលជំនួយកន្លែងធ្វើការ', welcome:'តើខ្ញុំអាចជួយអ្នកយ៉ាងដូចម្តេច?', welcomeSub:'សួរខ្ញុំអំពីប្រព័ន្ធលំហូរការងាររបស់អ្នក។ ខ្ញុំនឹងជួយណែនាំជំហានបន្ទាប់។', privacy:'ចម្លើយមកពីមូលដ្ឋានចំណេះដឹង។ មិនមានការកែប្រែសំណើពិតរបស់ក្រុមហ៊ុនទេ។', input:'សួរអំពីប្រព័ន្ធខាងក្នុង…', thinking:'ជំនួយការកំពុងគិត', details:'ព័ត៌មានលម្អិត', feedbackThanks:'អរគុណសម្រាប់មតិយោបល់', today:'ការសន្ទនា', helpTitle:'មជ្ឈមណ្ឌលជំនួយកន្លែងធ្វើការ', helpCopy:'សួរអំពីការបង្កើត តាមដាន ឬគ្រប់គ្រងសំណើ។ ជំនួយការក៏អាចណែនាំការបង្កើតសំណើ IT សាកល្បងបាន។', settings:'ការកំណត់', done:'រួចរាល់', confirmSubmission:'បញ្ជាក់ការដាក់ស្នើ', cancel:'បោះបង់', ticketSaved:'សំណើជំនួយត្រូវបានបង្កើត', ticketSavedSub:'សំណើរបស់អ្នកត្រូវបានរក្សាទុកដោយជោគជ័យ', reference:'លេខយោង', issueCategory:'ប្រភេទបញ្ហា', area:'ផ្នែកដែលរងផលប៉ះពាល់', description:'ការពិពណ៌នា', created:'បានបង្កើត' }
}
function t(key: string) { return uiText[language.value]?.[key] || uiText.en[key] || key }
const suggestions = [
  { icon: '＋', title: 'Create a new request', titleKm:'បង្កើតសំណើថ្មី', description: 'Start and submit a workflow form.', descriptionKm:'បង្កើត និងដាក់ស្នើទម្រង់លំហូរការងារ។', question: 'How do I create a new request?' },
  { icon: '◷', title: 'Check request status', titleKm:'ពិនិត្យស្ថានភាពសំណើ', description: 'Find your request and track progress.', descriptionKm:'ស្វែងរកសំណើ និងតាមដានវឌ្ឍនភាព។', question: 'How can I check my request status?' },
  { icon: '↶', title: 'Cancel a submitted request', titleKm:'បោះបង់សំណើដែលបានដាក់', description: 'Learn when a request can be withdrawn.', descriptionKm:'ស្វែងយល់ថាពេលណាអាចដកសំណើបាន។', question: 'How do I cancel a submitted request?' },
  { icon: '☷', title: 'View approval history', titleKm:'មើលប្រវត្តិការអនុម័ត', description: 'See review steps and approver comments.', descriptionKm:'មើលជំហានពិនិត្យ និងមតិយោបល់អ្នកអនុម័ត។', question: 'How can I view approval history?' },
  { icon: '⚠', title: 'Report a system error', titleKm:'រាយការណ៍កំហុសប្រព័ន្ធ', description: 'Get steps for a technical problem.', descriptionKm:'ទទួលការណែនាំដោះស្រាយបញ្ហាបច្ចេកទេស។', question: 'I am experiencing a system error.' },
  { icon: '⌑', title: 'Help accessing my account', titleKm:'ជំនួយចូលគណនី', description: 'Troubleshoot sign in and password issues.', descriptionKm:'ដោះស្រាយបញ្ហាចូលប្រព័ន្ធ និងពាក្យសម្ងាត់។', question: 'I need help accessing my account.' }
]
const issueCategories = [
  { label: 'Login problem', km: 'បញ្ហាចូលប្រព័ន្ធ', icon: '⌑' }, { label: 'System error', km: 'កំហុសប្រព័ន្ធ', icon: '⚠' },
  { label: 'Form submission', km: 'បញ្ហាដាក់ស្នើទម្រង់', icon: '↗' }, { label: 'Access permission', km: 'សិទ្ធិប្រើប្រាស់', icon: '◇' }, { label: 'Other', km: 'ផ្សេងៗ', icon: '⋯' }
]
const workflowStages = computed(() => language.value === 'km' ? ['បញ្ហា', 'ព័ត៌មាន', 'ផ្នែក', 'ពិនិត្យ'] : ['Issue', 'Details', 'Area', 'Review'])

function newId() { return crypto.randomUUID() }
function saveConversations() { localStorage.setItem(listKey, JSON.stringify(conversations.value)) }
function touchConversation(title?: string) {
  const now = new Date().toISOString()
  const current = conversations.value.find(c => c.id === sessionId.value)
  if (current) { current.updatedAt = now; if (title && current.title === 'New conversation') current.title = title.slice(0, 52) }
  else conversations.value.unshift({ id: sessionId.value, title: title?.slice(0, 52) || 'New conversation', updatedAt: now })
  conversations.value.sort((a, b) => b.updatedAt.localeCompare(a.updatedAt))
  saveConversations()
}
function formatTime(value: string) {
  return new Intl.DateTimeFormat(language.value === 'km' ? 'km-KH' : 'en', { hour: 'numeric', minute: '2-digit' }).format(new Date(value))
}
function appendHistory(rows: ApiChatRow[]) {
  messages.value = []
  for (const row of rows) {
    messages.value.push({ role: 'user', text: row.message, time: row.created_at })
    messages.value.push({ role: 'assistant', text: row.response, time: row.created_at,
      messageId: row.id, intent: row.intent, confidence: row.confidence, language: row.language,
      status: row.status, ticket: row.ticket, workflowStep: row.workflow_step })
  }
}
async function loadHistory() {
  try { const data = await api.history(sessionId.value); appendHistory(data.messages || []) }
  catch { messages.value = [] }
  await nextTick(); scrollToLatest(false)
}
function scrollToLatest(smooth = true) {
  if (transcript.value) transcript.value.scrollTo({ top: transcript.value.scrollHeight, behavior: smooth ? 'smooth' : 'auto' })
}
onMounted(async () => {
  window.addEventListener('keydown', onGlobalShortcut)
  sessionId.value = localStorage.getItem(sessionKey) || newId()
  localStorage.setItem(sessionKey, sessionId.value)
  try { conversations.value = JSON.parse(localStorage.getItem(listKey) || '[]') }
  catch { conversations.value = [] }
  dark.value = localStorage.getItem(themeKey) === 'dark'
  if (!conversations.value.some(c => c.id === sessionId.value)) touchConversation()
  await loadHistory()
})
onUnmounted(() => window.removeEventListener('keydown', onGlobalShortcut))

async function send(text = input.value) {
  const value = text.trim()
  if (!value || loading.value || !sessionId.value || value.length > 4000) return
  error.value = ''; input.value = ''
  if (composer.value) composer.value.style.height = 'auto'
  messages.value.push({ role: 'user', text: value, time: new Date().toISOString() })
  touchConversation(value)
  loading.value = true
  await nextTick(); scrollToLatest()
  try {
    const result = await api.send(sessionId.value, value, language.value)
    messages.value.push({ role: 'assistant', text: result.answer, time: new Date().toISOString(),
      messageId: result.message_id, intent: result.intent, confidence: result.confidence,
      language: result.language, status: result.status, workflowStep: result.workflow_step, ticket: result.ticket })
    if (result.ticket) ticketRows.value = [result.ticket, ...ticketRows.value.filter(t => t.reference !== result.ticket.reference)]
    if (result.status === 'support_form') selected.value = 'support-request'
  } catch (e: any) {
    error.value = e?.data?.detail || 'Could not reach the assistant. Check your connection and try again.'
  } finally {
    loading.value = false
    await nextTick(); scrollToLatest()
  }
}
function onComposerKey(event: KeyboardEvent) {
  if (event.key === 'Enter' && !event.shiftKey) { event.preventDefault(); send() }
}
async function vote(item: ChatItem, helpful: boolean) {
  if (!item.messageId || loading.value) return
  try { await api.feedback(item.messageId, helpful, item.feedbackComment); item.status = helpful ? 'feedback_helpful' : 'feedback_unhelpful'; feedbackDraft.value = null }
  catch { error.value = 'Feedback could not be saved. Please try again.' }
}
function newConversation() {
  sessionId.value = newId(); localStorage.setItem(sessionKey, sessionId.value)
  messages.value = []; error.value = ''; selected.value = 'chat'; sidebarOpen.value = false
  touchConversation()
}
async function openConversation(conversation: Conversation) {
  sessionId.value = conversation.id; localStorage.setItem(sessionKey, sessionId.value)
  selected.value = 'chat'; sidebarOpen.value = false; await loadHistory()
}
async function openSection(section: 'chat' | 'knowledge' | 'tickets') {
  selected.value = section; sidebarOpen.value = false; error.value = ''
  if (section === 'knowledge' && !knowledgeRows.value.length) {
    try { knowledgeRows.value = await api.knowledge() } catch { error.value = 'Knowledge base could not be loaded.' }
  }
  if (section === 'tickets') {
    const refs = [...new Set([...ticketRows.value.map(t => t.reference), ...messages.value.map(m => m.ticket?.reference).filter(Boolean) as string[]])]
    const found = await Promise.all(refs.map(ref => api.ticket(ref, sessionId.value).catch(() => null)))
    ticketRows.value = found.filter(Boolean) as TicketInfo[]
  }
}
function clearCurrent() { newConversation() }
function toggleTheme() { dark.value = !dark.value; localStorage.setItem(themeKey, dark.value ? 'dark' : 'light') }
function friendlyIntent(intent?: string) { return (intent || 'Not detected').replaceAll('_', ' ').toLowerCase().replace(/^\w/, c => c.toUpperCase()) }
function workflowIndex(step?: string | null) { return ({ category: 0, description: 1, module: 2, confirm: 3 } as Record<string, number>)[step || ''] ?? -1 }
function copyReference(reference: string) { navigator.clipboard?.writeText(reference).catch(() => { error.value = 'Could not copy the ticket reference.' }) }
function askAboutIntent(code: string) {
  const examples: Record<string, string> = {
    CREATE_REQUEST: 'How do I create a new request?', VIEW_REQUEST: 'Where can I view my requests?',
    EDIT_REQUEST: 'How do I edit an existing request?', GENERAL_HELP: 'What can you help me with?',
    CANCEL_REQUEST: 'How do I cancel a submitted request?', CHECK_STATUS: 'How can I check my request status?',
    CHANGE_STATUS: 'How do I change my form status?', RESUBMIT_REQUEST: 'How do I resubmit a rejected request?',
    APPROVAL_PROCESS: 'How does the approval process work?', VIEW_APPROVAL_HISTORY: 'How can I view approval history?',
    REQUEST_SUPPORT: 'How do I request technical support?', REPORT_SYSTEM_ERROR: 'I am experiencing a system error.',
    LOGIN_ISSUE: 'I cannot log in to my account.', PASSWORD_RESET: 'How do I reset my password?',
    SUBMISSION_ERROR: 'I cannot submit my form.', PENDING_REQUEST_ISSUE: 'My request is stuck in pending.'
  }
  selected.value = 'chat'; send(examples[code] || `How can I get help with ${friendlyIntent(code)}?`)
}
function finishSupportRequest(result: any) {
  const notice = result.notification_status === 'SENT'
    ? `Support request ${result.support_reference} was saved and the support team was notified. The requested change has not been performed.`
    : `Support request ${result.support_reference} was saved, but the support-team email failed. The team was not notified; the requested change has not been performed.`
  messages.value.push({ role: 'assistant', text: notice, time: new Date().toISOString(), intent: 'REQUEST_CHANGE', confidence: 1, language: language.value, status: result.notification_status === 'SENT' ? 'answered' : 'clarification' })
  selected.value = 'chat'; touchConversation(); nextTick(() => scrollToLatest())
}
</script>

<template>
  <div class="workspace" :class="{ 'theme-dark': dark }" :lang="language">
    <button v-if="sidebarOpen" class="drawer-scrim" aria-label="Close navigation" @click="sidebarOpen = false"></button>
    <aside class="sidebar" :class="{ 'sidebar-open': sidebarOpen }">
      <div class="sidebar-brand">
        <div class="brand-mark"><span>✳</span></div>
        <div class="brand-copy"><strong>Internal Support</strong><span>{{ t('brandSub') }}</span></div>
        <button class="icon-button mobile-close" aria-label="Close navigation" @click="sidebarOpen = false">×</button>
      </div>
      <button class="new-chat-button" @click="newConversation"><span>＋</span> {{ t('newChat') }} <kbd>⌘ K</kbd></button>
      <div class="nav-label">{{ t('workspace') }}</div>
      <nav class="primary-nav" aria-label="Workspace navigation">
        <button :class="{ active: selected === 'chat' }" @click="openSection('chat')"><span class="nav-icon">◉</span> {{ t('assistant') }}</button>
        <button :class="{ active: selected === 'knowledge' }" @click="openSection('knowledge')"><span class="nav-icon">▤</span> {{ t('knowledge') }}</button>
        <button :class="{ active: selected === 'tickets' }" @click="openSection('tickets')"><span class="nav-icon">▣</span> {{ t('tickets') }} <span v-if="ticketRows.length" class="nav-count">{{ ticketRows.length }}</span></button>
      </nav>
      <div class="history-heading"><span class="nav-label">{{ t('recent') }}</span><button class="tiny-icon" aria-label="Start a new chat" @click="newConversation">＋</button></div>
      <div class="history-list">
        <button v-for="conversation in conversations" :key="conversation.id" class="history-item" :class="{ current: conversation.id === sessionId && selected === 'chat' }" @click="openConversation(conversation)">
          <span class="history-dot"></span><span class="history-title">{{ conversation.title }}</span>
          <span class="history-time">{{ new Intl.DateTimeFormat(language === 'km' ? 'km-KH' : 'en', { month: 'short', day: 'numeric' }).format(new Date(conversation.updatedAt)) }}</span>
        </button>
        <p v-if="!conversations.length" class="history-empty">{{ t('historyEmpty') }}</p>
      </div>
      <div class="sidebar-bottom">
        <button class="bottom-link" @click="showHelp = true"><span class="nav-icon">?</span> {{ t('help') }}</button>
        <div class="profile-row"><div class="profile-avatar">G</div><div class="profile-copy"><strong>{{ t('guest') }}</strong><span>{{ t('workspaceGuest') }}</span></div><button class="tiny-icon" aria-label="Toggle theme" :title="dark ? 'Switch to light theme' : 'Switch to dark theme'" @click="toggleTheme">{{ dark ? '☼' : '◐' }}</button><button class="tiny-icon" aria-label="Settings" title="Settings" @click="showSettings = true">⚙</button></div>
      </div>
    </aside>

    <main class="main-column">
      <header class="main-header">
        <button class="icon-button mobile-menu" aria-label="Open navigation" @click="sidebarOpen = true">☰</button>
        <div class="header-title"><div class="status-indicator"></div><div><h1>{{ selected === 'chat' ? (conversations.find(c => c.id === sessionId)?.title || t('newChat')) : selected === 'knowledge' ? t('knowledge') : selected === 'tickets' ? t('tickets') : 'Support request' }}</h1><p>{{ selected === 'chat' ? t('assistantSub') : selected === 'knowledge' ? 'Guidance for your internal workflows' : selected === 'tickets' ? 'Demo tickets from this conversation' : 'Prepare a request for the support team' }}</p></div></div>
        <div class="header-actions"><label class="language-select"><span>文</span><select v-model="language" aria-label="Response language"><option value="en">English</option><option value="km">ខ្មែរ</option></select><span class="select-chevron">⌄</span></label><button class="header-icon" :class="{ chosen: showInfo }" aria-label="Toggle conversation details" title="Conversation details" @click="showInfo = !showInfo">☷</button><button class="clear-button" @click="clearCurrent"><span>↻</span> Clear</button></div>
      </header>

      <div class="body-row">
        <section class="content-area">
          <div v-if="selected === 'chat'" ref="transcript" class="transcript" aria-live="polite">
            <div v-if="!messages.length" class="welcome-screen">
              <div class="welcome-orbit"><div class="welcome-symbol">✳</div><span class="orbit-dot dot-one"></span><span class="orbit-dot dot-two"></span><span class="orbit-dot dot-three"></span></div>
              <div class="eyebrow"><span class="sparkle-small">✦</span> {{ t('eyebrow') }}</div>
              <h2>{{ t('welcome') }}</h2>
              <p class="welcome-subtitle">{{ t('welcomeSub') }}</p>
              <div class="suggestion-grid">
                <button v-for="item in suggestions" :key="item.title" class="suggestion-card" :disabled="loading" @click="send(item.question)">
                  <span class="suggestion-icon">{{ item.icon }}</span><span class="suggestion-copy"><strong>{{ language === 'km' ? item.titleKm : item.title }}</strong><small>{{ language === 'km' ? item.descriptionKm : item.description }}</small></span><span class="card-arrow">↗</span>
                </button>
              </div>
              <div class="welcome-foot"><span class="privacy-mark">◇</span> {{ t('privacy') }}</div>
            </div>

            <div v-else class="message-list">
              <div class="conversation-date"><span></span> {{ t('today') }} <span></span></div>
              <article v-for="(item, index) in messages" :key="`${item.messageId || index}-${item.role}`" class="message-row" :class="item.role">
                <div v-if="item.role === 'assistant'" class="message-avatar">✳</div>
                <div class="message-content">
                  <div class="message-meta"><strong>{{ item.role === 'assistant' ? t('assistant') : (language === 'km' ? 'អ្នក' : 'You') }}</strong><time>{{ formatTime(item.time) }}</time></div>
                  <div class="message-bubble" :class="item.role">{{ item.text }}</div>
                  <div v-if="item.role === 'assistant' && item.workflowStep" class="ticket-progress" aria-label="Support request progress"><div v-for="(stage, stageIndex) in workflowStages" :key="stage" class="ticket-progress-step" :class="{ complete: stageIndex < workflowIndex(item.workflowStep), current: stageIndex === workflowIndex(item.workflowStep) }"><span>{{ stageIndex < workflowIndex(item.workflowStep) ? '✓' : stageIndex + 1 }}</span><small>{{ stage }}</small></div></div>
                  <div v-if="item.ticket" class="ticket-card">
                    <div class="ticket-card-head"><span class="ticket-check">✓</span><div><strong>{{ t('ticketSaved') }}</strong><small>{{ t('ticketSavedSub') }}</small></div><span class="ticket-open">{{ item.ticket.status }}</span></div>
                    <div class="ticket-reference"><span>{{ t('reference') }}</span><strong>{{ item.ticket.reference }}</strong><button @click="copyReference(item.ticket.reference)">Copy</button></div>
                    <div class="ticket-details-grid"><div><span>{{ t('issueCategory') }}</span><strong>{{ item.ticket.issue_category }}</strong></div><div><span>{{ t('area') }}</span><strong>{{ item.ticket.module_name }}</strong></div><div class="ticket-description"><span>{{ t('description') }}</span><strong>{{ item.ticket.description }}</strong></div><div><span>{{ t('created') }}</span><strong>{{ formatTime(item.ticket.created_at) }}</strong></div></div>
                  </div>
                  <div v-if="item.role === 'assistant' && item.status === 'collecting_ticket' && item.workflowStep === 'category'" class="category-options"><button v-for="choice in issueCategories" :key="choice.label" @click="send(choice.label)"><span>{{ choice.icon }}</span>{{ language === 'km' ? choice.km : choice.label }}</button></div>
                  <div v-if="item.role === 'assistant' && item.status === 'awaiting_confirmation'" class="confirm-options"><span>{{ language === 'km' ? 'រក្សាទុកសំណើសាកល្បងនេះ?' : 'Save this demo ticket?' }}</span><button class="confirm-yes" @click="send('Yes')">✓ {{ t('confirmSubmission') }}</button><button class="confirm-no" @click="send('No')">{{ t('cancel') }}</button></div>
                  <div v-if="item.role === 'assistant' && item.status === 'awaiting_support_choice'" class="support-choice-actions"><span>{{ language === 'km' ? 'ជ្រើសរើសជំហានបន្ទាប់' : 'Choose what you want to do' }}</span><button @click="send('Show me instructions')">{{ language === 'km' ? 'បង្ហាញការណែនាំ' : 'Show me instructions' }}</button><button class="choice-primary" @click="send('Submit a support request')">{{ language === 'km' ? 'ដាក់សំណើជំនួយ' : 'Submit a support request' }}</button></div>
                  <div v-if="item.role === 'assistant' && item.messageId" class="message-tools">
                    <button :class="{ voted: item.status === 'feedback_helpful' }" :aria-label="language === 'km' ? 'មានប្រយោជន៍' : 'Helpful'" :title="language === 'km' ? 'មានប្រយោជន៍' : 'Helpful'" @click="vote(item, true)">♧</button><button :class="{ voted: item.status === 'feedback_unhelpful' }" :aria-label="language === 'km' ? 'មិនមានប្រយោជន៍' : 'Not helpful'" :title="language === 'km' ? 'មិនមានប្រយោជន៍' : 'Not helpful'" @click="vote(item, false)">♧</button><button class="debug-toggle" @click="feedbackDraft = feedbackDraft === item.messageId ? null : item.messageId!">{{ t('details') }} <span>⌄</span></button><span v-if="item.status?.startsWith('feedback_')" class="feedback-thanks">{{ t('feedbackThanks') }}</span>
                  </div>
                  <div v-if="feedbackDraft === item.messageId && item.messageId" class="detail-panel"><div class="debug-row"><span>Predicted intent</span><strong>{{ friendlyIntent(item.intent) }}</strong></div><div class="debug-row"><span>Confidence score</span><strong>{{ (100 * (item.confidence || 0)).toFixed(1) }}%</strong></div><div class="debug-row"><span>Response language</span><strong>{{ item.language === 'km' ? 'Khmer' : 'English' }}</strong></div><div class="feedback-comment"><input v-model="item.feedbackComment" placeholder="Add an optional comment" maxlength="2000"><button @click="vote(item, item.status !== 'feedback_unhelpful')">Send</button></div></div>
                </div>
                <div v-if="item.role === 'user'" class="user-avatar">G</div>
              </article>
            </div>
          <div v-if="loading" class="message-row assistant typing-row"><div class="message-avatar">✳</div><div class="typing-bubble"><span></span><span></span><span></span></div><small>{{ t('thinking') }}</small></div>
          </div>

          <SupportRequestForm v-else-if="selected === 'support-request'" :session-id="sessionId" :language="language" @back="selected = 'chat'" @submitted="finishSupportRequest" />

          <section v-else-if="selected === 'knowledge'" class="section-view">
            <div class="section-intro"><span class="section-icon">▤</span><p class="eyebrow">HELP CENTER</p><h2>Knowledge base</h2><p>Browse the guidance available to your assistant.</p></div>
              <div v-if="knowledgeRows.length" class="knowledge-grid"><article v-for="row in knowledgeRows" :key="`${row.intent_code}-${row.language}`" class="knowledge-card"><div class="knowledge-card-top"><span>{{ row.category }}</span><span>{{ row.language === 'km' ? 'ខ្មែរ' : 'EN' }}</span></div><h3>{{ friendlyIntent(row.intent_code) }}</h3><p>{{ row.answer }}</p><button @click="askAboutIntent(row.intent_code)">Ask assistant <span>↗</span></button></article></div>
            <div v-else class="loading-state"><span class="loader"></span> Loading knowledge…</div>
          </section>

          <section v-else class="section-view">
            <div class="section-intro"><span class="section-icon">▣</span><p class="eyebrow">IT SUPPORT</p><h2>Support tickets</h2><p>Demo tickets created from this conversation.</p></div>
            <div v-if="ticketRows.length" class="ticket-list"><article v-for="ticket in ticketRows" :key="ticket.reference" class="ticket-list-card"><div class="ticket-list-icon">✓</div><div class="ticket-list-main"><div class="ticket-list-title"><strong>{{ ticket.reference }}</strong><span>{{ ticket.status }}</span></div><p>{{ ticket.issue_category }} · {{ ticket.module_name }}</p><small>{{ ticket.description }}</small></div><time>{{ formatTime(ticket.created_at) }}</time></article></div>
            <div v-else class="empty-tickets"><div class="empty-ticket-icon">▣</div><h3>No tickets in this conversation</h3><p>Start a support request in the assistant. Your ticket will appear here after you confirm submission.</p><button @click="selected = 'chat'; send('I want to request IT support')">Request IT support <span>↗</span></button></div>
          </section>

          <div v-if="error" class="error-banner" role="alert"><span>!</span>{{ error }}<button aria-label="Dismiss error" @click="error = ''">×</button></div>
          <footer v-if="selected === 'chat'" class="composer-wrap">
            <div class="composer" :class="{ focused: input.length > 0 }"><textarea ref="composer" v-model="input" :disabled="loading" maxlength="4000" rows="1" :placeholder="t('input')" @keydown="onComposerKey" @input="($event.target as HTMLTextAreaElement).style.height = 'auto'; ($event.target as HTMLTextAreaElement).style.height = `${Math.min(($event.target as HTMLTextAreaElement).scrollHeight, 150)}px`"></textarea><div class="composer-actions"><span class="composer-hint"><kbd>↵</kbd> to send <span class="hint-divider">·</span> <kbd>⇧ ↵</kbd> for new line</span><span class="char-count">{{ input.length }}/4000</span><button class="send-button" :disabled="loading || !input.trim()" aria-label="Send message" @click="send()"><span>↑</span></button></div></div>
            <p class="composer-disclaimer"><span>✳</span> Assistant responses may be incomplete. Verify important information with your team.</p>
          </footer>
        </section>

        <aside v-if="showInfo" class="info-panel">
          <div class="info-head"><strong>Conversation details</strong><button class="icon-button" aria-label="Close details" @click="showInfo = false">×</button></div>
          <div class="info-block"><span class="info-label">SESSION</span><strong class="session-token">{{ sessionId.slice(0, 8) }}…</strong></div>
          <div class="info-block"><span class="info-label">LATEST INTENT</span><strong>{{ friendlyIntent(lastAssistant?.intent) }}</strong></div>
          <div class="info-block"><span class="info-label">LANGUAGE</span><strong>{{ lastAssistant?.language === 'km' ? 'Khmer' : lastAssistant?.language === 'en' ? 'English' : '—' }}</strong></div>
          <div class="info-block"><span class="info-label">MODEL CONFIDENCE</span><strong>{{ lastAssistant ? `${(100 * (lastAssistant.confidence || 0)).toFixed(1)}%` : '—' }}</strong><div class="confidence-track"><span :style="{ width: `${100 * (lastAssistant?.confidence || 0)}%` }"></span></div></div>
          <div class="info-note"><span>◇</span><p>Responses use predefined guidance and a traditional machine learning classifier. No production system is connected.</p></div>
        </aside>
      </div>
    </main>

    <div v-if="showHelp" class="modal-backdrop" @click.self="showHelp = false"><section class="help-modal"><button class="modal-close" aria-label="Close" @click="showHelp = false">×</button><span class="section-icon">✳</span><p class="eyebrow">INTERNAL SUPPORT ASSISTANT</p><h2>{{ t('helpTitle') }}</h2><p>{{ t('helpCopy') }}</p><div class="help-callout">For urgent or account-specific issues, contact your IT team directly. This demo does not access employee accounts or modify company requests.</div><button class="modal-done" @click="showHelp = false">{{ t('done') }}</button></section></div>
    <div v-if="showSettings" class="modal-backdrop" @click.self="showSettings = false"><section class="help-modal settings-modal"><button class="modal-close" aria-label="Close" @click="showSettings = false">×</button><span class="section-icon">⚙</span><p class="eyebrow">PREFERENCES</p><h2>{{ t('settings') }}</h2><label class="setting-row"><span><strong>Response language</strong><small>Choose the assistant's reply language.</small></span><select v-model="language"><option value="en">English</option><option value="km">ខ្មែរ</option></select></label><button class="setting-row theme-setting" @click="toggleTheme"><span><strong>Appearance</strong><small>{{ dark ? 'Dark theme' : 'Light theme' }}</small></span><span>{{ dark ? '☾' : '☼' }}</span></button><button class="modal-done" @click="showSettings = false">{{ t('done') }}</button></section></div>
  </div>
</template>
