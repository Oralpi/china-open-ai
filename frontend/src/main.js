// Import the core function to create a Vue 3 application instance
// Vue 3 애플리케이션 인스턴스 생성을 위한 코어 함수 임포트
import { createApp } from "vue";
// Import the root component
// 최상위 루트 컴포넌트 임포트
import App from "./App.vue";
// Import Element Plus, a widely used standard UI framework in the Chinese tech market
// 중국 테크 시장에서 널리 쓰이는 표준 UI 프레임워크 Element Plus 임포트
import ElementPlus from "element-plus";
// Import the default CSS stylesheet so Element Plus components render correctly
// Element Plus의 컴포넌트들이 정상적으로 보이도록 기본 CSS 스타일시트 임포트
import "element-plus/dist/index.css";

// Create a new Vue application object based on App.vue
// App.vue를 기반으로 새로운 Vue 애플리케이션 객체 생성
const app = createApp(App);

// Register the Element Plus plugin globally so its UI tags can be used anywhere in the app
// Element Plus 플러그인을 앱 전체에 전역으로 등록하여 어디서든 UI 태그 사용 가능하도록 설정
app.use(ElementPlus);
// Mount the Vue app to the DOM (<div id="app"> in index.html) to start rendering
// 실제 브라우저 화면(index.html의 <div id="app">)에 Vue 앱을 부착(Mount)하여 렌더링 시작
app.mount("#app");
