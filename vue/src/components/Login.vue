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
</script>

<template>
  <div class="login-container">
    <h2>Login Test</h2>
    <p v-if="!userInfo">Please log in to access the dashboard.</p>
    <div v-else>
        Name: {{ userInfo.name }}<br/>
        Email: {{ userInfo.email }}
    </div>
  </div>
</template>

<style scope>
.login-container {
  max-width: 400px;
  margin: 1rem auto;
  padding: 1rem;
  text-align: center;
}
</style>