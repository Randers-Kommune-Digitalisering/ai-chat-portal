<script setup>
    import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
    import { fetchUserInfo } from '@/services/keycloakService'

    const loading = ref(true)
    const iframeRef = ref(null)
    const userInfo = ref(null)

    const props = defineProps({
        gpt: {
            type: String,
            default: 'randers-gpt'
        }
    })

    const emit = defineEmits(['content-loaded', 'iframe-ready', 'new-conversation', 'chat-cleared'])

    const hostname = ref('')
    if (typeof window !== 'undefined') {
        hostname.value = window.location.hostname
    }

    function deriveDomainFromHostname(currentHostname) {
        const host = (currentHostname ?? '').trim().toLowerCase()
        if (!host) return ''

        // If the hostname has multiple subdomains (e.g. chat.data.randers.dk),
        // drop the left-most label to get the base domain (data.randers.dk).
        const parts = host.split('.').filter(Boolean)
        if (parts.length >= 3) return parts.slice(1).join('.')
        return host
    }

    const domain = computed(() => deriveDomainFromHostname(hostname.value))
    const isExternalUser = computed(() => (hostname.value ?? '').includes('-ekstern.'))

    onMounted(() => {
        hostname.value = window.location.hostname
        console.debug('This hostname:', hostname.value)
    })

    const iframeSrc = computed(() => {
        const gptHost = (props.gpt ?? '').trim()
        if (!gptHost) return ''

        if (/^https?:\/\//i.test(gptHost)) return gptHost
        if (gptHost.includes('.')) return `https://${gptHost}/`

        const externalSuffix = isExternalUser.value ? '-ekstern' : ''
        const baseDomain = domain.value
        if (!baseDomain) return ''
        else if (baseDomain === 'localhost' || baseDomain.startsWith('127.')) {
            return `http://${gptHost}.localhost:3001/`
        }
        const url = `https://${gptHost}${externalSuffix}.${baseDomain}/`
        // Ensure `url` is a valid, parseable URL before returning it
        try {
            return new URL(url).toString()
        } catch (err) {
            console.warn('Invalid iframe URL derived:', url, err)
            return ''
        }
    })

    const iframeOrigin = computed(() => {
        try {
            return iframeSrc.value ? new URL(iframeSrc.value).origin : null
        } catch {
            return null
        }
    })

    const userEmail = computed(() => userInfo.value?.email ?? null)

    watch(iframeSrc, () => {
        loading.value = true
    })

    async function ensureUserInfoLoaded() {
        if (userInfo.value) return userInfo.value
        try {
            userInfo.value = await fetchUserInfo()
        } catch (err) {
            console.warn('Failed to fetch user info for iframe init:', err)
        }
        return userInfo.value
    }

    async function handleWindowMessage(event) {
        const expectedOrigin = iframeOrigin.value
        const iframeWindow = iframeRef.value?.contentWindow

        // Security checks
        if (!expectedOrigin) return
        if (event.origin !== expectedOrigin) return
        if (iframeWindow && event.source !== iframeWindow) return

        // Payload checks
        const data = event.data
        if (!data || typeof data !== 'object') return

        // Reply with user data when iframe is ready
        if (data.type === 'IFRAME_READY') {
            emit('iframe-ready')
            await ensureUserInfoLoaded()
            iframeWindow?.postMessage(
                {
                    type: 'PARENT_INIT',
                    version: 1,
                    userEmail: userEmail.value,
                },
                expectedOrigin
            )
        }

        // Update content loading state (unlock UI)
        else if (data.type === 'IFRAME_CONTENT_LOADED') {
            console.log('Chat window reported content loaded')
            emit('content-loaded')
        }

        else if (data.type === 'NEW_CONVERSATION') {
            console.log('Chat window reported new conversation started')
            console.debug('New conversation data:', data.conversation)
            emit('new-conversation', data.conversation)
        }

        else if (data.type === 'CHAT_CLEARED') {
            console.log('Chat window reported chat cleared')
            emit('chat-cleared')
        }
    }

    async function loadConversation(permit) {
        console.debug('Loading conversation with permit')
        const targetWindow = iframeRef.value?.contentWindow
        if (!targetWindow) return

        const targetOrigin = iframeOrigin.value
        if (!targetOrigin) {
            console.warn('Missing/invalid iframe origin for LOAD_CONVERSATION')
            return
        }
        if (typeof permit !== 'string' || !permit) {
            console.warn('Missing/invalid permit for LOAD_CONVERSATION')
            return
        }

        targetWindow.postMessage({ type: 'LOAD_CONVERSATION', version: 2, permit }, targetOrigin)
    }

    async function clearConversation() {
        const targetWindow = iframeRef.value?.contentWindow
        if (!targetWindow) return

        const targetOrigin = iframeOrigin.value
        if (!targetOrigin) {
            console.warn('Missing/invalid iframe origin for CLEAR_CONVERSATION')
            return
        }
        targetWindow.postMessage(
            { type: "CLEAR_CONVERSATION" },
            targetOrigin
        )
    }

    defineExpose({
        loadConversation,
        clearConversation,
        loading,
    })

    onMounted(async () => {
        window.addEventListener('message', handleWindowMessage)
        await ensureUserInfoLoaded()
    })

    onBeforeUnmount(() => {
        window.removeEventListener('message', handleWindowMessage)
    })
</script>

<template>
    <div v-if="props.gpt" class="gpt-container">
        <iframe
            ref="iframeRef"
            :src="iframeSrc"
            allow="clipboard-read; clipboard-write"
            style="width: 100%; height: 100dvh; border: none;"
            @load="loading = false"
            v-show="!loading"
        ></iframe>
        <div v-if="loading" class="loading-overlay">
            Indlæser assistent...
        </div>
    </div>
    <div v-else style="color: red;">
        Assistenten blev ikke indlæst korrekt.
        Prøv en anden assistent, eller opret en IT-support sag hvis problem fortsætter.
    </div>
</template>

<style scoped>
    iframe {
        display: block;
        opacity: 1;
        visibility: visible;
        position: relative;
    }
    .gpt-container {
        width: 100%;
        height: 100dvh;
        position: relative;
        background-color: #FFFEFA;
    }
    .loading-overlay {
        position: absolute;
        top: 0; left: 0;
        width: 100%;
        height: 100%;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    
    @media (prefers-color-scheme: dark) {
        .gpt-container {
            background-color: #222326;
        }
        .loading-overlay {
            color: #EEE;
        }
    }
</style>