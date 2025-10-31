<script setup>

    import { ref, computed, onMounted } from 'vue'
    import { useCookies } from 'vue3-cookies'

    import RandersLogo from '@/components/Randers-logo.vue'

    const { cookies } = useCookies()
    const currentGPT = ref(null)
    const sidebarVisible = ref(true)

    const assistants = ref([
        {
            uid: 'randers-gpt',
            name: 'Randers-GPT',
            tooltip: 'Få hjælp til generelle forespørgsler og spørgsmål med Randers-GPT. Assistenten har adgang til at søge på internettet.',
            route: '/portal/randers-gpt3',
            isFavorite: false
        },
        {
            uid: 'broen-gpt',
            name: 'Broen-GPT',
            tooltip: 'Find information fra Broen, og få svar på dine spørgsmål med Broen-GPT. Har adgang til Randers Kommune\'s intranet, Broen.',
            route: '/portal/broen-gpt',
            isFavorite: false
        },
        {
            uid: 'indkob-gpt',
            name: 'Indkøbsregler-GPT',
            tooltip: 'Få svar på dine spørgsmål omkring indkøb i Randers Kommune med Indkøbsregler-GPT.',
            route: '/portal/indkob-gpt',
            isFavorite: false
        },
        {
            uid: 'fremtidens-randers',
            name: 'Fremtidens-GPT',
            tooltip: 'Få svar på dine spørgsmål omkring forandringsprojektet `Fremtidens Randers` med Fremtidens-GPT.',
            route: '/portal/fremtidens-randers',
            isFavorite: false
        }
    ])

    const favoriteAssistants = computed(() => assistants.value.filter(a => a.isFavorite))
    const nonFavoriteAssistants = computed(() => assistants.value.filter(a => !a.isFavorite))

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
                a.isFavorite = !a.isFavorite;
            }
        })
        saveFavoritesToCookies()
    }

    onMounted(() => {
        loadFavoritesFromCookies()
    })
</script>
<template>

    <div :class="['sidebar', { 'hidden': !sidebarVisible }]" >

        <div class="logo">
            <RandersLogo width="200" height="30" />
        </div>
        
        <template v-if="favoriteAssistants.length > 0">
            <div class="header margin-top">Favoritter</div>
            <div class="gpt-list favorites">
                <router-link v-for="assistant in favoriteAssistants" :key="assistant.name" :to="assistant.route">
                    <span>{{ assistant.name }}</span>
                    <i class="fa-solid fa-star" @click="toggleFavorite(assistant)"></i>
                    <div class="tooltip">{{ assistant.tooltip }}</div>
                </router-link>
            </div>
        </template>

        <template v-if="nonFavoriteAssistants.length > 0">
            <div :class="['header', 'margin-top']">{{ favoriteAssistants.length > 0 ? 'Flere ' : '' }}Assistenter</div>
            <div class="gpt-list">
                <router-link v-for="assistant in nonFavoriteAssistants" :key="assistant.name" :to="assistant.route">
                    <span>{{ assistant.name }}</span>
                    <i class="fa-regular fa-star" @click="toggleFavorite(assistant)"></i>
                    <div class="tooltip">{{ assistant.tooltip }}</div>
                </router-link>
            </div>
        </template>
    
    </div>

    <div class="content">
        <router-view ref="currentGPT"></router-view>
    </div>

    <div class="toggleSidebarButton" @click="sidebarVisible = !sidebarVisible">
        <i :class="['fa-solid', sidebarVisible ? 'fa-chevron-left' : 'fa-chevron-right']"></i>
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

    background-color: #FEFCF7;
    border-right: 1px solid #eee;

    display: flex;
    flex-direction: column;
    align-items: center;
    padding-top: 1.2rem;
    color: rgb(49, 51, 63);
    transition: transform 0.4s ease-in-out;
    z-index: 1;
}
.sidebar.hidden {
    transform: translateX(-100%);
}
    .sidebar .header {
        font-size: 1rem;
        font-weight: 600;
        width: 100%;
        padding: 0.5rem 2rem;
        text-transform: uppercase;
        border-bottom: 1px dashed #eee;
    }
    .sidebar .header.margin-top {
        margin-top: 2.6rem;
    }
    .gpt-list {
        display: flex;
        flex-direction: column;
        width: 100%;
        padding: 1rem;
        gap: 1rem;
    }
        .gpt-list a {
            text-decoration: none;
            color: inherit;
            padding: 0.5rem 1rem;
            border-radius: 0.5rem;
            transition: background-color 0.2s;
            position: relative;
        }
        .gpt-list a .fa-star {
            color: rgb(152, 132, 21);
            font-size: 1.2rem;
            float: right;
            transform: translateY(50%); /* Align star w/text */
            display: none;
            transition: color 0.2s;
        }
        .gpt-list a .fa-star:hover {
            color: rgb(187, 163, 27);
            cursor: pointer;
        }
        .gpt-list a.router-link-active {
            background-color: #00000016;
            font-weight: 500;
        }
        .gpt-list a.router-link-active:hover .fa-star {
            display: block;
        }
        .gpt-list a:not(.router-link-active):hover {
            background-color: #0000000a;
        }
        .gpt-list .tooltip {
            visibility: hidden;
            font-weight: 300;
            font-size: 1.3rem;
            padding: 0.75rem 1rem;
            border-radius: 0.5rem;
            background-color: #5d5d5de3;
            color: white;

            position: absolute;
            left: calc(100% + 2rem);
            top: 0;
            pointer-events: none;
            z-index: 2;
            width: max-content;
            max-width: 19.5rem;
        }
        .gpt-list a:hover .tooltip {
            visibility: visible;
            opacity: 1;
            transition-delay: 0.5s;
        }
.content
{
    width: 100%;
    min-height: 100dvh;
    border-left: 0rem;
    border-right: 0rem;
    padding-left: 25rem;
    transition: padding-left 0.4s ease-in-out;
}
.sidebar.hidden + .content {
    padding-left: 0;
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

@media (prefers-color-scheme: dark) {
    .sidebar {
        background-color: #252629;
        border-right: 1px solid rgba(255,255,255,0.08);
        color: #eee;
    }
    .sidebar .header {
        border-bottom: 1px dashed rgba(255,255,255,0.08);
    }
        .gpt-list a.router-link-active {
            background-color: #7d7d7d25;
        }
        .gpt-list a:not(.router-link-active):hover {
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
}

main
{
    /* Add padding for header */
    padding-top: 6rem;
}
/* Tablet or desktop */
@media screen and (min-width: 53.125rem) /* 850px or 85rem using 16 px conversion */
{
    /* .content
    {
    } */
}
@media screen and (min-width: 80rem)
{
    /* main
    {
    } */
}
</style>
