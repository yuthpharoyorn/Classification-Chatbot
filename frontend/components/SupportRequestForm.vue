<script setup lang="ts">
import { useChatApi } from '~/composables/useChatApi'

type AffectedUser = { user_identifier: string; display_name: string; source: 'manual' | 'imported' }
type RequestedChange = { field_name: string; current_value: string; requested_value: string; reason: string; applies_to_all: boolean; affected_user_ids: string[] }
const props = defineProps<{ sessionId: string; language: string }>()
const emit = defineEmits<{ back: []; submitted: [result: any] }>()
const api = useChatApi()
const category = ref('workflow_request')
const requestId = ref('')
const summary = ref('')
const description = ref('')
const priority = ref('')
const remarks = ref('')
const users = ref<AffectedUser[]>([{ user_identifier: '', display_name: '', source: 'manual' }])
const changes = ref<RequestedChange[]>([{ field_name: '', current_value: '', requested_value: '', reason: '', applies_to_all: false, affected_user_ids: [] }])
const attachments = ref<File[]>([])
const bulkFile = ref<File | null>(null)
const bulkPreview = ref<any | null>(null)
const importing = ref(false)
const submitting = ref(false)
const errors = ref<string[]>([])
const mode = ref<'edit' | 'review' | 'done'>('edit')
const confirmed = ref(false)
const receipt = ref<any | null>(null)
const idempotencyKey = ref(crypto.randomUUID())
const fileInput = ref<HTMLInputElement | null>(null)
const uploadLimits = ref({ max_attachments: 5, max_attachment_bytes: 10 * 1024 * 1024, max_total_attachment_bytes: 25 * 1024 * 1024, max_users: 1000, allowed_extensions: ['.pdf','.png','.jpg','.jpeg','.csv','.xlsx'] })
const categoryRequiresUsers = computed(() => ['workflow_request', 'direct_user_modification'].includes(category.value))
const usableUsers = computed(() => users.value.filter(u => u.user_identifier.trim()))
const kind = computed(() => props.language === 'km' ? 'support-form-km' : '')

onMounted(async () => { try { uploadLimits.value = await api.supportLimits() } catch { /* Backend validates the configured limits on submit. */ } })
function addUser() { if (users.value.length < uploadLimits.value.max_users) users.value.push({ user_identifier: '', display_name: '', source: 'manual' }) }
function removeUser(index: number) { users.value.splice(index, 1); if (!users.value.length) addUser() }
function addChange() { changes.value.push({ field_name: '', current_value: '', requested_value: '', reason: '', applies_to_all: false, affected_user_ids: [] }) }
function removeChange(index: number) { changes.value.splice(index, 1); if (!changes.value.length) addChange() }
function userLabel(user: AffectedUser) { return user.display_name ? `${user.user_identifier} · ${user.display_name}` : user.user_identifier }
function errorText(error: any) {
  const detail = error?.data?.detail
  if (Array.isArray(detail)) return detail.map((item: any) => item.msg || item.message || 'Check the request details').join('; ')
  return typeof detail === 'string' ? detail : error?.message || 'Something went wrong. Please try again.'
}
function validate(): string[] {
  const issues: string[] = []
  if (category.value === 'workflow_request' && !requestId.value.trim()) issues.push('Add the workflow request ID.')
  if (summary.value.trim().length < 3) issues.push('Add a short request title (at least 3 characters).')
  if (description.value.trim().length < 5) issues.push('Add a detailed description (at least 5 characters).')
  if (categoryRequiresUsers.value && !usableUsers.value.length) issues.push('Add at least one affected user.')
  if (users.value.some(u => u.display_name.trim() && !u.user_identifier.trim())) issues.push('Enter a user ID for each affected user name.')
  const ids = usableUsers.value.map(u => u.user_identifier.trim())
  if (new Set(ids).size !== ids.length) issues.push('Affected user IDs must be unique.')
  if (category.value !== 'technical_issue') {
    if (!changes.value.length) issues.push('Add at least one requested change.')
    for (const [index, change] of changes.value.entries()) {
      if (!change.field_name.trim()) issues.push(`Change ${index + 1}: enter the field or item to change.`)
      if (!change.requested_value.trim() && !change.reason.trim()) issues.push(`Change ${index + 1}: enter the new value or explain what support should do.`)
      if (!change.applies_to_all && !change.affected_user_ids.length) issues.push(`Change ${index + 1}: select the affected user(s).`)
      if (change.affected_user_ids.some(id => !ids.includes(id))) issues.push(`Change ${index + 1}: remove users that are not in the affected-user list.`)
    }
  }
  if (bulkPreview.value && !bulkPreview.value.can_submit) issues.push('Resolve the bulk-file validation errors or remove the bulk file before review.')
  if (attachments.value.length + (bulkFile.value && !attachments.value.includes(bulkFile.value) ? 1 : 0) > uploadLimits.value.max_attachments) issues.push(`A maximum of ${uploadLimits.value.max_attachments} attachments is allowed.`)
  return issues
}
function goReview() {
  errors.value = validate()
  if (!errors.value.length) { mode.value = 'review'; confirmed.value = false; window.scrollTo({ top: 0, behavior: 'smooth' }) }
}
function editRequest() { mode.value = 'edit'; confirmed.value = false; errors.value = []; window.scrollTo({ top: 0, behavior: 'smooth' }) }
function selectAttachments(event: Event) {
  const input = event.target as HTMLInputElement
  const selected = Array.from(input.files || [])
  const bulkCount = bulkFile.value && !attachments.value.includes(bulkFile.value) ? 1 : 0
  const invalidType = selected.find(file => !uploadLimits.value.allowed_extensions.includes(`.${file.name.split('.').pop()?.toLowerCase()}`))
  const tooLarge = selected.find(file => file.size > uploadLimits.value.max_attachment_bytes)
  if (attachments.value.length + bulkCount + selected.length > uploadLimits.value.max_attachments) {
    errors.value = [`A maximum of ${uploadLimits.value.max_attachments} attachments is allowed. Remove a file before adding more.`]
    input.value = ''; return
  }
  if (invalidType || tooLarge) {
    errors.value = [invalidType ? `File type is not allowed: ${invalidType.name}` : `File exceeds the ${(uploadLimits.value.max_attachment_bytes / 1048576).toFixed(0)} MB limit: ${tooLarge?.name}`]
    input.value = ''; return
  }
  const total = attachments.value.reduce((sum, file) => sum + file.size, 0) + (bulkFile.value && !attachments.value.includes(bulkFile.value) ? bulkFile.value.size : 0) + selected.reduce((sum, file) => sum + file.size, 0)
  if (total > uploadLimits.value.max_total_attachment_bytes) {
    errors.value = ['Combined attachments exceed the configured size limit.']
    input.value = ''; return
  }
  errors.value = []
  attachments.value = [...attachments.value, ...selected]
  input.value = ''
}
function removeAttachment(index: number) { attachments.value.splice(index, 1) }
async function importFile(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  input.value = ''
  if (!file) return
  errors.value = []; importing.value = true; bulkPreview.value = null
  try {
    const result = await api.previewBulk(file)
    bulkPreview.value = result
    if (result.can_submit) {
      bulkFile.value = file
      users.value = [...new Map(result.rows.map((row: any) => [row.user_identifier, { user_identifier: row.user_identifier, display_name: '', source: 'imported' as const }])).values()]
      changes.value = result.rows.map((row: any) => ({ field_name: row.field_name, current_value: row.current_value || '', requested_value: row.requested_value || '', reason: row.reason || '', applies_to_all: false, affected_user_ids: [row.user_identifier] }))
    }
  } catch (e: any) { errors.value = [errorText(e)] }
  finally { importing.value = false }
}
function clearBulkFile() { bulkFile.value = null; bulkPreview.value = null; users.value = [{ user_identifier: '', display_name: '', source: 'manual' }]; changes.value = [{ field_name: '', current_value: '', requested_value: '', reason: '', applies_to_all: false, affected_user_ids: [] }] }
function attachmentsForSubmit() { return bulkFile.value ? [...attachments.value, ...(!attachments.value.includes(bulkFile.value) ? [bulkFile.value] : [])] : attachments.value }
async function submitRequest() {
  if (!confirmed.value || submitting.value) return
  errors.value = validate()
  if (errors.value.length) { mode.value = 'edit'; return }
  submitting.value = true
  const payload = {
    idempotency_key: idempotencyKey.value,
    session_id: props.sessionId,
    confirmed: true,
    category: category.value,
    workflow_request_id: category.value === 'workflow_request' ? requestId.value.trim() : null,
    summary: summary.value.trim(), description: description.value.trim(),
    priority: priority.value.trim() || null, remarks: remarks.value.trim() || null,
    affected_users: usableUsers.value.map(user => ({ ...user, user_identifier: user.user_identifier.trim(), display_name: user.display_name.trim() || null })),
    requested_changes: category.value === 'technical_issue' ? [] : changes.value.map(change => ({ ...change, field_name: change.field_name.trim(), current_value: change.current_value.trim() || null, requested_value: change.requested_value.trim() || null, reason: change.reason.trim() || null }))
  }
  try {
    receipt.value = await api.submitSupportRequest(payload, attachmentsForSubmit())
    mode.value = 'done'
  } catch (e: any) { errors.value = [errorText(e)] }
  finally { submitting.value = false }
}
</script>

<template>
  <section class="support-form-shell" :class="kind" :lang="language">
    <div class="support-form-top"><button class="support-back" @click="emit('back')">← <span>Back to chat</span></button><span class="form-secure">◇ Private support request</span></div>
    <div v-if="mode === 'done' && receipt" class="request-receipt">
      <div class="receipt-icon" :class="receipt.notification_status === 'SENT' ? 'success' : 'warning'">{{ receipt.notification_status === 'SENT' ? '✓' : '!' }}</div>
      <p class="form-eyebrow">SUPPORT REQUEST SAVED</p>
      <h2>{{ receipt.notification_status === 'SENT' ? 'Request submitted' : 'Request saved; email not sent' }}</h2>
      <p class="receipt-note">{{ receipt.message }} The support team must review and perform any approved change; no production record was changed.</p>
      <div class="receipt-reference"><span>SUPPORT REFERENCE</span><strong>{{ receipt.support_reference }}</strong></div>
      <div class="receipt-status"><span>Request status</span><strong>{{ receipt.status }}</strong><span>Email notification</span><strong :class="receipt.notification_status === 'SENT' ? 'text-success' : 'text-warning'">{{ receipt.notification_status }}</strong></div>
      <button class="support-primary" @click="emit('submitted', receipt)">Return to conversation</button>
    </div>
    <template v-else>
      <div class="support-form-heading"><p class="form-eyebrow">INTERNAL SUPPORT</p><h2>{{ mode === 'review' ? 'Review your request' : 'Request a change or support' }}</h2><p>{{ mode === 'review' ? 'Check the details below. You can go back to edit before submitting.' : 'Describe what the support team should review. This form only submits a request; it does not change company records.' }}</p></div>
      <div v-if="errors.length" class="form-errors" role="alert"><strong>Please review:</strong><ul><li v-for="issue in errors" :key="issue">{{ issue }}</li></ul></div>
      <div v-if="mode === 'edit'" class="support-form-body">
        <form @submit.prevent="goReview">
          <section class="form-section"><div class="form-section-title"><span>01</span><div><h3>Request type</h3><p>Choose what kind of change or support you need.</p></div></div>
            <div class="category-grid"><label class="category-choice" :class="{ selected: category === 'workflow_request' }"><input v-model="category" type="radio" value="workflow_request"><span class="choice-icon">↗</span><strong>Workflow request / form</strong><small>Change information or status on an existing request.</small></label><label class="category-choice" :class="{ selected: category === 'direct_user_modification' }"><input v-model="category" type="radio" value="direct_user_modification"><span class="choice-icon">◎</span><strong>User information</strong><small>Update a user's branch, department, profile, or details.</small></label><label class="category-choice" :class="{ selected: category === 'system_access' }"><input v-model="category" type="radio" value="system_access"><span class="choice-icon">◇</span><strong>System access / configuration</strong><small>Ask support to review a permission or configuration change.</small></label><label class="category-choice" :class="{ selected: category === 'technical_issue' }"><input v-model="category" type="radio" value="technical_issue"><span class="choice-icon">⚠</span><strong>Technical issue</strong><small>Report an error or unexpected behavior.</small></label></div>
          </section>
          <section class="form-section"><div class="form-section-title"><span>02</span><div><h3>Request details</h3><p>Give the support team a clear summary and context.</p></div></div>
            <label v-if="category === 'workflow_request'" class="support-field"><span>Workflow request ID <b>Required</b></span><input v-model="requestId" placeholder="e.g. REQ-000123" maxlength="150" required></label>
            <label class="support-field"><span>Request title <b>Required</b></span><input v-model="summary" placeholder="Short summary of the change" maxlength="250" required></label>
            <label class="support-field"><span>Detailed description <b>Required</b></span><textarea v-model="description" rows="3" placeholder="What should be changed, and why? Include relevant context." maxlength="10000" required></textarea></label>
            <div class="form-two-col"><label class="support-field"><span>Priority / urgency <small>Optional</small></span><input v-model="priority" placeholder="Leave blank if unsure" maxlength="50"></label><label class="support-field"><span>Additional remarks <small>Optional</small></span><input v-model="remarks" placeholder="Anything else support should know" maxlength="5000"></label></div>
          </section>
          <section class="form-section"><div class="form-section-title"><span>03</span><div><h3>Affected users</h3><p>Enter the people whose records or information will be changed. Names and IDs are requester-provided and are not verified against a directory.</p></div></div>
            <div class="bulk-import-box"><div><strong>Many users or different changes per person?</strong><small>Import a spreadsheet with one row per user and field change (up to {{ uploadLimits.max_users }} users).</small></div><a class="template-link" :href="api.bulkTemplateUrl" download>Download CSV template ↓</a><label class="upload-small">{{ importing ? 'Checking file…' : 'Upload CSV / XLSX' }}<input type="file" accept=".csv,.xlsx" :disabled="importing" @change="importFile"></label></div>
            <div v-if="bulkPreview" class="import-summary" :class="{ invalid: !bulkPreview.can_submit }"><div class="import-stats"><span><strong>{{ bulkPreview.total_rows }}</strong>Total rows</span><span><strong>{{ bulkPreview.valid_rows }}</strong>Valid</span><span><strong>{{ bulkPreview.invalid_rows }}</strong>Invalid</span><span><strong>{{ bulkPreview.duplicate_rows }}</strong>Duplicates</span><span><strong>{{ bulkPreview.affected_users_count }}</strong>Users</span></div><div v-if="bulkPreview.errors?.length" class="row-errors"><strong>Fix the file before continuing</strong><p v-for="row in bulkPreview.errors" :key="row.row">Row {{ row.row }}: {{ row.errors.join(', ') }}</p></div><button v-if="bulkFile" type="button" class="text-button" @click="clearBulkFile">Remove imported file and edit users manually</button></div>
            <div v-if="!bulkFile" class="user-editor"><div v-for="(user, index) in users" :key="index" class="user-entry"><span class="entry-index">{{ String(index + 1).padStart(2, '0') }}</span><label class="support-field"><span>User ID <b>Required</b></span><input v-model="user.user_identifier" placeholder="Employee ID or user ID" maxlength="150"></label><label class="support-field"><span>Display name <small>Optional</small></span><input v-model="user.display_name" placeholder="Name, if known" maxlength="200"></label><button v-if="users.length > 1" type="button" class="remove-entry" aria-label="Remove user" @click="removeUser(index)">×</button></div><button v-if="users.length < uploadLimits.max_users" type="button" class="add-row" @click="addUser">＋ Add affected user</button></div>
          </section>
          <section v-if="category !== 'technical_issue'" class="form-section"><div class="form-section-title"><span>04</span><div><h3>Requested changes</h3><p>Describe one or more changes and select the people each change applies to.</p></div></div>
            <article v-for="(change, index) in changes" :key="index" class="change-entry"><div class="change-entry-head"><strong>Change {{ index + 1 }}</strong><button v-if="changes.length > 1" type="button" class="remove-entry" aria-label="Remove change" @click="removeChange(index)">×</button></div><label class="support-field"><span>Field or item to change <b>Required</b></span><input v-model="change.field_name" placeholder="e.g. Branch, Department, Request status" maxlength="200"></label><div class="form-two-col"><label class="support-field"><span>Current value <small>Where known</small></span><input v-model="change.current_value" placeholder="Current value" maxlength="4000"></label><label class="support-field"><span>Requested new value</span><input v-model="change.requested_value" placeholder="New value, if applicable" maxlength="4000"></label></div><label class="support-field"><span>Reason or instructions <small>Optional if a new value is provided</small></span><textarea v-model="change.reason" rows="2" placeholder="Explain why or describe a non-standard change" maxlength="4000"></textarea></label><label class="apply-all"><input v-model="change.applies_to_all" type="checkbox"> Apply this change to all affected users</label><label v-if="!change.applies_to_all" class="support-field"><span>Apply this change to <b>Required</b></span><select v-model="change.affected_user_ids" multiple :disabled="!usableUsers.length" size="3"><option v-for="user in usableUsers" :key="user.user_identifier" :value="user.user_identifier">{{ userLabel(user) }}</option></select><small class="field-hint">Use Ctrl / ⌘ to select more than one user.</small></label></article><button type="button" class="add-row" @click="addChange">＋ Add another change</button>
          </section>
          <section class="form-section"><div class="form-section-title"><span>{{ category === 'technical_issue' ? '04' : '05' }}</span><div><h3>Supporting files</h3><p>Optional. Files are stored privately with this request and are not exposed through public links.</p></div></div><label class="drop-zone"><span class="drop-icon">↑</span><strong>Add attachments</strong><small>{{ uploadLimits.allowed_extensions.join(', ').toUpperCase() }} · Maximum {{ uploadLimits.max_attachments }} files, {{ (uploadLimits.max_attachment_bytes / 1048576).toFixed(0) }} MB each</small><input ref="fileInput" type="file" multiple :accept="uploadLimits.allowed_extensions.join(',')" @change="selectAttachments"></label><div v-if="attachmentsForSubmit().length" class="attachment-list"><div v-for="(file, index) in attachmentsForSubmit()" :key="`${file.name}-${index}`" class="attachment-item"><span>▧</span><div><strong>{{ file.name }}</strong><small>{{ (file.size / 1024).toFixed(0) }} KB{{ file === bulkFile ? ' · Bulk data file' : '' }}</small></div><button v-if="file !== bulkFile" type="button" aria-label="Remove attachment" @click="removeAttachment(attachments.indexOf(file))">×</button></div></div></section>
          <div class="form-footer"><span>Next: review all details before submitting.</span><button class="support-primary" type="submit">Review request <span>→</span></button></div>
        </form>
      </div>
      <div v-else class="support-review">
        <div class="review-banner"><span>✓</span><div><strong>Review before submission</strong><small>Your request will be sent to the configured support team. No production change happens automatically.</small></div></div>
        <section class="review-card"><div class="review-card-title"><h3>Request details</h3><button @click="editRequest">Edit</button></div><dl><dt>Category</dt><dd>{{ category.replaceAll('_',' ') }}</dd><template v-if="category === 'workflow_request'"><dt>Request ID</dt><dd>{{ requestId }}</dd></template><dt>Title</dt><dd>{{ summary }}</dd><dt>Description</dt><dd class="preserve-text">{{ description }}</dd><dt v-if="priority">Priority</dt><dd v-if="priority">{{ priority }}</dd><dt v-if="remarks">Remarks</dt><dd v-if="remarks" class="preserve-text">{{ remarks }}</dd></dl></section>
        <section class="review-card"><div class="review-card-title"><h3>Affected users <span>{{ usableUsers.length }}</span></h3><button @click="editRequest">Edit</button></div><div v-if="usableUsers.length" class="review-users"><div v-for="user in usableUsers" :key="user.user_identifier"><strong>{{ user.user_identifier }}</strong><span>{{ user.display_name || 'Name not provided' }}</span><small>{{ user.source }}</small></div></div><p v-else class="review-empty">No individual users listed.</p></section>
        <section v-if="category !== 'technical_issue' && changes.length" class="review-card"><div class="review-card-title"><h3>Requested changes <span>{{ changes.length }}</span></h3><button @click="editRequest">Edit</button></div><div v-for="(change,index) in changes" :key="index" class="review-change"><strong>{{ change.field_name }}</strong><span>{{ change.current_value || 'Current value not provided' }} <b>→</b> {{ change.requested_value || 'See explanation' }}</span><small>Applies to: {{ change.applies_to_all ? 'all affected users' : change.affected_user_ids.join(', ') }}</small><small v-if="change.reason">Reason: {{ change.reason }}</small></div></section>
        <section class="review-card"><div class="review-card-title"><h3>Attachments <span>{{ attachmentsForSubmit().length }}</span></h3><button @click="editRequest">Edit</button></div><p v-if="!attachmentsForSubmit().length" class="review-empty">No attachments.</p><div v-for="file in attachmentsForSubmit()" :key="file.name" class="review-file">▧ {{ file.name }}</div></section>
        <label class="confirm-check"><input v-model="confirmed" type="checkbox"><span>I confirm this support request is accurate and ready to submit.</span></label>
        <div class="form-footer"><button class="support-secondary" :disabled="submitting" @click="editRequest">← Back to edit</button><button class="support-primary" :disabled="!confirmed || submitting" @click="submitRequest">{{ submitting ? 'Submitting…' : 'Submit support request' }} <span>→</span></button></div>
      </div>
    </template>
  </section>
</template>
