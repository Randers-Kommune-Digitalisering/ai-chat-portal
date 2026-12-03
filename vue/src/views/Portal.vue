<script setup>
    import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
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

    onMounted(() => {
        hostname.value = window.location.hostname
        console.debug('This hostname:', hostname.value)
    })

    const iframeSrc = computed(() => {
        const gptHost = (props.gpt ?? '').trim()
        if (!gptHost) return ''

        if (/^https?:\/\//i.test(gptHost)) return gptHost
        if (gptHost.includes('.')) return `https://${gptHost}/`

        const baseDomain = domain.value
        if (!baseDomain) return ''
        else if (baseDomain === 'localhost' || baseDomain.startsWith('127.')) {
            return `http://${gptHost}.localhost:3001/`
        }
        const url = `https://${gptHost}.${baseDomain}/`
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

    let pendingLoadResolvers = []

    function onIframeLoad() {
        loading.value = false
        const resolvers = pendingLoadResolvers
        pendingLoadResolvers = []
        resolvers.forEach((resolve) => resolve())
    }

    async function focusIframe() {
        // The iframe is hidden (v-show) until @load fires, and hidden elements can't receive focus
        if (loading.value) {
            await new Promise((resolve) => pendingLoadResolvers.push(resolve))
        }
        await nextTick()
        iframeRef.value?.focus()
    }

    defineExpose({
        loadConversation,
        clearConversation,
        focusIframe,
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
    <div v-if="props.gpt" class="data-app-frame">
        <iframe
            ref="iframeRef"
            :src="iframeSrc"
            allow="clipboard-read; clipboard-write; fullscreen; focus-without-user-activation"
            style="width: 100%; height: 100dvh; border: none;"
            @load="onIframeLoad"
            :class="{ 'iframe-loading': loading }"
            sandbox="allow-scripts allow-same-origin allow-forms allow-popups allow-popups-to-escape-sandbox"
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
    /* Hide visually only: display/visibility hidden would block the chat app from focusing its input while loading */
    iframe.iframe-loading {
        opacity: 0;
        pointer-events: none;
    }
    .data-app-frame {
        width: 100%;
        height: 100dvh;
        position: relative;
        background-color: #FFFEFA;
        display: block !important;
    }
    .loading-overlay {
        position: absolute;
        top: 0; left: 0;
        width: 100%;
        height: 100%;
        display: flex;
        align-items: center;
        justify-content: center;
        background-color: inherit;
    }
    
    @media (prefers-color-scheme: dark) {
        .data-app-frame {
            background-color: #222326;
        }
        .loading-overlay {
            color: #EEE;
        }
    }
</style>