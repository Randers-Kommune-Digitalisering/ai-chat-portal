<script setup>
    import { ref, onMounted } from 'vue'
    import { fetchUserInfo } from '@/services/keycloakService'

    defineProps(
        {
            displayUsername: {
                type: Boolean,
                default: false
            }
        }
    )

    const userInfo = ref(null)
    let userInfoPromise = null

    const first_and_last_name = (fullName) => {
        if (!fullName) return ''
        const names = fullName.trim().split(' ')
        if (names.length === 1) return names[0]
        return `${names[0]} ${names[names.length - 1]}`
    }

    async function getUserInfo() {
        if (userInfo.value)
            return userInfo.value

        if (!userInfoPromise) {
            userInfoPromise = fetchUserInfo()
                .then(info => {
                    userInfo.value = info
                    console.debug('User Info retrieved', info)
                    return info
                })
                .catch(error => {
                    console.error('Error fetching user info:', error)
                    userInfoPromise = null
                    throw error
                })
        }

        return userInfoPromise
    }

    onMounted(() => {
        void getUserInfo()
    })
    defineExpose({
        getUserInfo, first_and_last_name
    })
</script>

<template>
    <template v-if="displayUsername">
        <template v-if="!userInfo">
            Gæst
        </template>
        <template v-else>
            {{ first_and_last_name(userInfo.name) }}
        </template>
    </template>
</template>
