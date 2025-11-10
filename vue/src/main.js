import './assets/main.css'

import { createApp } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'

import App from './App.vue'

import gpts from './gpts.json'

// Import af views til routing

import Portal from './views/Portal.vue'

// Opsætning af URL routing

const router = createRouter({
    history: createWebHistory(),
    routes: [
        {
            path: '/', 
            redirect: '/portal/randers-gpt'
        },
        {
            path: '/portal/:gpt', 
            name: "GPTPortal",
            component: Portal,
            props: true
        }
    ]
})


// Allowed GPTs loaded from gpts.json
const allowedGpts = gpts.map(gpt => gpt.uid);

router.beforeEach((to, from, next) => {
    if (to.name === 'GPTPortal') {
        const gpt = to.params.gpt
        if (!allowedGpts.includes(gpt)) {
            next({ path: '/' })
        } else {
            next()
        }
    } else {
        next()
    }
})

createApp(App)
.use(router)
.mount('#app')
