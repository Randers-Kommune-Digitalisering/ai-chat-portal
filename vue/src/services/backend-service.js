export async function fetchConversations() {
    try {
        const res = await fetch('/api/conversations', {
            method: 'GET',
            credentials: 'include',
            headers: { 'Accept': 'application/json' }
        })
        if (!res.ok) {
            const text = await res.text().catch(() => '')
            throw new Error(`Failed to fetch conversations (${res.status}): ${text || res.statusText}`)
        }
        const data = await res.json()
        return data.conversations || []
    } catch (err) {
        console.error('Error fetching conversations:', err)
        return []
    }
}

export async function disableConversation(conversationId) {
    try {
        const res = await fetch(`/api/conversations/${conversationId}`, {
            method: 'DELETE',
            credentials: 'include',
            headers: { 'Accept': 'application/json' }
        })
        if (!res.ok) {
            const text = await res.text().catch(() => '')
            throw new Error(`Failed to disable conversation (${res.status}): ${text || res.statusText}`)
        }
        return true
    } catch (err) {
        console.error('Error disabling conversation:', err)
        return false
    }
}

export async function renameConversation(conversationId, title) {
    try {
        const res = await fetch(`/api/conversations/${conversationId}`, {
            method: 'PATCH',
            credentials: 'include',
            headers: { 'Accept': 'application/json', 'Content-Type': 'application/json' },
            body: JSON.stringify({ title })
        })
        if (!res.ok) {
            const text = await res.text().catch(() => '')
            throw new Error(`Failed to rename conversation (${res.status}): ${text || res.statusText}`)
        }
        return true
    } catch (err) {
        console.error('Error renaming conversation:', err)
        return false
    }
}

export async function fetchConversationLoadPermit(conversationId) {
    try {
        const res = await fetch(`/api/conversations/${conversationId}/load-permit`, {
            method: 'POST',
            credentials: 'include',
            headers: { 'Accept': 'application/json' },
        })
        if (!res.ok) {
            const text = await res.text().catch(() => '')
            throw new Error(`Failed to fetch conversation permit (${res.status}): ${text || res.statusText}`)
        }
        const data = await res.json()
        if (!data?.permit) {
            throw new Error('Permit missing in response')
        }
        return data.permit
    } catch (err) {
        console.error('Error fetching conversation load permit:', err)
        return null
    }
}
