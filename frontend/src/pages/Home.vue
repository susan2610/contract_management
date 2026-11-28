
<script setup lang="ts">
import { onMounted, ref } from 'vue'
import {
  Badge,
  Button,
  ErrorMessage,
  PageHeader,
  PageHeaderTitle,
  frappeRequest,
  useColorScheme,
} from 'frappe-ui'

interface Contract {
  name: string
  contract_title: string
  contract_type: string
  contract_status: string
  start_date: string | null
  end_date: string | null
}

const { resolvedColorScheme, toggleColorScheme } = useColorScheme()

const contracts = ref<Contract[]>([])
const loading = ref(false)
const error = ref('')

async function loadContracts() {
  loading.value = true
  error.value = ''

  try {
    contracts.value = await frappeRequest<Contract[]>({
      url: '/api/method/contract_management.api.counterparty_portal.get_my_contracts',
      method: 'GET',
    })
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Unable to load contracts.'
  } finally {
    loading.value = false
  }
}

onMounted(loadContracts)
function formatDate(date: string | null) {
  if (!date) return '—'

  return new Date(`${date}T00:00:00`).toLocaleDateString()
}
</script>

<template>
  <PageHeader>
    <PageHeaderTitle title="My Contracts" />

    <Button
      :icon="resolvedColorScheme === 'dark' ? 'lucide-sun' : 'lucide-moon'"
      :tooltip="resolvedColorScheme === 'dark' ? 'Light mode' : 'Dark mode'"
      aria-label="Switch light and dark mode"
      @click="toggleColorScheme"
    />
  </PageHeader>

  <main class="mx-auto max-w-6xl space-y-6 px-4 pb-10 pt-8">
    <div>
      <h1 class="text-2xl font-semibold text-ink-gray-9">
        Your Contracts
      </h1>
      <p class="mt-2 text-sm text-ink-gray-6">
        View and track contracts shared with your company.
      </p>
    </div>

    <div class="flex items-center justify-between">
      <p class="text-sm text-ink-gray-6">
        {{ contracts.length }} contracts
      </p>

      <Button
        label="Refresh"
        icon-left="lucide-refresh-cw"
        :loading="loading"
        @click="loadContracts"
      />
    </div>

    <ErrorMessage
      v-if="error"
      :message="error"
    />

    <div
      v-else-if="loading && contracts.length === 0"
      class="py-10 text-center text-ink-gray-6"
    >
      Loading your contracts...
    </div>

    <div
      v-else-if="contracts?.length === 0"
      class="rounded-lg border border-outline-gray-1 p-8 text-center"
    >
      <h2 class="font-medium text-ink-gray-8">
        No contracts found
      </h2>
      <p class="mt-2 text-sm text-ink-gray-6">
        No contracts are currently linked to your company.
      </p>
    </div>

    <div
      v-else-if="contracts?.length"
      class="overflow-x-auto rounded-lg border border-outline-gray-1"
    >
      <table class="w-full text-left text-sm">
        <thead class="bg-surface-gray-1">
          <tr>
            <th class="px-4 py-3 font-medium text-ink-gray-7">
              Contract
            </th>
            <th class="px-4 py-3 font-medium text-ink-gray-7">
              Type
            </th>
            <th class="px-4 py-3 font-medium text-ink-gray-7">
              Status
            </th>
            <th class="px-4 py-3 font-medium text-ink-gray-7">
              Start Date
            </th>
            <th class="px-4 py-3 font-medium text-ink-gray-7">
              End Date
            </th>
          </tr>
        </thead>

        <tbody>
          <tr
            v-for="contract in contracts"
            :key="contract.name"
            class="border-t border-outline-gray-1"
          >
            <td class="px-4 py-4">
              <p class="font-medium text-ink-gray-9">
                {{ contract.contract_title }}
              </p>
              <p class="mt-1 text-xs text-ink-gray-5">
                {{ contract.name }}
              </p>
            </td>

            <td class="px-4 py-4 text-ink-gray-7">
              {{ contract.contract_type }}
            </td>

            <td class="px-4 py-4">
              <Badge
                :label="contract.contract_status"
                theme="gray"
              />
            </td>

            <td class="px-4 py-4 text-ink-gray-7">
              {{ formatDate(contract.start_date) }}
            </td>

            <td class="px-4 py-4 text-ink-gray-7">
              {{ formatDate(contract.end_date) }}
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </main>
</template>
