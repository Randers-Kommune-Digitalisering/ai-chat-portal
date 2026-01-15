<script setup>
    import { ref, watch } from 'vue';
    const loading = ref(true)

    const props = defineProps({
        gpt: {
            type: String,
            default: 'randers-gpt'
        }
    })

    watch(() => props.gpt, () => {
        loading.value = true
    })

    const isExternalUser = ref(false)
    const hostname = ref('')
    if (typeof window !== 'undefined') {
        hostname.value = window.location.hostname
        console.log('Hostname:', hostname.value)
        if (hostname.value == 'ai-ekstern.data.randers.dk')
            isExternalUser.value = true
    }
</script>

<template>
    <div v-if="props.gpt" class="gpt-container">
        <iframe
            :src="`https://${props.gpt + (isExternalUser.value ? '-ekstern' : '')}.data.randers.dk/`"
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