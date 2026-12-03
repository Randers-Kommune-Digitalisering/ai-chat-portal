<script setup>
    import { ref, computed, onMounted, onBeforeUnmount, nextTick, watch, toRaw } from 'vue'
    import { useRouter, useRoute } from 'vue-router'
    import { useCookies } from 'vue3-cookies'
    import { marked } from 'marked'
    import RandersLogo from '@/components/Randers-logo.vue'
    import gpts from '@/assets/gpts.json'
    import promptGuide from '@/assets/prompt_guide.md?raw'
    import WelcomeScreen from '@/components/WelcomeScreen.vue'
    import UserInfo from '@/components/Login.vue'
    import ExternalLink from '@/components/ExternalLink.vue'

    const assistantNameByUid = computed(() => {
        const source = Array.isArray(assistants) ? assistants : (assistants?.value || [])
        return source.reduce((map, assistant) => {
            if (assistant && assistant.uid != null) {
                map[assistant.uid] = assistant.name
            }
            return map
        }, {})
    })
    import { fetchConversations, disableConversation, renameConversation, fetchConversationLoadPermit } from '@/services/backend-service'

    const { cookies } = useCookies()
    const userInfo = ref(null)
    const userConversations = ref([])
    const currentGPT = ref(null)
    const currentGPTNameId = ref('')
    const currentConversationId = ref(null)
    const sidebarVisible = ref(true)
    const infobarVisible = ref(false)
    const userInfoRef = ref(null)
    const isLoadingConversation = ref(false)
    const isIframeReady = ref(false)
    const router = useRouter()
    const route = useRoute()
    const hoverTooltip = ref({ visible: false, text: '', x: 0, y: 0 })
    const conversationDropdown = ref({ visible: false, id: null, x: 0, y: 0 })
    const editingConversationId = ref(null)
    const renameFailedIds = ref(new Set())
    const externalLinkComponent = ref(null)
    const initialConversationDisplayLimit = 7
    const conversationDisplayLimit = ref(initialConversationDisplayLimit)
    const sidebarScrollWindow = ref(null)
    const hasContentBelowSidebarScrollWindow = ref(false)
    let activeSidebarFadeHeader = null

    const displayedConversations = computed(() => userConversations.value.slice(0, conversationDisplayLimit.value))
    const canLoadMoreConversations = computed(() => displayedConversations.value.length < userConversations.value.length)

    function updateSidebarScrollIndicators() {
        const element = sidebarScrollWindow.value
        if (!element) return

        const hasContentAbove = element.scrollTop > 1
        hasContentBelowSidebarScrollWindow.value = element.scrollTop + element.clientHeight < element.scrollHeight - 1

        let nextFadeHeader = null
        if (hasContentAbove) {
            const windowTop = element.getBoundingClientRect().top
            nextFadeHeader = [...element.querySelectorAll('.sidebar-section > .header')]
                .filter(header => {
                    const rect = header.getBoundingClientRect()
                    return rect.top <= windowTop + 1 && rect.bottom > windowTop
                })
                .at(-1) ?? null
        }
        if (nextFadeHeader !== activeSidebarFadeHeader) {
            activeSidebarFadeHeader?.classList.remove('has-scroll-fade')
            activeSidebarFadeHeader = nextFadeHeader
            activeSidebarFadeHeader?.classList.add('has-scroll-fade')
        }
    }

    function loadMoreConversations() {
        if (!canLoadMoreConversations.value) return
        conversationDisplayLimit.value += 3
    }


    function showHoverTooltip(event, text) {
        if (!text) return
        const target = event?.currentTarget
        if (!(target instanceof Element)) return
        // Delay showing tooltips
        if (showHoverTooltip._timeoutId) {
            clearTimeout(showHoverTooltip._timeoutId)
        }
        showHoverTooltip._timeoutId = window.setTimeout(() => {
            // Only show if the element is still hovered
            if (!document.contains(target) || !target.matches(':hover')) return

            const liveRect = target.getBoundingClientRect()
            hoverTooltip.value = {
                visible: true,
                text,
                x: liveRect.right + 16,
                y: liveRect.top,
            }
        }, 300)
    }

    function hideHoverTooltip() {
        hoverTooltip.value = { ...hoverTooltip.value, visible: false }
    }

    function toggleConversationDropdown(conversationId, event) {
        const target = event?.currentTarget
        if (!(target instanceof Element)) {
            conversationDropdown.value = { visible: false, id: null, x: 0, y: 0 }
            return
        }
        if (conversationDropdown.value.visible && conversationDropdown.value.id === conversationId) {
            conversationDropdown.value = { visible: false, id: null, x: 0, y: 0 }
            return
        }
        const rect = target.getBoundingClientRect()
        conversationDropdown.value = {
            visible: true,
            id: conversationId,
            x: rect.right - 28,
            y: rect.top + 28,
        }
    }

    function syncCurrentGPTNameIdFromRoute() {
        // NOTE: `route.params` is a reactive Proxy; logging it directly can appear empty due to lazy console evaluation.
        const gptParam = (toRaw(route.params) ?? {}).gpt
        const uid = Array.isArray(gptParam) ? gptParam[0] : gptParam
        currentGPTNameId.value = typeof uid === 'string' ? uid : ''
        currentConversationId.value = null
    }

    watch(
        () => (toRaw(route.params) ?? {}).gpt,
        () => syncCurrentGPTNameIdFromRoute(),
        // `flush: 'post'` helps when the initial navigation resolves just after mount.
        { immediate: true, flush: 'post' }
    )

    // Assistants loaded from gpts.json
    const assistants = ref(gpts.map(gpt => ({ ...gpt })))
    // Assistants with `roles_allowed` are only shown if the user has at least one of the listed roles.
    // Hidden by default until user info (and roles) are loaded.
    function isAssistantAllowed(assistant) {
        const allowed = assistant.roles_allowed
        if (!Array.isArray(allowed)) return true
        const userRoles = Array.isArray(userInfo.value?.roles) ? userInfo.value.roles : []
        return allowed.some(role => userRoles.includes(role))
    }
    const visibleAssistants = computed(() => assistants.value.filter(isAssistantAllowed))
    const stickyAssistants = computed(() => visibleAssistants.value.filter(a => a.isSticky))
    const favoriteAssistants = computed(() => visibleAssistants.value.filter(a => a.isFavorite && !a.isSticky))
    const nonFavoriteAssistants = computed(() => visibleAssistants.value.filter(a => !a.isFavorite && !a.isSticky))

    watch([favoriteAssistants, nonFavoriteAssistants, displayedConversations], () => {
        nextTick(updateSidebarScrollIndicators)
    }, { flush: 'post' })

    function saveFavoritesToCookies() {
        const favoriteUids = assistants.value.filter(a => a.isFavorite).map(a => a.uid)
        cookies.set('randers_gpt_favorite_gpts', JSON.stringify(favoriteUids), '30d')
    }

    function loadFavoritesFromCookies() {
        const cookie = cookies.get('randers_gpt_favorite_gpts')
        let favoriteUids = []
        if (cookie) {
            try {
                favoriteUids = JSON.parse(cookie)
            } catch (e) {
                favoriteUids = []
            }
        }
        // Set isFavorite for existing assistants
        assistants.value.forEach(a => {
            a.isFavorite = favoriteUids.includes(a.uid)
        })
    }

    function toggleFavorite(assistant) {
        assistants.value.forEach(a => {
            if (a.uid === assistant.uid) {
                a.isFavorite = !a.isFavorite
            }
        })
        saveFavoritesToCookies()
    }

    async function waitForIframeReady(timeoutMs = 10000) {
        if (isIframeReady.value) {
            return
        }

        return new Promise((resolve, reject) => {
            const timer = setTimeout(() => {
                stop()
                reject(new Error('Timed out waiting for iframe to become ready'))
            }, timeoutMs)

            const stop = watch(
                isIframeReady,
                (ready) => {
                    if (ready) {
                        clearTimeout(timer)
                        stop()
                        resolve()
                    }
                },
                { immediate: false }
            )
        })
    }

    async function loadConversation(id, gptId) {
        currentConversationId.value = null

        // Load GPT if not already loaded
        if (currentGPTNameId.value !== gptId) {
            let route = assistants.value.find(a => a.uid === gptId)?.route

            if (route) {
                currentGPTNameId.value = gptId
                isLoadingConversation.value = true
                isIframeReady.value = false
                await router.push(route)

                await nextTick(async () => {
                    // Wait until iframe is ready (signaled by isIframeReady)
                    try {
                        await waitForIframeReady()
                    } catch (error) {
                        console.warn('Failed while waiting for iframe to be ready', error)
                        isLoadingConversation.value = false
                        isIframeReady.value = false
                        currentConversationId.value = null
                        return
                    }
                })

            } else {
                console.warn('No route found for GPT ID:', gptId)
                // Reset loading state on failure to resolve route
                isLoadingConversation.value = false
                isIframeReady.value = false
                return
            }
        }

        // Request a short-lived backend-issued permit (prevents spoofing raw IDs into the iframe)
        const permit = await fetchConversationLoadPermit(id)
        if (!permit) {
            console.warn('Failed to fetch conversation load permit')
            // Reset loading state when permit cannot be fetched
            isLoadingConversation.value = false
            isIframeReady.value = false
            currentConversationId.value = null
            return
        }

        // Then call loadConversation on the current GPT component (Portal.vue exposes this method)
        const instance = currentGPT.value
        if (!instance) {
            console.warn('Current GPT component instance is not available')
            isLoadingConversation.value = false
            isIframeReady.value = false
            currentConversationId.value = null
            return
        }

        const functionCall = instance.loadConversation ?? instance.$?.exposed?.loadConversation
        if (typeof functionCall === 'function') {
            functionCall(permit)
            isLoadingConversation.value = true
            currentConversationId.value = id
        } else {
            console.warn('Current GPT component does not have loadConversation method')
            console.debug('Current GPT value:', instance)
        }
    }

    async function clearCurrentConversation() {
        currentConversationId.value = null
        isLoadingConversation.value = false

        const instance = currentGPT.value
        const functionCall = instance?.clearConversation ?? instance?.$?.exposed?.clearConversation
        if (typeof functionCall === 'function') {
            await functionCall()
        } else {
            console.warn('Current GPT component does not have clearConversation method')
        }
    }

    function onExternalLinkClick(title, href) {
        externalLinkComponent.value = {
            title,
            href
        }
    }

    async function onAssistantClick(assistant, event) {
        // If the user clicks the currently selected GPT, clear the current conversation in the Portal iframe.
        if (assistant?.uid && assistant.uid === currentGPTNameId.value) {
            event?.preventDefault?.()
            await clearCurrentConversation()
            return
        }

        // Normal navigation: reset selected conversation immediately for UI.
        currentConversationId.value = null
        currentGPTNameId.value = assistant?.uid ?? ''
    }

    function onIframeReady() {
        // Called when iframe signals it is ready
        isIframeReady.value = true
        // Only focus fresh chats; existing conversations are being loaded into the iframe
        if (!isLoadingConversation.value) {
            currentGPT.value?.focusIframe?.()
        }
    }

    function onContentLoaded() {
        // Called when iframe signals content (conversation) is loaded
        isLoadingConversation.value = false
        sidebarVisible.value = window.innerWidth >= 850
    }

    function onChatCleared() {
        currentConversationId.value = null
        isLoadingConversation.value = false
        conversationDropdown.value = { visible: false, id: null, x: 0, y: 0 }
        sidebarVisible.value = window.innerWidth >= 850
    }

    function _disableConversation(conversationId) {
        disableConversation(conversationId)
            .then(() => {
                console.debug('Conversation disabled successfully:', conversationId)
                // Remove from local list
                userConversations.value = userConversations.value.filter(c => c.id !== conversationId)
                // If it was the current conversation, clear it
                if (currentConversationId.value === conversationId) {
                    clearCurrentConversation()
                }
                // Hide dropdown
                conversationDropdown.value = { visible: false, id: null, x: 0, y: 0 }   
            })
            .catch(err => {
                console.error('Error disabling conversation:', err)
            })
    }

    function startRenameConversation(conversationId) {
        conversationDropdown.value = { visible: false, id: null, x: 0, y: 0 }
        renameFailedIds.value.delete(conversationId)
        editingConversationId.value = conversationId
        nextTick(() => {
            const el = document.querySelector(`.conversation-title[data-conversation-id="${conversationId}"]`)
            if (!el) return
            el.focus()
            const range = document.createRange()
            range.selectNodeContents(el)
            const selection = window.getSelection()
            selection.removeAllRanges()
            selection.addRange(range)
        })
    }

    function insertPlainTextAtCaret(el, text) {
        const selection = window.getSelection()
        if (!selection.rangeCount || !el.contains(selection.anchorNode)) return
        const range = selection.getRangeAt(0)
        range.deleteContents()
        const node = document.createTextNode(text)
        range.insertNode(node)
        range.setStartAfter(node)
        range.collapse(true)
        selection.removeAllRanges()
        selection.addRange(range)
    }

    function onConversationTitlePaste(event) {
        event.preventDefault()
        const text = (event.clipboardData?.getData('text/plain') || '').replace(/\s+/g, ' ')
        insertPlainTextAtCaret(event.currentTarget, text)
    }

    // Fallback for browsers without 'plaintext-only': strip any markup the moment it appears.
    function onConversationTitleInput(event) {
        const el = event.currentTarget
        if (el.children.length === 0) return
        el.textContent = el.textContent.replace(/\s+/g, ' ')
        const range = document.createRange()
        range.selectNodeContents(el)
        range.collapse(false)
        const selection = window.getSelection()
        selection.removeAllRanges()
        selection.addRange(range)
    }

    function onConversationTitleKeydown(event, conversation) {
        if (event.key === 'Enter') {
            event.preventDefault()
            event.target.blur()
        } else if (event.key === 'Escape') {
            event.target.textContent = conversation.title
            event.target.blur()
        }
    }

    async function commitRenameConversation(event, conversation) {
        if (editingConversationId.value !== conversation.id) return
        editingConversationId.value = null
        const el = event.target
        // Caret navigation may have scrolled the overflow-hidden container; reset it.
        if (el.parentElement) el.parentElement.scrollLeft = 0
        const previousTitle = conversation.title
        const newTitle = el.textContent.trim()
        // Reset the DOM text so Vue stays in sync with the model after the user edited it directly.
        el.textContent = previousTitle
        if (!newTitle || newTitle === previousTitle) return

        conversation.title = newTitle
        const success = await renameConversation(conversation.id, newTitle)
        if (!success && conversation.title === newTitle) {
            conversation.title = previousTitle
            renameFailedIds.value.add(conversation.id)
        }
    }

    function closeConversationDropdownOnOutsideClick(event) {
        if (!conversationDropdown.value.visible) return
        const target = event?.target
        if (!(target instanceof Element)) {
            conversationDropdown.value = { visible: false, id: null, x: 0, y: 0 }
            return
        }
        // Keep open when clicking the dropdown itself or its toggle (ellipsis).
        if (target.closest('.conversation-dropdown') || target.closest('.options-label')) return
        conversationDropdown.value = { visible: false, id: null, x: 0, y: 0 }
    }

    // Clicks inside the iframe don't reach this document, but they move focus out of the window.
    function closeConversationDropdownOnWindowBlur() {
        if (conversationDropdown.value.visible)
            conversationDropdown.value = { visible: false, id: null, x: 0, y: 0 }
    }

    onMounted(async () => {
        // Close the conversation dropdown when clicking anywhere outside it.
        document.addEventListener('click', closeConversationDropdownOnOutsideClick)
        window.addEventListener('blur', closeConversationDropdownOnWindowBlur)
        window.addEventListener('resize', updateSidebarScrollIndicators)
        nextTick(updateSidebarScrollIndicators)

        // Ensure the initial navigation has finished before reading params.
        await router.isReady()

        // Load favorites from cookies
        loadFavoritesFromCookies()
        if (window.innerWidth < 850) 
            sidebarVisible.value = false

        // Load user info from UserInfo component
        try {
            const info = await userInfoRef.value?.getUserInfo()
            if (info)
                userInfo.value = info
            else
                console.warn('User info was not found')
        } catch (e) {
            console.error('Error fetching user info (from parent):', e)
        }

        // Fetch conversations
        const conversations = await fetchConversations(userInfo.value)
        userConversations.value = conversations
    })

    onBeforeUnmount(() => {
        document.removeEventListener('click', closeConversationDropdownOnOutsideClick)
        window.removeEventListener('blur', closeConversationDropdownOnWindowBlur)
        window.removeEventListener('resize', updateSidebarScrollIndicators)
        if (showHoverTooltip._timeoutId) {
            clearTimeout(showHoverTooltip._timeoutId)
            showHoverTooltip._timeoutId = undefined
        }
    })

    const addConversation = (conversation) => {
        if (!conversation || !conversation.id || !conversation.gpt_id || !conversation.title) return
        userConversations.value.unshift(conversation)
        currentConversationId.value = conversation.id
    }

    // Prompt guide markdown rendering with collapsible sections
    // Collapsible animation logic
    var renderer = new marked.Renderer();
    renderer.link = function(href, title, text) {
        var link = marked.Renderer.prototype.link.call(this, href, title, text)
        return link.replace("<a","<a target='_blank' ")
    }
    marked.setOptions({ renderer: renderer })
    function renderMarkdownContent(mdText) {
        const tokens = marked.lexer(mdText)
        let html = ''
        let insideDiv = false
        let sectionIndex = 0
        for (let i = 0; i < tokens.length; i++) {
            const token = tokens[i]
            if (token.type === 'heading' && token.depth === 1) {
                if (insideDiv) {
                    html += '<div class="collapse-section-button"><i class="fa-solid fa-chevron-up"></i> Skjul afsnit <i class="fa-solid fa-chevron-up"></i></div></div>'
                    insideDiv = false
                }
                // Add data-section-index for JS targeting
                html += `<h1 data-section-index="${sectionIndex}" class="collapsible-header">${token.text}</h1>`
                insideDiv = true
                html += `<div class="collapsible-section" data-section-index="${sectionIndex}">`
                sectionIndex++
            } else {
                html += marked.parser([token])
            }
        }
        if (insideDiv) {
            html += '<div class="collapse-section-button"><i class="fa-solid fa-chevron-up"></i> Skjul afsnit <i class="fa-solid fa-chevron-up"></i></div></div>'
        }
        return html
    }

    // Animate height transitions for collapsible sections
    function setupCollapsibleAnimation() {
        setTimeout(() => {
            const headers = document.querySelectorAll('.infobar-markdown .collapsible-header')
            headers.forEach(header => {
                const index = header.getAttribute('data-section-index')
                const section = document.querySelector(`.infobar-markdown .collapsible-section[data-section-index='${index}']`)
                if (!section) return
                const paragraphs = section.querySelectorAll('p')
                section.dataset.transitioning = 'false'
                // Initial collapsed state
                if (!section.classList.contains('expanded')) {
                    section.style.height = '5rem'
                    paragraphs.forEach(p => p.classList.add('clamped'))
                } else {
                    section.style.height = 'auto'
                    paragraphs.forEach(p => p.classList.remove('clamped'))
                }

                // Collapse/expand by header
                header.onclick = () => {
                    if (section.dataset.transitioning === 'true') return
                    if (section.classList.contains('expanded')) {
                        // Collapse: from auto to fixed
                        section.dataset.transitioning = 'true'
                        section.style.height = section.scrollHeight + 'px'
                        section.classList.remove('expanded')
                        paragraphs.forEach(p => p.classList.remove('clamped'))
                        setTimeout(() => {
                            section.style.height = '5rem'
                        }, 10)
                        section.addEventListener('transitionend', function handler(e) {
                            if (e.propertyName === 'height') {
                                paragraphs.forEach(p => p.classList.add('clamped'))
                                section.dataset.transitioning = 'false'
                                section.removeEventListener('transitionend', handler)
                            }
                        })
                    } else {
                        // Expand: from collapsed to scrollHeight, then auto
                        section.dataset.transitioning = 'true'
                        section.style.height = section.scrollHeight + 'px'
                        section.classList.add('expanded')
                        paragraphs.forEach(p => p.classList.remove('clamped'))
                        section.addEventListener('transitionend', function handler(e) {
                            if (e.propertyName === 'height') {
                                section.style.height = 'auto'
                                section.dataset.transitioning = 'false'
                                section.removeEventListener('transitionend', handler)
                            }
                        })
                    }
                }

                // Collapse by collapse-section-button
                const collapseBtn = section.querySelector('.collapse-section-button')
                if (collapseBtn) {
                    collapseBtn.onclick = (e) => {
                        e.stopPropagation()
                        if (section.dataset.transitioning === 'true') return
                        if (section.classList.contains('expanded')) {
                            section.dataset.transitioning = 'true'
                            section.style.height = section.scrollHeight + 'px'
                            section.classList.remove('expanded')
                            paragraphs.forEach(p => p.classList.remove('clamped'))
                            setTimeout(() => {
                                section.style.height = '5rem'
                            }, 10)
                            section.addEventListener('transitionend', function handler(ev) {
                                if (ev.propertyName === 'height') {
                                    paragraphs.forEach(p => p.classList.add('clamped'))
                                    section.dataset.transitioning = 'false'
                                    section.removeEventListener('transitionend', handler)
                                }
                            })
                        }
                    }
                }

                // Only expand by clicking the section itself
                section.onclick = (e) => {
                    // Prevent bubbling to header if header is inside section
                    if (section.dataset.transitioning === 'true') return
                    if (!section.classList.contains('expanded')) {
                        // Only expand, not collapse
                        section.dataset.transitioning = 'true'
                        section.style.height = section.scrollHeight + 'px'
                        section.classList.add('expanded')
                        paragraphs.forEach(p => p.classList.remove('clamped'))
                        section.addEventListener('transitionend', function handler(ev) {
                            if (ev.propertyName === 'height') {
                                section.style.height = 'auto'
                                section.dataset.transitioning = 'false'
                                section.removeEventListener('transitionend', handler)
                            }
                        })
                    }
                }
            })
        }, 100)
    }

    // Watch infobarVisible and markdown content
    watch(infobarVisible, (val) => {
        if (val) {
            setupCollapsibleAnimation()
        }
    })
</script>
<template>
    <ExternalLink v-if="externalLinkComponent" :title="externalLinkComponent.title" :href="externalLinkComponent.href" @cancel="externalLinkComponent = null" />
    <WelcomeScreen />
    <UserInfo ref="userInfoRef" /> 

    <div :class="['sidebar', { 'hidden': !sidebarVisible }]" >

        <div class="logo">
            <RandersLogo />
            <span>Randers AI</span>
        </div>

        <template v-if="stickyAssistants.length > 0">
            <div class="no-header"></div>
            <div class="menuItem-list stickies">
                <router-link
                    v-for="assistant in stickyAssistants"
                    :key="assistant.name"
                    :to="assistant.route"
                    @click="onAssistantClick(assistant, $event)"
                    @mouseenter="showHoverTooltip($event, assistant.tooltip)"
                    @mouseleave="hideHoverTooltip">
                        <span>{{ assistant.name }}</span>
                        <div class="tooltip">{{ assistant.tooltip }}</div>
                </router-link>
            </div>
        </template>

        <template v-if="favoriteAssistants.length > 0">
            <div class="header margin-top">Favoritter</div>
            <div class="menuItem-list favorites">
                <router-link
                    v-for="assistant in favoriteAssistants"
                    :key="assistant.name"
                    :to="assistant.route"
                    @click.stop="onAssistantClick(assistant, $event)"
                    @mouseenter="showHoverTooltip($event, assistant.tooltip)"
                    @mouseleave="hideHoverTooltip">
                        <span><i class="fa-solid fa-robot"></i> {{ assistant.name }}</span>
                        <i class="fa-solid fa-star" @click.stop.prevent="toggleFavorite(assistant)"></i>
                        <div class="tooltip">{{ assistant.tooltip }}</div>
                </router-link>
            </div>
        </template>

        <div :class="['sidebar-scrollwindow-wrap', {
            'has-content-below': hasContentBelowSidebarScrollWindow
        }]">
        <div ref="sidebarScrollWindow" class="sidebar-scrollwindow" @scroll="updateSidebarScrollIndicators">

        <template v-if="nonFavoriteAssistants.length > 0">
            <div class="sidebar-section margin-top">
                <div class="header">{{ favoriteAssistants.length > 0 ? 'Flere ' : '' }}Assistenter</div>
                <div class="menuItem-list">
                    <template v-for="assistant in nonFavoriteAssistants" :key="assistant.name">
                        <router-link
                            v-if="assistant.route"
                            :to="assistant.route"
                            @click.stop.prevent="onAssistantClick(assistant, $event)"
                            @mouseenter="showHoverTooltip($event, assistant.tooltip)"
                            @mouseleave="hideHoverTooltip">
                                <span><i class="fa-solid fa-robot"></i> {{ assistant.name }}</span>
                                <i class="fa-regular fa-star" @click.stop.prevent="toggleFavorite(assistant)"></i>
                                <div class="tooltip">{{ assistant.tooltip }}</div>
                        </router-link>
                        <span v-else
                            class="item"
                            @click="onExternalLinkClick(assistant.name, assistant.link)"
                            rel="noopener"
                            @mouseenter="showHoverTooltip($event, assistant.tooltip)"
                            @mouseleave="hideHoverTooltip">
                                <span><i class="fa-solid fa-arrow-up-right-from-square"></i> {{ assistant.name }}</span>
                                <div class="tooltip">{{ assistant.tooltip }}</div>
                        </span>
                    </template>
                </div>
            </div>
        </template>

        <div class="sidebar-section margin-top">
            <div class="header">Samtaler</div>
            <div class="menuItem-list">
                <span v-if="userConversations.length === 0" class="item disabled">Ingen historik</span>
                <a
                    v-else
                    href="#"
                    @click.prevent="currentConversationId !== conversation.id ? loadConversation(conversation.id, conversation.gpt_id) : null"
                    @mouseenter="showHoverTooltip($event, conversation.title)"
                    @mouseleave="hideHoverTooltip"
                    v-for="conversation in displayedConversations"
                    :key="conversation.id"
                    :class="['conversation-link', {'disabled': isLoadingConversation && currentConversationId !== conversation.id , 'selected': currentConversationId === conversation.id, 'dropdown-open': conversationDropdown.id === conversation.id || editingConversationId === conversation.id}]">
                        <div>
                            <i :class="[(currentConversationId === conversation.id ? 'fa-solid' : 'fa-regular'), 'fa-message']"></i>
                            <span class="gpt-label" v-if="currentConversationId !== conversation.id && editingConversationId !== conversation.id">{{ assistantNameByUid[conversation.gpt_id] }}</span>
                            <span @click.stop.prevent="toggleConversationDropdown(conversation.id, $event)" class="options-label"><i class="fa-solid fa-ellipsis-vertical"></i></span>
                            <span
                                :class="['conversation-title', { 'rename-failed': renameFailedIds.has(conversation.id) }]"
                                :data-conversation-id="conversation.id"
                                :contenteditable="editingConversationId === conversation.id ? 'plaintext-only' : 'false'"
                                v-text="conversation.title"
                                @click="editingConversationId === conversation.id && $event.stopPropagation()"
                                @keydown="onConversationTitleKeydown($event, conversation)"
                                @paste="onConversationTitlePaste"
                                @drop.prevent
                                @input="onConversationTitleInput"
                                @blur="commitRenameConversation($event, conversation)"></span>
                            <div class="tooltip">{{ conversation.title }}</div>
                        </div>
                </a>
                <span
                    v-if="canLoadMoreConversations"
                    class="load-more-conversations"
                    @click="loadMoreConversations">
                        Vis flere ..
                </span>
            </div>
        </div>

        <div class="sidebar-section margin-top">
            <div class="header">Kom godt i gang</div>
            <div class="menuItem-list">
                <a
                    href="#"
                    @click="infobarVisible = !infobarVisible"
                    :class="{'selected': infobarVisible}">
                        <span><i class="fa-solid fa-list"></i> Guide til prompting</span>
                </a>
                <span
                    class="item"
                    @click="onExternalLinkClick('Broen', 'https://broen.randers.dk/digitalisering/ai-univers/retningslinjer-for-generativ-ai/')">
                        <span><i class="fa-solid fa-arrow-up-right-from-square"></i> Retningslinjer for brug</span>
                </span>
            </div>
        </div>

        </div>
        </div>

        <div class="userinfoContainer">
            <div>
                <span><i class="fa-solid fa-user"></i></span>
                {{ userInfo ? userInfoRef.first_and_last_name(userInfo.name) : 'Gæst' }}
            </div>
        </div>
    </div><!-- /sidebar -->
    
    <div :class="['infobar', { 'hidden': !infobarVisible }]">
        <div class="header">Guide til prompting
            <i class="fa-solid fa-square-xmark" @click="infobarVisible = false"></i>
        </div>
        <div class="infobar-markdown" v-html="renderMarkdownContent(promptGuide)"></div>
    </div>

    <div class="content">
        <router-view v-slot="{ Component }">
            <component :is="Component" ref="currentGPT" @content-loaded="onContentLoaded" @iframe-ready="onIframeReady" @new-conversation="addConversation" @chat-cleared="onChatCleared" />
        </router-view>
    </div>

    <div class="toggleSidebarButton" @click="sidebarVisible = !sidebarVisible">
        <i :class="['fa-solid', sidebarVisible ? 'fa-chevron-left' : 'fa-chevron-right']"></i>
    </div>

    <div
        v-if="hoverTooltip.visible"
        class="global-tooltip"
        :style="{ left: hoverTooltip.x + 'px', top: hoverTooltip.y + 'px' }">
        {{ hoverTooltip.text }}
    </div>

    <div
        v-if="conversationDropdown.visible"
        class="conversation-dropdown"
        :style="{ left: conversationDropdown.x + 'px', top: conversationDropdown.y + 'px' }"
        @click.stop>
        <div class="dropdown-option" @click.stop="startRenameConversation(conversationDropdown.id)">Omdøb</div>
        <div class="dropdown-option danger" @click.stop="_disableConversation(conversationDropdown.id)">Slet</div>
    </div>

</template>


<style scoped>
/* Mobile first */
.sidebar
{
    position: fixed;
    top: 0;
    bottom: 0;
    left: 0;
    width: 25rem;
    max-width: 100%;

    background-color: #FEFCF7;
    border-right: 1px solid #eee;

    display: flex;
    flex-direction: column;
    align-items: center;
    padding-top: 1.2rem;
    color: rgb(49, 51, 63);
    transition: transform 0.4s ease-in-out;
    z-index: 1;
    user-select: none;
}
.sidebar.hidden {
    transform: translateX(-100%);
    overflow-x: hidden;
}
    .sidebar .no-header {
        margin-top: 0.6rem;
        width: 100%;
        border-bottom: 1px dashed #eee;
        background-color: inherit;
    }
    .sidebar .header {
        font-size: 1.1rem;
        font-weight: 600;
        width: 100%;
        padding: 0.5rem 2rem;
        text-transform: uppercase;
        border-bottom: 1px dashed #eee;
        background-color: inherit;
    }
    .sidebar .header.margin-top {
        margin-top: 2.6rem;
    }
    .sidebar .logo {
        width: 100%;
        padding-left: 2rem;
        margin-bottom: 0.4rem;
        display: flex;
        align-items: center;
        justify-content: flex-start;
        gap: 1.5rem;
        font-size: 2rem;
    }

/* Sticky section headers inside the scrollwindow.
   By wrapping each header + its section content in `.sidebar-section`,
   sticky headers remain pinned only while their own section is in view. */
.sidebar-scrollwindow {
    position: relative;
    flex: 1 1 auto;
    width: 100%;
    min-height: 0;
    overflow-y: auto;
    /* Keep Y scroll but never show an X scrollbar */
    overflow-x: hidden;
    scrollbar-gutter: stable;
    padding: 0;
    /* Sidebar-friendly, narrow scrollbar */
    scrollbar-width: thin;
    scrollbar-color: #d6d6d6 transparent;
    &::-webkit-scrollbar {
        width: 0.5rem;
    }
    &::-webkit-scrollbar {
        width: 0.5rem;
    }
    &::-webkit-scrollbar-track {
        background: transparent;
    }
    &::-webkit-scrollbar-thumb {
        border: 0.15rem solid transparent; /* creates padding inside thumb */
        background-color: #d6d6d6;
        background-clip: content-box;
    }
}
.sidebar-scrollwindow-wrap {
    position: relative;
    display: flex;
    flex-direction: column;
    flex: 1 1 auto;
    min-height: 0;
    width: 100%;
    margin-top: 2.6rem;
    /* Bottom fade: adjust height to change its fade length. */
    &::after {
        content: "";
        position: absolute;
        left: 0;
        right: 0;
        bottom: 0;
        height: 2.5rem;
        z-index: 6;
        opacity: 0;
        pointer-events: none;
        transition: opacity 0.15s ease;
        background: linear-gradient(to top, #FEFCF7, transparent);
    }
    &.has-content-below::after {
        opacity: 1;
    }
}
/* Top fade is anchored to the sticky header's bottom; height controls fade length. */
.sidebar-scrollwindow .sidebar-section > .header::after {
    content: "";
    position: absolute;
    top: 100%;
    left: 0;
    right: 0;
    height: 2.5rem;
    box-sizing: border-box;
    border-top: var(--scroll-fade-header-border);
    z-index: 6;
    opacity: 0;
    pointer-events: none;
    transition: opacity 0.15s ease;
    background: linear-gradient(to bottom, #FEFCF7, transparent);
}
.sidebar-scrollwindow .sidebar-section > .header.has-scroll-fade::after {
    opacity: 1;
    z-index: 7;
}
.sidebar-scrollwindow .sidebar-section > .header.has-scroll-fade {
    border-bottom-color: transparent;
}
.sidebar-scrollwindow .sidebar-section {
    position: relative;
    width: 100%;
}
.sidebar-scrollwindow .sidebar-section.margin-top:not(:first-child) {
    margin-top: 2.6rem;
}
.sidebar-scrollwindow .sidebar-section > .header {
    --scroll-fade-header-border: 1px dashed #eee;
    position: sticky;
    top: 0;
    z-index: 5;
    background-color: #FEFCF7;
}

.menuItem-list {
    display: flex;
    flex-direction: column;
    width: 100%;
    padding: 1rem;
    gap: 0.7rem;
    font-size: 0.9em;
    position: relative;
}
    .sidebar-scrollwindow .menuItem-list {
        padding-right: 0rem !important; 
    }
    /* Old inline tooltips are kept in DOM but hidden; we render a fixed overlay tooltip instead */
    .menuItem-list .tooltip {
        display: none;
    }
    .global-tooltip {
        position: fixed;
        z-index: 9999;
        pointer-events: none;

        font-weight: 300;
        font-size: 1.3rem;
        padding: 0.75rem 1rem;
        border-radius: 0.5rem;
        background-color: #5d5d5de3;
        color: white;

        width: max-content;
        max-width: 19.5rem;
        white-space: normal;
    }
    .conversation-dropdown {
        position: fixed;
        z-index: 10000;
        width: max-content;
        min-width: 14rem;

        background-color: #FFFEFA;
        border: 1px solid #ddd;
        border-radius: 0.5rem;
        box-shadow: 0 0 2rem rgba(0, 0, 0, 0.05);

        font-size: 1.3rem;
        display: flex;
        flex-direction: column;
    }
    .conversation-dropdown .dropdown-option {
        padding: 0.8rem 1rem;
        border-radius: 0.3rem;
        transition: background-color 0.2s;
        cursor: pointer;
    }
    .conversation-dropdown .dropdown-option:hover {
        background-color: #0000000a;
    }
    .conversation-dropdown .dropdown-option.danger {
        color: #de4040;
    }
        .menuItem-list a, .menuItem-list span.item {
            text-decoration: none;
            color: inherit;
            padding: 0.5rem 1rem;
            border-radius: 0.5rem;
            transition: background-color 0.2s;
            position: relative;
            transition: opacity 0.1s;
            width: 22.9rem; /* Set manually to prevent scrollbar gutter from changing width */
            cursor: pointer;
        }
        .menuItem-list a.disabled, .menuItem-list span.item.disabled {
            pointer-events: none;
            opacity: 0.6;
        }
        .menuItem-list a .fa-star {
            color: rgb(152, 132, 21);
            font-size: 1.2rem;
            float: right;
            transform: translateY(50%); /* Align star w/text */
            display: none;
            transition: color 0.2s;
        }
        .menuItem-list a .fa-star:hover {
            color: rgb(179, 158, 44);
            cursor: pointer;
        }
        .menuItem-list a.router-link-active {
            background-color: #00000016;
            font-weight: 500;
        }
        .menuItem-list a.router-link-active:hover .fa-star {
            display: block;
        }

        .menuItem-list a:not(.router-link-active):not(.selected):hover, .menuItem-list span.item:not(.disabled):hover, .menuItem-list a.selected {
            background-color: #0000000a;
        }
        /* .menuItem-list a.conversation-link {
            font-size: 0.9em;
        } */
            .menuItem-list a.conversation-link .options-label, .menuItem-list a.conversation-link:hover .gpt-label {
                display: none;
            }
            .menuItem-list a.conversation-link:hover .options-label, .menuItem-list a.conversation-link.selected .options-label {
                display: block;
            }
            .menuItem-list a.conversation-link.selected {
                pointer-events: none;
            }
            .menuItem-list a.conversation-link.dropdown-open {
                background-color: #0000000a;
            }
        .menuItem-list span > i, .menuItem-list div > i {
            width: 1.6rem;
            margin-right: 0.5rem;
            font-size: 0.8em;
            opacity: 0.6;
            transition: opacity 0.2s;
            transform: translateY(-0.05rem);
        }
        .menuItem-list a:not(.conversation-link):hover > span > i, .menuItem-list a:not(.conversation-link):hover > div > i, .menuItem-list .item:hover > span > i {
            opacity: 0.8;
        }
        .menuItem-list a:has(.conversation-title) > div {
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }
        .menuItem-list .conversation-title[contenteditable="plaintext-only"] {
            outline: none;
            cursor: text;
            pointer-events: auto;
        }
        .menuItem-list .conversation-title.rename-failed {
            color: #de4040;
        }
        /* .menuItem-list a:has(.conversation-title) > div:has(.conversation-title[contenteditable="plaintext-only"]) {
            outline: none;
        } */
        .menuItem-list a:has(.conversation-title[contenteditable="plaintext-only"])::after {
            content: "";
            position: absolute;
            left: 1rem;
            right: 1rem;
            bottom: 0.5rem;
            height: 0.5px;
            background: #b1abab;
            pointer-events: none;
        }
        .menuItem-list .options-label:has(~ .conversation-title[contenteditable="plaintext-only"]) {
            opacity: 0;
            pointer-events: none;
        }
        .menuItem-list a .gpt-label {
            visibility: visible;
            opacity: 0.6;
            font-size: 0.8em;
            float: right;
            transform: translateY(0.35rem);
        }
        .menuItem-list a .options-label {
            visibility: visible;
            font-size: 1em;
            float: right;
            pointer-events: auto;
            text-align: center;
        }        
        .menuItem-list a .options-label > i {
            transform: translateX(0.5rem);
        }
        .menuItem-list a .options-label:hover > i {
            opacity: 0.95;
        }
        .menuItem-list .load-more-conversations {
            opacity: 0.75;
            font-size: 0.8em;
            padding-left: 3.2rem;
            cursor: pointer;
        }
        .menuItem-list .load-more-conversations:hover {
            opacity: 1;
        }
    .sidebar .userinfoContainer {
        margin-top: auto;
        width: 100%;
        padding: 1rem;
        opacity: 0.5;
        font-size: 0.9em;
    }
        .sidebar .userinfoContainer > div {
            width: 100%;
            padding: 0.5rem 1rem;
            border-radius: 0.5rem;
            transition: background-color 0.2s;
            position: relative;
            opacity: 1;
        }
        .sidebar .userinfoContainer > div > span > i {
            width: 1.6rem;
            margin-right: 0.5rem;
            font-size: 0.8em;
            opacity: 0.6;
            transition: opacity 0.2s;
            transform: translateY(-0.05rem);
        }

.content
{
    width: 100%;
    min-height: 100dvh;
    border-left: 0rem;
    border-right: 0rem;
    transition: padding-left 0.4s ease-in-out, padding-right 0.4s ease-in-out;
}
@media screen and (min-width: 53.125rem) /* 850px or 85rem using 16 px conversion */
{
    .content
    {
        padding-left: 25rem;
    }
    .sidebar.hidden ~ .content {
        padding-left: 0;
    }
}
@media screen and (min-width: 90rem) /* 1440px or 90rem using 16 px conversion */
{
    .content
    {
        padding-right: 60rem;
    }
    .infobar.hidden ~ .content {
        padding-right: 0;
    }
}

.toggleSidebarButton {
    position: fixed;
    top: 7rem;
    left: 25rem;
    border-top: 1px solid #eee;
    border-right: 1px solid #eee;
    border-bottom: 1px solid #eee;
    border-top-right-radius: 0.5rem;
    border-bottom-right-radius: 0.5rem;
    padding: 0.5rem;
    cursor: pointer;
    font-size: 1.3rem;
    background-color: #FCFAF4;
    transition: left 0.4s ease-in-out, background-color 0.2s;
}
.toggleSidebarButton:hover {
    background-color: #f3f2ee;
}
.sidebar.hidden ~ .toggleSidebarButton {
    left: 0rem;
}

.infobar {
    position: fixed;
    top: 0;
    bottom: 0;
    right: 0;
    width: 60rem;
    max-width: 100%;

    background-color: #FAF9F3; /* FEFCF7 */
    border-left: 1px solid #eee;
    font-size: 1.5rem;
    
    font-family: "Source Sans", sans-serif;
    font-weight: 300;

    display: flex;
    flex-direction: column;
    color: rgb(49, 51, 63);
    transition: transform 0.4s ease-in-out;
    z-index: 1;
}
.infobar.hidden {
    transform: translateX(100%);
}
    .infobar .header {
        font-size: 2rem;
        padding: 1.15rem 2rem;
        border-bottom: 0.1rem dashed #e2e2e2;
        font-weight: 300;
        font-family: 'Roboto', sans-serif;
    }
    .infobar .header i {
        float: right;
        cursor: pointer;
        font-size: 2.2rem;
        opacity: 0.7;
        transition: opacity 0.2s;
        transform: translateY(0.6rem);
    }
    .infobar .header i:hover {
        opacity: 1.0;
    }
    /* Style markdown content rendered by marked() in infobar */
    .infobar-markdown {
        padding-top: 1.5rem;
        padding-bottom: 1.2rem;
        padding-left: 2rem;
        padding-right: 2rem;
        overflow-y: auto;
        height: 100%;
        color: #575757;
        scrollbar-gutter: stable;
    }
    :deep(.infobar-markdown h1), :deep(.infobar-markdown h2), :deep(.infobar-markdown h3), :deep(.infobar-markdown h4), :deep(.infobar-markdown h5), :deep(.infobar-markdown h6) {
        margin-top: 2rem;
        padding-bottom: 2rem;
        margin-bottom: 0;
    }
    :deep(.infobar-markdown h1) {
        padding-top: 1.5rem;
        font-size: 2.6rem;
        padding-bottom: 2.5rem;
        border-top: 0.1rem solid #e2e2e2;
        letter-spacing: .1rem;
        font-family: 'Roboto', sans-serif;
        color: #31333f;
    }
    :deep(.infobar-markdown h2) {
        margin-top: 2.5rem;
        font-size: 2.2rem;
        font-weight: 600;
    }
    :deep(.infobar-markdown h3) {
        font-size: 1.8rem;
        font-weight: 500;
        letter-spacing: .05rem;
    }
    :deep(.infobar-markdown li) {
        margin-bottom: 0.5rem;
    }
    :deep(.infobar-markdown li > *) {
        display: inline;
    }
    :deep(.infobar-markdown p) {
        margin-bottom: 1.5rem;
    }
    :deep(.infobar-markdown em) {
        color: #666666;
    }
    :deep(.infobar-markdown code, blockquote) {
        background-color: #333333;
        margin: 0;
    }
    :deep(.infobar-markdown  blockquote) {
        border-left-color: #bbbbbb;
        color: #666666;
    }
    :deep(.infobar-markdown blockquote p:last-child) {
        margin-bottom: 0;
    }
    /* Collapsing sections after each h1 */
    :deep(.infobar-markdown h1) {
        cursor: pointer;
    }
    :deep(.infobar-markdown div.collapsible-section) {
        overflow: hidden;
        height: 5rem;
        transition: height 0.5s cubic-bezier(0.4, 0, 0.2, 1), opacity 0.2s ease;
    }
    :deep(.infobar-markdown h1 + div.collapsible-section:not(.expanded)) {
        /* Fade out bottom using a gradient mask */
        -webkit-mask-image: linear-gradient(to bottom, black 0%, transparent 100%);
        mask-image: linear-gradient(to bottom, black 0%, transparent 100%);
        opacity: 0.6;
        cursor: pointer;
        user-select: none;
    }
    :deep(.infobar-markdown h1 + div.collapsible-section:not(.expanded):hover), :deep(.infobar-markdown h1:hover + div.collapsible-section) {
        opacity: 1;
    }
    :deep(.infobar-markdown h1 + div.collapsible-section > p) {
        max-height: 100%;
    }
    :deep(.infobar-markdown h1 + div.collapsible-section > p.clamped) {
        overflow: hidden;
        text-overflow: ellipsis;
        word-wrap: break-word;
        display: -webkit-box;
        line-clamp: 2; /* Standard property for compatibility */
        -webkit-line-clamp: 2; /* Limit to 2 lines */
        -webkit-box-orient: vertical;
    }
    :deep(.infobar-markdown .collapse-section-button) {
        margin-top: 0.5rem;
        font-size: 1.2rem;
        font-weight: 500;
        color: #9c9c9c;
        text-align: center;
        cursor: pointer;
        user-select: none;
        transition: color 0.2s;
    }    
    :deep(.infobar-markdown .collapse-section-button:hover) {
        color: #333333;
    }
    :deep(.infobar-markdown .collapse-section-button > i) {
        margin: 0 0.5rem;
        font-size: 0.8em;
    }



@media (prefers-color-scheme: dark) {
    .sidebar-scrollwindow-wrap::after {
        background: linear-gradient(to top, #252629, transparent);
    }
    .sidebar-scrollwindow .sidebar-section > .header::after {
        background: linear-gradient(to bottom, #252629, transparent);
    }
    .sidebar-scrollwindow {
        scrollbar-color: #555555 transparent;
        &::-webkit-scrollbar-thumb {
            background-color: #555555;
        }
    }
    .sidebar, .infobar {
        color: #eee;
    }
    .sidebar {
        background-color: #252629;
        border-right: 1px solid rgba(255,255,255,0.08);
    }
    .infobar {
        background-color: #2b2c2e;
        border-left: 1px solid rgba(255,255,255,0.08);
    }
    .sidebar .header, .sidebar .no-header {
        border-bottom: 1px dashed rgba(255,255,255,0.08);
        background-color: inherit;
    }
    .sidebar-scrollwindow .sidebar-section > .header {
        --scroll-fade-header-border: 1px dashed rgba(255,255,255,0.08);
    }
        .menuItem-list a.router-link-active {
            background-color: #7d7d7d25;
        }
        .menuItem-list a:not(.router-link-active):not(.selected):hover {
            background-color: #7d7d7d0c;
        }
        .menuItem-list a.selected {
            background-color: #00000032;
            outline: 0.1rem solid #00000000;
        }
        .menuItem-list a.conversation-link.dropdown-open {
            background-color: #7d7d7d0c;
        }
    .toggleSidebarButton {
        background-color: #2c2c2f;
        border-color: rgba(255,255,255,0.08);
        color: #eee;
    }
    .toggleSidebarButton:hover {
        background-color: #3a3a3f;
    }
    .infobar-markdown {
        color: #dedede;
    }
    .infobar .header {
        border-bottom: 0.1rem dashed #525252;
    }
    :deep(.infobar-markdown h1), :deep(.infobar-markdown h2), :deep(.infobar-markdown h3), :deep(.infobar-markdown h4), :deep(.infobar-markdown h5), :deep(.infobar-markdown h6) {
        color: #eee;
        border-top-color: #525252;
    }
    :deep(.infobar-markdown  blockquote), :deep(.infobar-markdown em) {
        color: #bbbbbb;
        border-left-color: #525252;
    }
    
    :deep(.infobar-markdown .collapse-section-button) {
        color: #555555;
    }
    :deep(.infobar-markdown .collapse-section-button:hover) {
        color: #bbbbbb;
    }

    .conversation-dropdown {
        background-color: #222326;
        border: 1px solid rgba(255,255,255,0.08);
    }
    .conversation-dropdown .dropdown-option:hover {
        background-color: #7d7d7d0c;
    }

    .sidebar-scrollwindow .sidebar-section > .header {
        background-color: #252629;
    }

    .menuItem-list a:not(.router-link-active):not(.selected):hover, .menuItem-list span.item:not(.disabled):hover, .menuItem-list a.selected {
        background-color: #00000015;
    }
}
/* main
{
    /* Add padding for header 
    padding-top: 6rem;
} */
</style>
