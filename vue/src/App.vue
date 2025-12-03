<script setup>


    import { ref, computed, onMounted } from 'vue'
    import { useCookies } from 'vue3-cookies'
    import RandersLogo from '@/components/Randers-logo.vue'
    import gpts from './gpts.json'

    const { cookies } = useCookies()
    const currentGPT = ref(null)
    const sidebarVisible = ref(true)
    const infobarVisible = ref(false)

    // Assistants loaded from gpts.json
    const assistants = ref(gpts.map(gpt => ({ ...gpt })));

    const stickyAssistants = computed(() => assistants.value.filter(a => a.isSticky))
    const favoriteAssistants = computed(() => assistants.value.filter(a => a.isFavorite && !a.isSticky))
    const nonFavoriteAssistants = computed(() => assistants.value.filter(a => !a.isFavorite && !a.isSticky))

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
        if (window.innerWidth < 850) 
            sidebarVisible.value = false
        
        window.addEventListener('resize', () => {
            sidebarVisible.value = window.innerWidth >= 850
        })
    })
</script>
<template>

    <div :class="['sidebar', { 'hidden': !sidebarVisible }]" >

        <div class="logo">
            <RandersLogo />
            <span>Randers AI</span>
        </div>

        <template v-if="stickyAssistants.length > 0">
            <div class="no-header"></div>
            <div class="menuItem-list stickies">
                <router-link v-for="assistant in stickyAssistants" :key="assistant.name" :to="assistant.route">
                    <span>{{ assistant.name }}</span>
                    <div class="tooltip">{{ assistant.tooltip }}</div>
                </router-link>
            </div>
        </template>

        <template v-if="favoriteAssistants.length > 0">
            <div class="header margin-top">Favoritter</div>
            <div class="menuItem-list favorites">
                <router-link v-for="assistant in favoriteAssistants" :key="assistant.name" :to="assistant.route">
                    <span>{{ assistant.name }}</span>
                    <i class="fa-solid fa-star" @click="toggleFavorite(assistant)"></i>
                    <div class="tooltip">{{ assistant.tooltip }}</div>
                </router-link>
            </div>
        </template>

        <template v-if="nonFavoriteAssistants.length > 0">
            <div :class="['header', 'margin-top']">{{ favoriteAssistants.length > 0 ? 'Flere ' : '' }}Assistenter</div>
            <div class="menuItem-list">
                <router-link v-for="assistant in nonFavoriteAssistants" :key="assistant.name" :to="assistant.route">
                    <span><i class="fa-solid fa-robot"></i> {{ assistant.name }}</span>
                    <i class="fa-regular fa-star" @click="toggleFavorite(assistant)"></i>
                    <div class="tooltip">{{ assistant.tooltip }}</div>
                </router-link>
            </div>
        </template>

        <div class="header margin-top">Kom godt i gang</div>
        <div class="menuItem-list">
            <a href="#" @click="infobarVisible = !infobarVisible" :class="{'selected': infobarVisible}">
                <span><i class="fa-solid fa-list"></i> Guide til prompting</span>
            </a>
            <a href="#" >
                <span><i class="fa-solid fa-book"></i> Retningslinjer for brug</span>
            </a>
        </div>
    
    </div><!-- /sidebar -->
    
    <div :class="['infobar', { 'hidden': !infobarVisible }]" >
        Test af infobar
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
    .sidebar .no-header {
        margin-top: 0.6rem;
        width: 100%;
        border-bottom: 1px dashed #eee;
    }
    .sidebar .header {
        font-size: 1.1rem;
        font-weight: 600;
        width: 100%;
        padding: 0.5rem 2rem;
        text-transform: uppercase;
        border-bottom: 1px dashed #eee;
        opacity: 0.9;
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
    .menuItem-list {
        display: flex;
        flex-direction: column;
        width: 100%;
        padding: 1rem;
        gap: 1rem;
    }
        .menuItem-list a {
            text-decoration: none;
            color: inherit;
            padding: 0.5rem 1rem;
            border-radius: 0.5rem;
            transition: background-color 0.2s;
            position: relative;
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
            color: rgb(187, 163, 27);
            cursor: pointer;
        }
        .menuItem-list a.router-link-active {
            background-color: #00000016;
            font-weight: 500;
        }
        .menuItem-list a.router-link-active:hover .fa-star {
            display: block;
        }
        .menuItem-list a:not(.router-link-active):not(.selected):hover {
            background-color: #0000000a;
        }
        .menuItem-list a.selected {
            background-color: #0000000a;
        }
        .menuItem-list a > span > i {
            margin-right: 0.5rem;
            font-size: 0.8em;
            opacity: 0.6;
            transition: opacity 0.2s;
            transform: translateY(-0.05rem);
        }
        .menuItem-list a:hover > span > i {
            opacity: 0.8;
        }
        .menuItem-list .tooltip {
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
        .menuItem-list a:hover .tooltip {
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
    transition: padding-left 0.4s ease-in-out, padding-right 0.4s ease-in-out;
}
@media screen and (min-width: 53.125rem) /* 850px or 85rem using 16 px conversion */
{
    .content
    {
        padding-left: 25rem;
        padding-right: 50rem;
    }
    .sidebar.hidden ~ .content {
        padding-left: 0;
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
    width: 50rem;
    max-width: 100%;

    background-color: #FAF9F3; /* FEFCF7 */
    border-left: 1px solid #eee;

    display: flex;
    flex-direction: column;
    align-items: center;
    padding-top: 1.2rem;
    color: rgb(49, 51, 63);
    transition: transform 0.4s ease-in-out;
    z-index: 1;
}
.infobar.hidden {
    transform: translateX(100%);
}


@media (prefers-color-scheme: dark) {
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
    .toggleSidebarButton {
        background-color: #2c2c2f;
        border-color: rgba(255,255,255,0.08);
        color: #eee;
    }
    .toggleSidebarButton:hover {
        background-color: #3a3a3f;
    }
}
/* main
{
    /* Add padding for header 
    padding-top: 6rem;
} */
</style>
