import request from '/@/utils/request'

export interface ChatMessage {
    role: 'user' | 'assistant'
    content: string
}

export interface ChatRequest {
    message: string
    history?: ChatMessage[]
}

export interface ChatResponse {
    reply: string
}

export const chatAPI = {
    // 发送消息
    sendMessage: (data: ChatRequest) => {
        return request<ChatResponse>({
            url: '/flask/api/chat',
            method: 'post',
            data
        })
    }
}
