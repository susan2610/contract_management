<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  Badge,
  Button,
  ErrorMessage,
  Textarea,
  frappeRequest,
} from 'frappe-ui'

interface Signature {
  status: string | null
  sent_on: string | null
  completed_on: string | null
  has_signed_document: boolean
}

interface ReviewComment {
  name: string
  comment_by: string | null
  content: string
  creation: string
}

interface Contract {
  name: string
  contract_title: string
  contract_type: string
  contract_status: string
  start_date: string | null
  end_date: string | null
  contract_version: string | null
  document: string | null
  version_title: string | null
  version_number: number | null
  signature: Signature
  review_comments: ReviewComment[]
}

const route = useRoute()
const router = useRouter()

const contract = ref<Contract | null>(null)
const loading = ref(true)
const error = ref('')
const documentLoading = ref(false)
const reviewText = ref('')
const reviewSubmitting = ref(false)
const reviewAction = ref<'feedback' | 'Approve' | 'Reject' | null>(null)
const reviewError = ref('')
const reviewSuccess = ref('')

function getErrorMessage(error: unknown, fallback: string) {
  if (error instanceof Error && error.message) return error.message

  if (error && typeof error === 'object') {
    const messages = 'messages' in error ? error.messages : undefined
    if (Array.isArray(messages) && typeof messages[0] === 'string') {
      return messages[0]
    }

    const message = 'message' in error ? error.message : undefined
    if (typeof message === 'string' && message) return message
  }

  return fallback
}

function formatDate(date: string | null) {
  if (!date) return 'Not specified'

  return new Date(date).toLocaleDateString('en-IN', {
    day: '2-digit',
    month: 'short',
    year: 'numeric',
  })
}

function formatDateTime(date: string | null) {
  if (!date) return 'Not specified'

  return new Date(date).toLocaleString('en-IN', {
    day: '2-digit',
    month: 'short',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}

function contractStatusTheme(status: string) {
  if (['Active', 'Executed'].includes(status)) return 'green'

  if (['Sent for Signature', 'Partially Signed', 'Approved'].includes(status)) {
    return 'blue'
  }

  if (
    ['Counterparty Review', 'Internal Review', 'Pending Approval'].includes(
      status,
    )
  ) {
    return 'amber'
  }

  if (['Rejected', 'Cancelled', 'Expired', 'Terminated'].includes(status)) {
    return 'red'
  }

  return 'gray'
}

function signatureStatusClass(status: string | null) {
  switch (status) {
    case 'Completed':
      return 'bg-green-100 text-green-700'

    case 'Sent':
      return 'bg-blue-100 text-blue-700'

    case 'In Progress':
      return 'bg-yellow-100 text-yellow-700'

    case 'Rejected':
    case 'Failed':
      return 'bg-red-100 text-red-700'

    case 'Cancelled':
      return 'bg-gray-100 text-gray-600'

    case 'Draft':
      return 'bg-gray-100 text-gray-700'

    default:
      return 'bg-gray-100 text-gray-600'
  }
}

async function fetchContractDetails() {
  loading.value = true
  error.value = ''

  try {
    const response = await frappeRequest<Contract>({
      url: '/api/method/contract_management.api.counterparty_portal.get_contract_details',
      params: {
        contract_name: String(route.params.name),
      },
    })

    contract.value = response
  } catch (err: unknown) {
    error.value = getErrorMessage(err, 'Unable to load contract details.')
  } finally {
    loading.value = false
  }
}

async function getDocumentBlob() {
  if (!contract.value) {
    throw new Error('Contract details are unavailable.')
  }

  const params = new URLSearchParams({
    contract_name: contract.value.name,
  })

  const response = await fetch(
    `/api/method/contract_management.api.counterparty_portal.download_contract_document?${params}`,
    {
      method: 'GET',
      credentials: 'same-origin',
    },
  )

  if (!response.ok) {
    throw new Error('Unable to retrieve the contract document.')
  }

  return await response.blob()
}

async function viewDocument() {
  const newWindow = window.open('', '_blank')

  if (!newWindow) {
    error.value = 'Please allow pop-ups to view the document.'
    return
  }

  documentLoading.value = true
  error.value = ''

  try {
    const blob = await getDocumentBlob()
    const url = URL.createObjectURL(blob)

    newWindow.location.href = url

    setTimeout(() => URL.revokeObjectURL(url), 60000)
  } catch (err: unknown) {
    newWindow.close()
    error.value = getErrorMessage(err, 'Unable to open the document.')
  } finally {
    documentLoading.value = false
  }
}

async function downloadDocument() {
  documentLoading.value = true
  error.value = ''

  try {
    const blob = await getDocumentBlob()
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')

    link.href = url
    link.download = `${contract.value?.name}-contract-document.pdf`

    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)

    URL.revokeObjectURL(url)
  } catch (err: unknown) {
    error.value = getErrorMessage(err, 'Unable to download the document.')
  } finally {
    documentLoading.value = false
  }
}

async function submitReviewComment() {
  if (!contract.value || contract.value.contract_status !== 'Counterparty Review') {
    reviewError.value = 'This contract is not awaiting counterparty review.'
    return
  }

  const comment = reviewText.value.trim()
  if (!comment) {
    reviewError.value = 'Please add a comment before submitting.'
    return
  }

  reviewSubmitting.value = true
  reviewAction.value = 'feedback'
  reviewError.value = ''
  reviewSuccess.value = ''

  try {
    await frappeRequest({
      url: '/api/method/contract_management.api.counterparty_portal.submit_counterparty_review_comment',
      method: 'POST',
      params: {
        contract_name: contract.value.name,
        comment,
      },
    })

    reviewText.value = ''
    reviewSuccess.value = 'Your feedback has been submitted.'
    await fetchContractDetails()
  } catch (err: unknown) {
    reviewError.value = getErrorMessage(err, 'Unable to submit your feedback.')
  } finally {
    reviewSubmitting.value = false
    reviewAction.value = null
  }
}

async function submitDecision(decision: 'Approve' | 'Reject') {
  if (!contract.value || contract.value.contract_status !== 'Counterparty Review') {
    reviewError.value = 'This contract is not awaiting counterparty review.'
    return
  }

  reviewSubmitting.value = true
  reviewAction.value = decision
  reviewError.value = ''
  reviewSuccess.value = ''

  try {
    await frappeRequest({
      url: '/api/method/contract_management.api.counterparty_portal.submit_counterparty_decision',
      method: 'POST',
      params: {
        contract_name: contract.value.name,
        decision,
        comment: reviewText.value.trim(),
      },
    })

    reviewText.value = ''
    reviewSuccess.value =
      decision === 'Approve'
        ? 'You approved this contract.'
        : 'You rejected this contract.'
    await fetchContractDetails()
  } catch (err: unknown) {
    reviewError.value = getErrorMessage(err, 'Unable to submit your decision.')
  } finally {
    reviewSubmitting.value = false
    reviewAction.value = null
  }
}

function goBack() {
  router.push('/my-contracts')
}

onMounted(fetchContractDetails)
</script>

<template>
  <div class="contract-detail-page">
    <header class="detail-topbar">
      <div class="detail-shell detail-topbar-inner">
        <div class="detail-brand">
          <span class="brand-mark" aria-hidden="true">C</span>
          <span>Contract Hub</span>
        </div>

        <Button
          label="My Contracts"
          icon-left="arrow-left"
          variant="ghost"
          @click="goBack"
        />
      </div>
    </header>

    <main class="detail-shell detail-main">
      <div v-if="loading" class="state-card">
        <p>Loading contract details...</p>
      </div>

      <div v-else-if="error && !contract" class="state-card">
        <ErrorMessage :message="error" />
      </div>

      <div v-else-if="contract">
        <section class="contract-heading">
          <div>
            <p class="detail-eyebrow">CONTRACT DETAILS</p>
            <h1>{{ contract.contract_title }}</h1>
            <p class="contract-reference">
              {{ contract.name }}
              <span v-if="contract.contract_type">· {{ contract.contract_type }}</span>
            </p>
          </div>

          <Badge
            :label="contract.contract_status"
            :theme="contractStatusTheme(contract.contract_status)"
          />
        </section>

        <div class="summary-grid">
          <div class="summary-card">
            <span class="summary-label">CURRENT STATUS</span>
            <Badge
              :label="contract.contract_status"
              :theme="contractStatusTheme(contract.contract_status)"
            />
          </div>
          <div class="summary-card">
            <span class="summary-label">CURRENT VERSION</span>
            <strong>{{ contract.version_number ? `Version ${contract.version_number}` : contract.contract_version || 'Not specified' }}</strong>
          </div>
        </div>

        <div v-if="error" class="detail-error">
          <ErrorMessage :message="error" />
        </div>

        <div class="detail-layout">
          <div class="primary-column">
            <section class="detail-card">
              <div class="card-heading">
                <span class="card-icon overview-icon" aria-hidden="true">i</span>
                <div>
                  <h2>Overview</h2>
                  <p>Key dates and information for this agreement.</p>
                </div>
              </div>

              <dl class="overview-grid">
                <div>
                  <dt>Contract ID</dt>
                  <dd>{{ contract.name }}</dd>
                </div>
                <div>
                  <dt>Contract type</dt>
                  <dd>{{ contract.contract_type || 'Not specified' }}</dd>
                </div>
                <div>
                  <dt>Start date</dt>
                  <dd>{{ formatDate(contract.start_date) }}</dd>
                </div>
                <div>
                  <dt>End date</dt>
                  <dd>{{ formatDate(contract.end_date) }}</dd>
                </div>
              </dl>
            </section>

            <section class="detail-card document-card">
              <div class="document-icon" aria-hidden="true">
                <svg viewBox="0 0 24 24" fill="none">
                  <path d="M7 3.75h7l4.25 4.5v11A1.75 1.75 0 0 1 16.5 21h-9A1.75 1.75 0 0 1 5.75 19.25v-13A2.5 2.5 0 0 1 8.25 3.75Z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" />
                  <path d="M14 4v5h4M8.5 13h7M8.5 16.5h7" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" />
                </svg>
              </div>
              <div class="document-content">
                <p class="detail-eyebrow">LATEST VERSION</p>
                <h2>{{ contract.version_title || 'Contract document' }}</h2>
                <p>
                  {{ contract.version_number ? `Version ${contract.version_number}` : 'Current agreement document' }}
                </p>
              </div>

              <div v-if="contract.document" class="document-actions">
                <Button
                  label="View"
                  icon-left="external-link"
                  :loading="documentLoading"
                  :disabled="documentLoading"
                  @click="viewDocument"
                />
                <Button
                  label="Download"
                  icon-left="download"
                  variant="subtle"
                  :loading="documentLoading"
                  :disabled="documentLoading"
                  @click="downloadDocument"
                />
              </div>

              <p v-else class="document-unavailable">
                No document is attached to the current version.
              </p>
            </section>

            <section
              v-if="contract.contract_status === 'Counterparty Review' || contract.review_comments?.length"
              class="detail-card review-card"
            >
              <div class="card-heading">
                <span class="card-icon review-icon" aria-hidden="true">✦</span>
                <div>
                  <h2>Counterparty review</h2>
                  <p>
                    {{
                      contract.contract_status === 'Counterparty Review'
                        ? 'Share feedback or submit your decision.'
                        : 'Your review and submitted comments.'
                    }}
                  </p>
                </div>
              </div>

              <div
                v-if="contract.contract_status === 'Counterparty Review'"
                class="review-form"
              >
                <Textarea
                  v-model="reviewText"
                  label="Comments"
                  placeholder="Add feedback or a note about your decision..."
                  :disabled="reviewSubmitting"
                  :maxlength="4000"
                  :rows="4"
                />

                <div v-if="reviewError" class="review-message">
                  <ErrorMessage :message="reviewError" />
                </div>
                <p v-if="reviewSuccess" class="review-success" role="status">
                  {{ reviewSuccess }}
                </p>

                <div class="review-actions">
                  <Button
                    label="Submit feedback"
                    variant="outline"
                    theme="blue"
                    :disabled="reviewSubmitting || !reviewText.trim()"
                    :loading="reviewAction === 'feedback'"
                    @click="submitReviewComment"
                  />
                  <span class="review-action-spacer" aria-hidden="true"></span>
                  <Button
                    label="Reject"
                    theme="red"
                    variant="outline"
                    :disabled="reviewSubmitting"
                    :loading="reviewAction === 'Reject'"
                    @click="submitDecision('Reject')"
                  />
                  <Button
                    label="Approve"
                    theme="blue"
                    variant="solid"
                    :disabled="reviewSubmitting"
                    :loading="reviewAction === 'Approve'"
                    @click="submitDecision('Approve')"
                  />
                </div>
              </div>

              <div v-if="contract.review_comments?.length" class="review-history">
                <h3>Review history</h3>
                <article
                  v-for="comment in contract.review_comments"
                  :key="comment.name"
                  class="review-comment"
                >
                  <div class="review-comment-heading">
                    <strong>{{ comment.comment_by || 'You' }}</strong>
                    <time>{{ formatDateTime(comment.creation) }}</time>
                  </div>
                  <p>{{ comment.content }}</p>
                </article>
              </div>
            </section>
          </div>

          <aside class="secondary-column">
            <section class="detail-card">
              <div class="card-heading">
                <span class="card-icon signature-icon" aria-hidden="true">✎</span>
                <div>
                  <h2>Signature</h2>
                  <p>Electronic signing progress.</p>
                </div>
              </div>

              <template v-if="contract.signature?.status">
                <div class="signature-status-row">
                  <span class="summary-label">STATUS</span>
                  <span
                    class="signature-status"
                    :class="signatureStatusClass(contract.signature.status)"
                  >
                    {{ contract.signature.status }}
                  </span>
                </div>

                <dl class="signature-grid">
                  <div>
                    <dt>Sent on</dt>
                    <dd>{{ formatDateTime(contract.signature.sent_on) }}</dd>
                  </div>
                  <div>
                    <dt>Completed on</dt>
                    <dd>{{ formatDateTime(contract.signature.completed_on) }}</dd>
                  </div>
                  <div>
                    <dt>Signed document</dt>
                    <dd>{{ contract.signature.has_signed_document ? 'Available' : 'Not available yet' }}</dd>
                  </div>
                </dl>
              </template>

              <div v-else class="empty-note">
                No signature request has been created for this contract.
              </div>
            </section>
          </aside>
        </div>
      </div>
    </main>
  </div>
</template>

<style scoped>
.contract-detail-page {
  min-height: 100vh;
  color: #172b4d;
  background: #f5f8fc;
}

.detail-shell {
  width: min(1120px, calc(100% - 48px));
  margin: 0 auto;
}

.detail-topbar {
  height: 68px;
  background: #fff;
  border-bottom: 1px solid #e2e8f0;
}

.detail-topbar-inner,
.detail-brand {
  display: flex;
  align-items: center;
}

.detail-topbar-inner {
  height: 100%;
  justify-content: space-between;
}

.detail-brand {
  gap: 10px;
  font-size: 16px;
  font-weight: 700;
}

.brand-mark {
  display: grid;
  width: 32px;
  height: 32px;
  place-items: center;
  color: #fff;
  background: #3156c8;
  border-radius: 10px;
  font-size: 15px;
}

.detail-main {
  padding-top: 40px;
  padding-bottom: 56px;
}

.contract-heading {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 20px;
  margin-bottom: 24px;
}

.detail-eyebrow,
.summary-label {
  display: block;
  margin: 0 0 8px;
  color: #718198;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.1em;
}

.contract-heading h1 {
  margin: 0;
  color: #172b4d;
  font-size: clamp(24px, 3vw, 32px);
  font-weight: 700;
  line-height: 1.2;
}

.contract-reference {
  margin: 9px 0 0;
  color: #718198;
  font-size: 13px;
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
  margin-bottom: 20px;
}

.summary-card,
.detail-card,
.state-card {
  background: #fff;
  border: 1px solid #e2e8f0;
  border-radius: 14px;
  box-shadow: 0 3px 12px rgb(23 43 77 / 3%);
}

.summary-card {
  display: flex;
  min-height: 88px;
  flex-direction: column;
  align-items: flex-start;
  justify-content: center;
  gap: 7px;
  padding: 14px 18px;
}

.summary-card .summary-label {
  margin: 0;
}

.summary-card strong {
  color: #172b4d;
  font-size: 15px;
  font-weight: 650;
}

.detail-layout {
  display: grid;
  grid-template-columns: minmax(0, 1.4fr) minmax(310px, 1fr);
  align-items: start;
  gap: 18px;
}

.primary-column,
.secondary-column {
  display: grid;
  gap: 18px;
}

.detail-card {
  min-width: 0;
  padding: 22px;
}

.card-heading {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 22px;
}

.card-heading h2,
.document-content h2 {
  margin: 0;
  color: #172b4d;
  font-size: 15px;
  font-weight: 700;
}

.card-heading p,
.document-content > p:last-child {
  margin: 4px 0 0;
  color: #718198;
  font-size: 12px;
}

.card-icon {
  display: grid;
  width: 34px;
  height: 34px;
  flex: 0 0 34px;
  place-items: center;
  border: 1px solid #d6e0f0;
  border-radius: 10px;
  font-size: 16px;
}

.overview-icon {
  color: #3156c8;
  background: #f0f4ff;
}

.signature-icon {
  color: #5362a5;
  background: #f2f3ff;
}

.review-icon {
  color: #3156c8;
  background: #f0f4ff;
}

.overview-grid,
.signature-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 20px 16px;
  margin: 0;
}

.overview-grid dt,
.signature-grid dt {
  margin-bottom: 6px;
  color: #8491a3;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.07em;
  text-transform: uppercase;
}

.overview-grid dd,
.signature-grid dd {
  overflow-wrap: anywhere;
  margin: 0;
  color: #26364f;
  font-size: 13px;
  font-weight: 600;
}

.document-card {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 18px;
  background: linear-gradient(110deg, #fff 60%, #f7f8ff);
}

.document-icon {
  display: grid;
  width: 52px;
  height: 52px;
  flex: 0 0 52px;
  place-items: center;
  color: #fff;
  background: #3156c8;
  border-radius: 13px;
}

.document-icon svg {
  width: 25px;
  height: 25px;
}

.document-content {
  min-width: 0;
  flex: 1;
}

.document-content .detail-eyebrow {
  margin-bottom: 5px;
}

.document-content h2 {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.document-content > p:last-child {
  margin-top: 5px;
}

.document-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.document-unavailable {
  max-width: 190px;
  margin: 0;
  color: #718198;
  font-size: 12px;
}

.signature-status-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 18px;
}

.signature-status-row .summary-label {
  margin: 0;
}

.signature-status {
  display: inline-flex;
  border-radius: 999px;
  padding: 5px 10px;
  font-size: 11px;
  font-weight: 600;
}

.review-form {
  display: grid;
  gap: 14px;
}

.review-actions {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}

.review-action-spacer {
  flex: 1;
}

.review-message {
  margin-top: -4px;
}

.review-success {
  margin: 0;
  color: #287451;
  font-size: 12px;
}

.review-history {
  display: grid;
  gap: 12px;
  margin-top: 20px;
  padding-top: 18px;
  border-top: 1px solid #edf1f6;
}

.review-history h3 {
  margin: 0;
  color: #26364f;
  font-size: 12px;
  font-weight: 700;
}

.review-comment {
  padding: 12px;
  background: #f7f9fc;
  border-radius: 10px;
}

.review-comment-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.review-comment-heading strong {
  color: #26364f;
  font-size: 11px;
}

.review-comment-heading time {
  color: #8491a3;
  font-size: 10px;
}

.review-comment p {
  margin: 8px 0 0;
  color: #52647e;
  font-size: 12px;
  line-height: 1.5;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

.empty-note {
  padding: 14px;
  color: #718198;
  background: #f7f9fc;
  border-radius: 10px;
  font-size: 12px;
  line-height: 1.5;
}

.detail-error {
  margin-bottom: 18px;
}

.state-card {
  padding: 28px;
  text-align: center;
  color: #718198;
  font-size: 13px;
}

.state-card p {
  margin: 0;
}

@media (max-width: 760px) {
  .detail-shell {
    width: min(100% - 32px, 560px);
  }

  .detail-main {
    padding-top: 28px;
  }

  .summary-grid {
    grid-template-columns: 1fr;
    gap: 10px;
  }

  .summary-card {
    min-height: 74px;
  }

  .detail-layout {
    grid-template-columns: 1fr;
  }

  .contract-heading {
    align-items: flex-start;
    flex-direction: column;
  }

  .document-card {
    flex-wrap: wrap;
  }

  .document-actions {
    width: 100%;
    padding-left: 67px;
  }

  .document-unavailable {
    width: 100%;
    max-width: none;
    padding-left: 67px;
  }

  .review-action-spacer {
    display: none;
  }
}

@media (max-width: 420px) {
  .overview-grid,
  .signature-grid {
    grid-template-columns: 1fr;
    gap: 15px;
  }

  .detail-card {
    padding: 18px;
  }

}
</style>