<script setup>
    const props = defineProps({
        title: {
            type: String,
            default: '',
            required: true
        },
        href: {
            type: String,
            default: '',
            required: true
        }
    })

    const emit = defineEmits(['cancel'])

    function onContinueClick() {
        window.open(props.href, '_blank', 'noopener,noreferrer')
        emit('cancel')
    }

</script>

<template>
    <div class="link-window">
        <div class="link-dialog" @click.stop>


            <h1><i class="fa-solid fa-arrow-up-right-from-square"></i> Du forlader nu Randers AI</h1>
                
            <div class="link-subtext">Du vil blive sendt videre til <span style="font-weight: 400">{{ props.title }}</span>:</div>

            <code class="url">
                {{ props.href.split('?')[0] }}
            </code>

            <div class="link-actions">

                <button class="cancel-button" @click="emit('cancel')">
                    Anuller
                </button>

                <button class="continue-button" @click="onContinueClick">
                    Fortsæt
                </button>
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
    

    .link-window {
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
    .link-dialog {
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
    .link-dialog h1 {
        font-size: 2.2rem;
        font-weight: 400;
        margin-top: 1rem;
        margin-bottom: 2rem;
    }
    h1 i {
        margin-right: 0.8rem;
        font-size: 1.5rem;
        color: var(--color-text-faded);
    }
    .link-subtext {
        color: var(--color-text-faded);
    }

    
    .link-actions {
        display: flex;
        justify-content: flex-end;
        align-items: center;
        gap: 1rem;
        margin-top: 1rem;
    }
    .continue-button, .cancel-button {
        border: none;
        border-radius: 0.4rem;
        font-size: 0.9rem;
        cursor: pointer;
        transition: background-color 0.2s ease, color 0.2s ease;
        color: var(--color-button-text);
    }

    .continue-button {
        background-color: var(--color-button-green);
        border: 0.05rem solid var(--color-button-green-border);

    }
    .continue-button:hover {
        background-color: var(--color-button-green-hover);
        border: 0.05rem solid var(--color-button-green-border-hover);
        color: var(--color-button-text-hover);
    }

    .cancel-button {
        background-color: var(--color-button-red);
        border: 0.05rem solid var(--color-button-red-border);
    }
    .cancel-button:hover {
        background-color: var(--color-button-red-hover);
        border: 0.05rem solid var(--color-button-red-border-hover);
        color: var(--color-button-text-hover);
    }

    code {
        display: block;
        margin-top: 2rem;
        margin-bottom: 2rem;
        padding: 1rem;
        background-color: var(--color-code-background);
        border: 0.05rem solid var(--color-code-border);
        border-radius: 0.6rem;
        overflow: auto;
    }
</style>