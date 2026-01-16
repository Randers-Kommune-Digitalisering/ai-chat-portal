<script setup>
    import { ref, onMounted, defineExpose } from 'vue'
    import { marked } from 'marked'
    import { useCookies } from 'vue3-cookies'
    import welcomeContent from '@/assets/welcome.md?raw'

    const isShowingWindow = ref(true)
    const dontShowAgain = ref(false)
    const { cookies } = useCookies()

    const cookieName = 'rk_aichat_hide_welcomescreen'
    const cookieValue = 'v1.0.0'  // Update this value to force showing the welcome screen again in future versions


    const closeWindow = (ignoreSelection = false) => {
        if (!ignoreSelection && dontShowAgain.value)
            cookies.set(cookieName, cookieValue, -1)  // No expiration, effectively permanent for the current version
        else if (!ignoreSelection)
            cookies.remove(cookieName)
        
        isShowingWindow.value = false
    }

    const showWindow = () => {       
        isShowingWindow.value = true
        dontShowAgain.value = false
    }

    defineExpose({
        showWindow
    })

    onMounted(() => {
        const cookie = cookies.get(cookieName)
        if (cookie === cookieValue)
            isShowingWindow.value = false
    })
</script>

<template>
    <div class="welcome-window" v-if="isShowingWindow">
        <div class="welcome-dialog" @click.stop>
            <div class="welcome-content" v-html="marked(welcomeContent)"></div>

            <div class="welcome-actions">
                <label :class="['dontShowAgain', { 'is-checked': dontShowAgain }]" for="dontShowAgain">
                    <input type="checkbox" id="dontShowAgain" name="dontShowAgain" v-model="dontShowAgain" />
                    <span>Vis ikke igen</span>
                </label>

                <button @click="closeWindow(ignoreSelection=false)" class="confirm-button">Bekræft og fortsæt</button>
            </div>
        </div>
    </div>
</template>

<style scoped>
* {
    --color-text-primary: #31333f;
    --color-text-faded: #484848;
    --color-background-primary: #FFFEFA;
    --color-toolbar-background: #FCFAF4;
    --color-toolbar-border: #eee;
    --color-code-background: #f2f2f280;
    --color-code-border: #444;
    --box-shadow-input: 0 0 0.5rem rgba(0, 0, 0, 0.2);
    --color-button-text: #31333f;
    --color-button-text-hover: #6a6a6a;
    --color-button-green: #9ec39e;
    --color-button-green-hover: #b7d8b7;
    --color-button-green-border: #86a086;
    --color-button-green-border-hover: #a4c4a4;
}
@media (prefers-color-scheme: dark) {
  * {
    --color-text-primary: #efefef;
    --color-text-faded: #bbbbbb;
    --color-background-primary: #222326;
    --color-toolbar-background: #27292b;
    --color-toolbar-border: rgba(255, 255, 255, 0.1);
    --color-code-background: #1f1f1f80;
    --color-code-border: #444;
    --color-button-text: #e3e3e3;
    --color-button-text-hover: #ffffff;
    --color-button-green: #3f5a3f;
    --color-button-green-hover: #4a6a4a;
    --color-button-green-border: #647764;
    --color-button-green-border-hover: #7f8f7f;
  }
}
.welcome-window {
    display: flex;
    justify-content: center;
    align-items: center;
    width: 100%;
    height: 100vh;
    position: fixed;
    left: 0;
    right: 0;
    top: 0;
    bottom: 0;
    background-color: rgba(0, 0, 0, 0.35);
    z-index: 13;
}
.welcome-dialog {
    width: 100%;
    max-width: 56rem;

    font-size: 1.4rem;
    color: var(--color-text-primary);
    background-color: var(--color-background-primary);
    border: 0.1rem solid var(--color-toolbar-border);
    border-radius: 0.6rem;
    box-shadow: var(--box-shadow-input);

    padding: 2rem 2.5rem;
    max-height: calc(100dvh - 2rem);
    overflow: hidden;
}

.welcome-content {
    max-height: calc(100dvh - 8.5rem);
    overflow-y: auto;
}

/* Markdown typography inside the modal */
.welcome-content :deep(h1) {
    font-size: 2.2rem;
    font-weight: 400;
    margin-top: 1rem;
    margin-bottom: 2rem;
}
.welcome-content :deep(p),
.welcome-content :deep(li) {
    color: var(--color-text-faded);
    margin-bottom: 1.2rem;
}
.welcome-content :deep(code) {
    background-color: var(--color-code-background);
    border: 0.05rem solid var(--color-code-border);
    border-radius: 0.6rem;
    padding: 0.1rem 0.3rem;
}

.welcome-actions {
    display: flex;
    justify-content: flex-end;
    align-items: center;
    gap: 1rem;
    margin-top: 1rem;
}
.confirm-button {
    border: none;
    border-radius: 0.4rem;
    font-size: 0.9rem;
    cursor: pointer;
    transition: background-color 0.2s ease, color 0.2s ease;
    color: var(--color-button-text);

    background-color: var(--color-button-green);
    border: 0.05rem solid var(--color-button-green-border);
}

.confirm-button:hover {
    background-color: var(--color-button-green-hover);
    border: 0.05rem solid var(--color-button-green-border-hover);
    color: var(--color-button-text-hover);
}

.dontShowAgain {
    display: flex;
    align-items: center;
    gap: 0.6rem;
    margin-left: auto;
    margin-right: 1rem;
    font-size: 1.2rem;
    color: var(--color-text-primary);
    user-select: none;
}

.dontShowAgain input[type="checkbox"] {
    width: 1.15rem;
    height: 1.15rem;
    margin: 0;
    accent-color: var(--color-button-green-border-hover);
}

/* .dontShowAgain.is-checked span {
    color: var(--color-options-text-selected);
} */
</style>