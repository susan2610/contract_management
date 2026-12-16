
<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import {
  Badge,
  Button,
  ErrorMessage,
  TabButtons,
  TextInput,
  frappeRequest,
} from 'frappe-ui'

interface Contract {
  name: string
  contract_title: string
  contract_type: string
  contract_status: string
  start_date: string | null
  end_date: string | null
}

interface Counterparty {
  name: string
  party_name: string
}

const router = useRouter()

const contracts = ref<Contract[]>([])
const counterparty = ref<Counterparty | null>(null)
const loading = ref(false)
const error = ref('')
const searchQuery = ref('')
const selectedFilter = ref('All Contracts')
const loggingOut = ref(false)

const filterOptions = [
  { label: 'All Contracts', value: 'All Contracts' },
  { label: 'Needs Action', value: 'Needs Action' },
  { label: 'Active', value: 'Active' },
]

async function loadContracts() {
  loading.value = true
  error.value = ''

  try {
    contracts.value = await frappeRequest<Contract[]>({
      url: '/api/method/contract_management.api.counterparty_portal.get_my_contracts',
      method: 'GET',
    })
  } catch (err) {
    error.value =
      err instanceof Error ? err.message : 'Unable to load contracts.'
  } finally {
    loading.value = false
  }
}

async function loadCounterparty() {
  try {
    counterparty.value = await frappeRequest<Counterparty>({
      url: '/api/method/contract_management.api.counterparty_portal.get_my_counterparty',
      method: 'GET',
    })
  } catch (err) {
    console.error('Unable to load counterparty details:', err)
  }
}

onMounted(() => {
  loadContracts()
  loadCounterparty()
})

async function logout() {
  loggingOut.value = true

  try {
    await frappeRequest({
      url: '/api/method/logout',
      method: 'POST',
    })

    window.location.href = '/counterparty-login'
  } catch (err) {
    console.error('Logout failed:', err)
    loggingOut.value = false
  }
}

function openContract(contract: Contract) {
  router.push(`/contract-details/${encodeURIComponent(contract.name)}`)
}

function formatDate(date: string | null) {
  if (!date) return '—'

  return new Date(`${date}T00:00:00`).toLocaleDateString('en-IN', {
    day: '2-digit',
    month: 'short',
    year: 'numeric',
  })
}

const companyName = computed(
  () => counterparty.value?.party_name || 'Counterparty',
)

const companyInitials = computed(() => {
  const words = companyName.value.trim().split(/\s+/)

  if (words.length === 1) {
    return words[0].slice(0, 2).toUpperCase()
  }

  return (words[0][0] + words[words.length - 1][0]).toUpperCase()
})

const actionRequiredCount = computed(() =>
  contracts.value.filter(
    contract => contract.contract_status === 'Counterparty Review',
  ).length,
)

const signingCount = computed(() =>
  contracts.value.filter(contract =>
    ['Sent for Signature', 'Partially Signed'].includes(
      contract.contract_status,
    ),
  ).length,
)

const activeCount = computed(() =>
  contracts.value.filter(
    contract => contract.contract_status === 'Active',
  ).length,
)

const filteredContracts = computed(() => {
  const query = searchQuery.value.toLowerCase().trim()

  return contracts.value.filter(contract => {
    const matchesSearch =
      !query ||
      contract.contract_title?.toLowerCase().includes(query) ||
      contract.name?.toLowerCase().includes(query) ||
      contract.contract_type?.toLowerCase().includes(query)

    let matchesFilter = true

    if (selectedFilter.value === 'Needs Action') {
      matchesFilter = contract.contract_status === 'Counterparty Review'
    } else if (selectedFilter.value === 'Active') {
      matchesFilter = contract.contract_status === 'Active'
    }

    return matchesSearch && matchesFilter
  })
})

function statusTheme(status: string) {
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

function clearFilters() {
  searchQuery.value = ''
  selectedFilter.value = 'All Contracts'
}
</script>

<template>
  <div class="dashboard">

    <!-- Top navigation -->
    <header class="top-navigation">
      <div class="navigation-inner">

        <div class="brand">
          <div class="brand-icon">
            <svg viewBox="0 0 24 24" fill="none">
              <path
                d="M7 3.5h7l5 5V20a1 1 0 0 1-1 1H7a2 2 0 0 1-2-2V5.5a2 2 0 0 1 2-2Z"
                stroke="currentColor"
                stroke-width="1.8"
                stroke-linejoin="round"
              />
              <path
                d="M14 3.5V9h5M8.5 13h7M8.5 16.5h7"
                stroke="currentColor"
                stroke-width="1.8"
                stroke-linecap="round"
              />
            </svg>
          </div>
          <span>Contract Hub</span>
        </div>

        <nav class="navigation-links">
          <span class="navigation-active">My Contracts</span>
        </nav>

        <div class="profile-area">
          <div class="profile-avatar">
            {{ companyInitials }}
          </div>

          <span class="profile-name">{{ companyName }}</span>

          <button
            class="logout-button"
            type="button"
            :disabled="loggingOut"
            @click="logout"
          >
            {{ loggingOut ? 'Logging out...' : 'Logout' }}
          </button>
        </div>

      </div>
    </header>

    <main class="dashboard-content">

      <!-- Welcome -->
      <section class="welcome-section">
        <p class="eyebrow">COUNTERPARTY WORKSPACE</p>
        <h1>Welcome back, {{ companyName }}</h1>
        <p class="welcome-description">
          Here's an overview of your agreements.
        </p>
      </section>

      <!-- Summary cards -->
      <section class="summary-grid">

        <div class="summary-card">
          <p class="summary-label">ACTION REQUIRED</p>
          <p class="summary-number">{{ actionRequiredCount }}</p>
          <p class="summary-description">
            Contracts needing your attention
          </p>
        </div>

        <div class="summary-card">
          <p class="summary-label">AWAITING SIGNATURE</p>
          <p class="summary-number">{{ signingCount }}</p>
          <p class="summary-description">
            Ready for your signature
          </p>
        </div>

        <div class="summary-card">
          <p class="summary-label">ACTIVE AGREEMENTS</p>
          <p class="summary-number">{{ activeCount }}</p>
          <p class="summary-description">
            Signed and in effect
          </p>
        </div>

      </section>

      <!-- Contracts -->
      <section class="contracts-section">
        <div class="contracts-section-heading">
          <div class="contracts-heading">
            <h2>Your Contracts</h2>
            <Badge :label="String(contracts.length)" theme="gray" />
          </div>
        </div>

        <div class="contracts-toolbar">
          <div class="search-wrapper">
            <svg
              class="search-icon"
              viewBox="0 0 24 24"
              fill="none"
              aria-hidden="true"
            >
              <circle
                cx="10.8"
                cy="10.8"
                r="6.8"
                stroke="currentColor"
                stroke-width="1.8"
              />
              <path
                d="m16 16 4 4"
                stroke="currentColor"
                stroke-width="1.8"
                stroke-linecap="round"
              />
            </svg>

            <TextInput
              v-model="searchQuery"
              placeholder="Search by contract name or ID..."
              type="text"
            />
          </div>

          <TabButtons
            v-model="selectedFilter"
            :options="filterOptions"
            variant="subtle"
            size="sm"
          />
        </div>

        <!-- Error -->
        <div v-if="error" class="message-area">
          <ErrorMessage :message="error" />
        </div>

        <!-- Loading -->
        <div
          v-else-if="loading && contracts.length === 0"
          class="empty-state"
        >
          Loading your contracts...
        </div>

        <!-- No contracts -->
        <div
          v-else-if="contracts.length === 0"
          class="empty-state"
        >
          <h3>No contracts found</h3>
          <p>
            There are currently no contracts linked to your account.
          </p>
        </div>

        <!-- No matching contracts -->
        <div
          v-else-if="filteredContracts.length === 0"
          class="empty-state"
        >
          <h3>No matching contracts</h3>
          <p>Try changing your search or filter.</p>

          <Button
            class="clear-button"
            label="Clear Filters"
            @click="clearFilters"
          />
        </div>

        <!-- Contract list -->
        <div v-else class="contract-list">

          <button
            v-for="contract in filteredContracts"
            :key="contract.name"
            type="button"
            class="contract-row"
            @click="openContract(contract)"
          >
            <div class="contract-information">
              <p class="contract-title">
                {{ contract.contract_title }}
              </p>

              <p class="contract-reference">
                {{ contract.name }}

                <span v-if="contract.contract_type">
                  · {{ contract.contract_type }}
                </span>
              </p>
            </div>

            <div class="contract-status">
              <Badge
                :label="contract.contract_status"
                :theme="statusTheme(contract.contract_status)"
              />
            </div>

            <p class="contract-dates">
              {{ formatDate(contract.start_date) }}
              <span>→</span>
              {{ formatDate(contract.end_date) }}
            </p>

            <span class="contract-arrow">›</span>
          </button>

        </div>

        <!-- Footer -->
        <div
          v-if="filteredContracts.length > 0"
          class="list-footer"
        >
          <span>
            Showing {{ filteredContracts.length }} of
            {{ contracts.length }} contracts
          </span>

          <Button
            label="Refresh"
            size="sm"
            variant="ghost"
            :loading="loading"
            @click="loadContracts"
          />
        </div>

      </section>

      <footer class="dashboard-footer">
        Contract Management Portal
      </footer>

    </main>
  </div>
</template>

<style scoped>
.dashboard {
  min-height: 100vh;
  background: var(--clm-page, #F8FAFC);
}

/* Navigation */

.top-navigation {
  height: 72px;
  background: #FFFFFF;
  border-bottom: 1px solid #E2E8F0;
}

.navigation-inner {
  max-width: 1200px;
  height: 100%;
  margin: 0 auto;
  padding: 0 32px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.brand {
  display: flex;
  align-items: center;
  gap: 10px;
  color: #172B4D;
  font-size: 19px;
  font-weight: 700;
  white-space: nowrap;
}

.brand-icon {
  width: 34px;
  height: 34px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #3156C8;
}

.brand-icon svg {
  width: 27px;
  height: 27px;
}

.navigation-links {
  height: 100%;
  display: flex;
  align-items: center;
  gap: 28px;
}

.navigation-active {
  height: 100%;
  display: flex;
  align-items: center;
  padding: 2px 4px 0;
  color: #3156C8;
  border-bottom: 3px solid #3156C8;
  font-size: 14px;
  font-weight: 600;
}

.profile-area {
  display: flex;
  align-items: center;
  gap: 12px;
}

.profile-avatar {
  width: 35px;
  height: 35px;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #F0F4FF;
  color: #3156C8;
  border-radius: 50%;
  font-size: 12px;
  font-weight: 700;
}

.profile-name {
  max-width: 180px;
  overflow: hidden;
  color: #172B4D;
  font-size: 13px;
  font-weight: 400;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.logout-button {
  padding: 8px 12px;
  color: #3156C8;
  background: transparent;
  border: none;
  font-size: 13px;
  font-weight: 400;
  cursor: pointer;
}

.logout-button:hover {
  color: #2746A3;
}

.logout-button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* Main content */

.dashboard-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 46px 32px 32px;
}

/* Welcome */

.welcome-section {
  margin-bottom: 30px;
}

.eyebrow {
  margin-bottom: 12px;
  color: #3156C8;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.13em;
}

.welcome-section h1 {
  margin: 0;
  color: #172B4D;
  font-size: 30px;
  line-height: 1.3;
  font-weight: 700;
}

.welcome-description {
  margin-top: 9px;
  color: #64748B;
  font-size: 14px;
}

/* Summary cards */

.summary-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 18px;
  margin-bottom: 38px;
}

.summary-card {
  min-height: 130px;
  padding: 21px 24px;
  background: #FFFFFF;
  border: 1px solid #E2E8F0;
  border-radius: 12px;
}

.summary-label {
  color: #64748B;
  font-size: 11px;
  font-weight: 400;
  letter-spacing: 0.06em;
}

.summary-number {
  margin-top: 9px;
  color: #172B4D;
  font-size: 30px;
  line-height: 1.2;
  font-weight: 700;
}

.summary-description {
  margin-top: 5px;
  color: #8291A6;
  font-size: 12px;
}

/* Contracts heading and toolbar */

.contracts-section-heading {
  margin-bottom: 16px;
}

.contracts-heading {
  display: flex;
  align-items: center;
  gap: 12px;
}

.contracts-heading h2 {
  margin: 0;
  color: #172B4D;
  font-size: 21px;
  font-weight: 700;
}

.contracts-toolbar {
  display: flex;
  align-items: center;
  gap: 20px;
  width: 100%;
  margin-bottom: 20px;
}

.search-wrapper {
  position: relative;
  flex: 1;
  min-width: 0;
  height: 46px;
  background: #FFFFFF;
  border: 1.5px solid #CBD5E1;
  border-radius: 11px;
}

.search-wrapper:focus-within {
  border-color: #3156C8;
  box-shadow: 0 0 0 3px rgb(49 86 200 / 12%);
}

.search-icon {
  position: absolute;
  z-index: 2;
  left: 16px;
  top: 50%;
  width: 20px;
  height: 20px;
  color: #64748B;
  transform: translateY(-50%);
  pointer-events: none;
}

.search-wrapper :deep(input) {
  width: 100%;
  height: 44px;
  padding-left: 44px !important;
  padding-right: 14px;
  color: #172B4D !important;
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  font-size: 14px;
}

.search-wrapper :deep(input::placeholder) {
  color: #64748B !important;
  opacity: 1;
}

/* Filter buttons */

.contracts-toolbar :deep([data-slot="tab-button"]) {
  height: 46px !important;
  min-height: 46px !important;
  box-sizing: border-box;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: #475569 !important;
  background: #F1F5F9 !important;
  border-color: #E2E8F0 !important;
}

.contracts-toolbar :deep([data-slot="tab-button"][aria-pressed="true"]),
.contracts-toolbar :deep([data-slot="tab-button"][data-state="active"]) {
  color: #FFFFFF !important;
  background: #3156C8 !important;
  border-color: #3156C8 !important;
}
.contracts-toolbar :deep([data-slot="tab-button"]:hover) {
  filter: brightness(0.97);
}
/* Contract list */

.contract-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.contract-row {
  display: grid;
  grid-template-columns:
    minmax(200px, 1.5fr)
    minmax(150px, 1fr)
    minmax(190px, 1fr)
    30px;
  align-items: center;
  gap: 16px;
  width: 100%;
  padding: 18px 21px;
  text-align: left;
  background: #FFFFFF;
  border: 1px solid #E2E8F0;
  border-radius: 11px;
  cursor: pointer;
  transition: border-color 0.15s, box-shadow 0.15s;
}

.contract-row:hover {
  border-color: #A9C6E8;
  box-shadow: 0 3px 12px rgb(30 64 110 / 7%);
}

.contract-title {
  margin: 0;
  color: #172B4D;
  font-size: 14px;
  font-weight: 700;
}

.contract-reference {
  margin: 6px 0 0;
  color: #8291A6;
  font-size: 12px;
}

.contract-dates {
  margin: 0;
  color: #64748B;
  font-size: 12px;
  white-space: nowrap;
}

.contract-dates span {
  padding: 0 5px;
  color: #A0AEC0;
}

.contract-arrow {
  width: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #3156C8;
  background: #F0F4FF;
  border-radius: 50%;
  font-size: 22px;
  line-height: 1;
}

/* Empty and error states */

.empty-state {
  padding: 48px 20px;
  text-align: center;
  color: #64748B;
  background: #FFFFFF;
  border: 1px solid #E2E8F0;
  border-radius: 12px;
}

.empty-state h3 {
  margin: 0;
  color: #172B4D;
  font-size: 16px;
  font-weight: 700;
}

.empty-state p {
  margin-top: 8px;
  font-size: 13px;
}

.clear-button {
  margin-top: 16px;
}

.message-area {
  padding: 16px;
  background: #FFFFFF;
  border-radius: 12px;
}

/* Footer */

.list-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 4px;
  color: #8291A6;
  font-size: 12px;
}

.dashboard-footer {
  padding-top: 30px;
  color: #91A0B3;
  font-size: 12px;
  text-align: center;
}

/* Responsive */

@media (max-width: 850px) {
  .navigation-inner {
    padding: 0 20px;
  }

  .profile-name {
    max-width: 110px;
  }
}

@media (max-width: 760px) {
  .contracts-toolbar {
    flex-direction: column;
    align-items: stretch;
    gap: 12px;
  }

  .top-navigation {
    height: auto;
    min-height: 68px;
  }

  .navigation-inner {
    min-height: 68px;
    flex-wrap: wrap;
    gap: 12px;
    padding: 12px 16px;
  }

  .navigation-links {
    display: none;
  }

  .profile-area {
    gap: 7px;
  }

  .profile-name {
    max-width: 95px;
  }

  .dashboard-content {
    padding: 28px 16px;
  }

  .welcome-section h1 {
    font-size: 25px;
  }

  .summary-grid {
    grid-template-columns: 1fr;
    gap: 12px;
  }

  .summary-card {
    min-height: 115px;
  }

  .contracts-toolbar {
    align-items: stretch;
    flex-direction: column;
  }

  .search-wrapper {
    width: 100%;
  }

  .contract-row {
    grid-template-columns: minmax(0, 1fr) auto;
    gap: 12px;
  }

  .contract-status,
  .contract-dates {
    grid-column: 1;
  }

  .contract-arrow {
    grid-column: 2;
    grid-row: 1 / span 3;
  }
}
</style>
