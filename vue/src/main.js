import './assets/main.css'

import { createApp } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'

import App from './App.vue'

// Import af views til routing

import Portal from './views/Portal.vue'

// Opsætning af URL routing

const router = createRouter({
    history: createWebHistory(),
    routes: [
        {
            path: '/', 
            redirect: '/portal/randers-gpt2'
        },
        {
            path: '/portal/:gpt', 
            name: "GPTPortal",
            component: Portal,
            props: true
        }
    ]
})

createApp(App)
.use(router)
.mount('#app')
