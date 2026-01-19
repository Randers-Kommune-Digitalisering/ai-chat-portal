<script setup>
    import { ref } from 'vue'
    import { getUserInfo } from '../keycloakService'

    const userInfo = ref(null)

    getUserInfo().then(info => {
        userInfo.value = info;
        console.log('User Info:', userInfo.value);
    }).catch(error => {
        console.error('Error fetching user info:', error)
    })

    const first_and_last_name = (fullName) => {
        if (!fullName) return ''
        const names = fullName.trim().split(' ')
        if (names.length === 1) return names[0]
        return `${names[0]} ${names[names.length - 1]}`
    }
</script>

<template>
    <template v-if="!userInfo">
        Gæst
    </template>
    <template v-else>
        {{ first_and_last_name(userInfo.name) }}
    </template>
</template>
