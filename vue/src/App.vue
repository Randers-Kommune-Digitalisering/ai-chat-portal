<script setup>
import { ref } from 'vue';

const headerComponent = ref(null)
const currentComponent = ref(null)

</script>

<template>

    <div class="sidebar">
        <header ref="headerComponent" />
    </div>
    <div class="content">
        <router-view ref="currentComponent"></router-view>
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

    background-color: var(--randers-color-dark);
}
.content
{
    width: calc(100% - 25rem);
    min-height: 100dvh;
    border-left: 0rem;
    border-right: 0rem;
    margin-left: 25rem;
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