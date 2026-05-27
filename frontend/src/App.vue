<template>
  <!-- Top-level container to center the entire screen -->
  <!-- 화면 전체를 중앙 정렬하는 최상위 컨테이너 -->
  <div class="chat-container">
    <!-- Create the chatbot UI frame using Element Plus card component -->
    <!-- Element Plus의 카드 컴포넌트를 사용하여 챗봇 UI 틀 생성 -->
    <el-card class="chat-box">
      <!-- Card header area: Chatbot Title -->
      <!-- 카드 헤더 영역: 챗봇 타이틀 -->
      <template #header>
        <div class="card-header">
          <span>cn Qwen 2.5 Local AI Chat (History Enabled)</span>
        </div>
      </template>

      <!-- Message display area (ref specified for automatic scrolling) -->
      <!-- 대화 기록 출력 영역 (스크롤 자동 조절을 위해 ref 지정) -->
      <div class="message-list" ref="messageList">
        <!-- Iterate through messages array and dynamically render chat bubbles -->
        <!-- messages 배열을 순회하며 대화 말풍선을 동적으로 렌더링 -->
        <div v-for="(msg, index) in messages" :key="index" :class="['message-item', msg.role]">
          <div class="message-bubble">{{ msg.content }}</div>
        </div>
      </div>

      <!-- User text input and send area -->
      <!-- 사용자 텍스트 입력 및 전송 영역 -->
      <div class="input-area">
        <!-- Element Plus input, Enter key action, and disable during loading -->
        <!-- Element Plus 입력창, 엔터키 동작 및 로딩 중 비활성화 처리 -->
        <el-input v-model="userInput" placeholder="Enter your question... / 질문을 입력하세요..." @keyup.enter="sendMessage"
          :disabled="isLoading">
          <!-- Send button attached to the right side of the input -->
          <!-- 입력창 우측에 붙는 전송 버튼 -->
          <template #append>
            <el-button @click="sendMessage" :loading="isLoading" type="primary">Send / 전송</el-button>
          </template>
        </el-input>
      </div>
    </el-card>
  </div>
</template>

<script setup>
// Import necessary hooks and reactive functions from Vue 3 Composition API
// Vue 3 Composition API에서 필요한 훅과 반응형 함수 임포트
import { ref, nextTick, onMounted } from 'vue';

// Declare reactive variables to manage screen state
// 화면의 상태를 관리하는 반응형 변수(Reactive Variables) 선엉
const userInput = ref('') // Text currently being typed by the user / 사용자가 입력 중인 텍스트
const messages = ref([]) // List of conversations to be displayed (Array) / 화면에 표시될 대화 목록 (배열)
const isLoading = ref(false) // AI response waiting state (Controls button loading UI) / UI 응답 대기 상태 (버튼 로딩 UI 제어)
const messageList = ref(null) // DOM element reference for screen scroll control / 화면 스크롤 제어를 위한 DOM 요소 참조

// Function to automatically scroll to the bottom whenever a message is added
// 대화가 추가될 때마다 스크롤을 항상 맨 아래로 내리는 함수
const scrollToBottom = async () => {
  await nextTick() // Wait briefly until the DOM is updated / DOM이 업데이트될 때까지 잠시 대기

  if (messageList.value) messageList.value.scrollTop = messageList.value.scrollHeight // Force scroll to the bottom / 스크론 최하단으로 강제 이동
}

// Logic executed automatically when Vue component appears on screen (Mounted): Restore past chat history
// Vue 컴포넌트가 화면에 나타날 때(Mounted) 지동으로 실행되는 로직: 과거 대화 기록 복원
onMounted(async () => {
  try {
    // Call backend API to request past logs saved in PostgreSQL
    // 백엔드 API를 호출하여 PostgreSQL에 저장돤 과거 로그를 요청
    const response = await fetch('/api/chat/history')

    if (response.ok) {
      const historyData = await response.json()

      // Transplant the array fetched from DB directly into the frontend message list
      // DB에서 가져온 배열을 프론트엔드 메시지 리스트에 그대로 이식
      messages.value = historyData

      // Scroll to the bottom after loading history
      // 기록 로드 후 스크롤을 최하단으로 이동
      scrollToBottom()
      console.log('[PostgreSQL] History retore compplete. / 과거 대화 기록 복원 완료.')
    } else {
      console.error('Failed to load history: / 기록 로드 실패: ', response.statusText)
    }
  } catch (error) {
    console.error('Network error (History load failed): / 네트워크 에러 (과거 기록 불러오기 실패): ', error)
  }
})

// Main chat function executed when user clicks send button or presses enter
// 사용자가 전송 버튼을 누르거나 엔터를 쳤을 때 실행되는 메인 채팅 함수
const sendMessage = async () => {
  // Ignore of input is empty or AI is already replying (loading)
  // 입력값이 비어있거나, 이미 AI가 답변 중(로딩)이라면 무시
  if (!userInput.value.trim() || isLoading.value) return

  const prompt = userInput.value

  // 1. Append user message to screen / 1. 내 질문 화면에 추가
  messages.value.push({
    role: 'user',
    content: prompt
  })

  userInput.value = '' // Clear input field / 입력창 초기화
  isLoading.value = true // Turn on loading state / 로딩 상태 켜기

  // 2. Create an empty message object where AI response will be filled in real-time (pre-reflect on screen)
  // 2. AI 답변이 실시간으로 채워질 빈 메시지 객체 생성 (화면에 선 반영)
  const aiMessage = {
    role: 'ai',
    content: ''
  }

  messages.value.push(aiMessage)
  scrollToBottom()

  try {
    // 3. POST streaming request using Fetch API (Send question to FastAPI backend)
    // 3. Fetch API를 이용한 POST 스트리밍 요청 (FastAPI 백엔드로 질문 전송)
    const response = await fetch('/api/chat/stream', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        user_input: prompt
      })
    })

    // Error handling for browsers/environments that do not support streams
    // 스트림을 지원하지 않는 브라우저/환경에 대한 에러 처리
    if (!response.body) throw new Error('ReadableStream not supported')

    // 4. Prepare to read data stream (Create a reader to read byte data coming from backend)
    // 4. 데이터 스트림 읽기 준비 (백엔드에서 오는 바이트 데이터를 읽을 리더기 생성)
    const reader = response.body.getReader()
    const decoder = new TextDecoder('utf-8') // Decoder to convert bytes to strings / 바이트를 문자열로 변환할 디코더

    let done = false

    // Keep receiving data in a loop until the stream ends
    // 스트림이 끝날 때까지 계속 반복해서 데이터를 받음
    while (!done) {
      const {
        value,
        done: readerDone
      } = await reader.read()

      done = readerDone

      if (value) {
        // Decode received byte data into human-readable string
        // 넘어온 바이트 데이터를 사람이 읽을 수 있는 문자열로 디코딩
        const chunk = decoder.decode(value, {
          stream: true
        })
        // Split and process as multiple 'data: ...\n\n' events might arrive at once
        // 한 번에 여러 개의 'data: ...\n\n' 이벤트가 올 수 있으므로 분리하여 처리
        const lines = chunk.split('\n\n')

        for (const line of lines) {
          // Check if it starts with 'data: ', which is the SSE standdard specification
          // SSE 표준 규격인 'data: ' 로 시작하는지 확인
          if (line.startsWith('data: ')) {
            const dataStr = line.substring(6) // Remove 'data: ' text / 'data: ' 글자 잘라내기

            try {
              const jsonData = JSON.parse(dataStr) // Convert to JSON object / JSON 객체로 변환

              if (jsonData.token) {
                // Append text tokens in real-time to create a typing effect on screen
                // 실시간으로 텍스트 토큰을 이어붙여 화면에 타이핑 효과 연출
                aiMessage.content += jsonData.token

                scrollToBottom() // Keep scroll at bottom as text is added / 글자가 추가될 때마다 스크롤을 맨 아래로 유지
              }
            } catch (err) {
              console.error('JSON parsing error: / JSON 파싱 에러: ', err)
            }
          }
        }
      }
    }
  } catch (error) {
    aiMessage.content = 'Error occurred during server communication. / 서버 통신 중 오류가 발생했습니다.'

    console.error(error)
  } finally {
    isLoading.value = false // Release loading state when all communication ends / 모든 통신이 끝나면 로딩 상태 해제
  }
}
</script>

<style scoped>
/* Full screen background and layout settings / 화면 전체 배경 및 레이아웃 설정 */
.chat-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100vh;
  background-color: #f0f2f5;
  padding: 20px;
  box-sizing: border-box;
}

/* Chatbot main box size and structure / 챗봇 메인 박스 크기 및 구조 */
.chat-box {
  width: 100%;
  max-width: 600px;
  display: flex;
  flex-direction: column;
}

/* Area where message list is rendered (Scroll generation) / 메시지 목록이 렌더링 되는 영역 (스크롤 생성) */
.message-list {
  height: 500px;
  overflow-y: auto;
  padding: 10px;
  background: #fafafa;
  margin-bottom: 15px;
  border-radius: 4px;
}

/* Individual message row container / 개별 메시지 행 컨테이너 */
.message-item {
  display: flex;
  margin-bottom: 10ox;
}

/* User messages aligned to the right / 사용자 메시지는 우측 정렬 */
.message-item.user {
  justify-content: flex-end;
}

/* AI messages aligned to the left / AI 메시지는 좌측 정렬 */
.message-item.ai {
  justify-content: flex-start;
}

/* Common chat bubble design / 공통 말풍선 디자인 */
.message-bubble {
  max-width: 80%;
  padding: 10px 14px;
  border-radius: 8px;
  line-height: 1.5;
  word-break: break-word;
  /* Auto word break for long text / 긴 텍스트 자동 줄바꿈 */
}

/* User bubble color and shape / 사용자 말풍선 색상 및 형태 */
.user .message-bubble {
  background-color: #409EFF;
  /* Element Plus default blue / Element Plus 기본 파란색 */
  color: white;
  border-bottom-right-radius: 0;
  /* Right bottom tail processing / 우측 하단 꼬리 처리 */
}

/* AU bubble color and shape / AI 말풍선 색상 및 형태 */
.ai .message-bubble {
  background-color: white;
  color: #333;
  border: 1px solid #ebeef5;
  border-bottom-left-radius: 0;
  /* Left bottom tail processing / 좌측 하단 꼬리 처리 */
}

/* Bottom input form area / 하단 입력 폼 영역 */
.input-area {
  display: flex;
}
</style>