<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import {
  Button,
  TextInput,
  ErrorMessage,
  frappeRequest,
} from 'frappe-ui'

const router = useRouter()

const email = ref('')
const password = ref('')
const loading = ref(false)
const errorMessage = ref('')

async function login() {
  errorMessage.value = ''

  if (!email.value.trim() || !password.value) {
    errorMessage.value =
      'Please enter your email address and password.'
    return
  }

  loading.value = true

  try {
    await frappeRequest({
      url: '/api/method/login',
      method: 'POST',
      params: {
        usr: email.value.trim(),
        pwd: password.value,
      },
    })

    await router.push('/my-contracts')
  } catch (error: any) {
    errorMessage.value =
      error?.messages?.[0] ||
      error?.message ||
      'Unable to sign in. Please check your credentials and try again.'
  } finally {
    loading.value = false
  }
}
</script>
<template>
  <div class="flex min-h-screen items-center justify-center bg-[#EEF5FF] p-6">
    <main
      class="w-full max-w-md border border-[#D6E5FA] bg-white p-8 shadow-lg shadow-blue-900/5"
      style="border-radius: 24px"
    >
      <div class="mb-8">
        <div class="mb-5 flex h-11 w-11 items-center justify-center rounded-xl bg-[#E1EDFF] text-[#2563A6]">
          <span class="text-xl font-bold">C</span>
        </div>

        <h1 class="text-2xl font-semibold text-[#173B65]">
          Contract Management
        </h1>

        <p class="mt-2 text-sm text-ink-gray-5">
          Sign in to continue to your workspace
        </p>
      </div>

      <div class="mb-6 border-t border-[#DCE9F8]"></div>

      <form class="space-y-5" @submit.prevent="login">
        <TextInput
          v-model="email"
          label="Email Address"
          type="email"
          placeholder="Enter your email"
        />

        <TextInput
          v-model="password"
          label="Password"
          type="password"
          placeholder="Enter your password"
        />

        <ErrorMessage
          v-if="errorMessage"
          :message="errorMessage"
        />

        <Button
          type="submit"
          variant="solid"
          theme="blue"
          size="lg"
          class="w-full"
          :label="loading ? 'Signing in...' : 'Sign In'"
          :loading="loading"
          :disabled="loading"
        />
      </form>

      <div class="mt-6 border-t border-[#DCE9F8] pt-5">
        <p class="text-xs text-[#6481A2]">
          Contract Management Software
        </p>
      </div>
    </main>
  </div>
</template>
