<script setup lang="ts">
import { computed, nextTick, onMounted, ref, watch } from "vue";

import MessageBubble from "@/components/MessageBubble.vue";
import TraceList from "@/components/TraceList.vue";
import { agentState, sendMessage } from "@/stores/agent";

const draft = ref("");
const messageList = ref<HTMLElement | null>(null);

const canSend = computed(() => draft.value.trim().length > 0 && !agentState.isSending);

async function scrollToBottom(): Promise<void> {
  await nextTick();
  if (messageList.value) {
    messageList.value.scrollTop = messageList.value.scrollHeight;
  }
}

async function handleSend(): Promise<void> {
  if (!canSend.value) {
    return;
  }

  const content = draft.value;
  draft.value = "";
  await sendMessage(content);
  await scrollToBottom();
}

watch(
  () => agentState.messages.length,
  () => {
    void scrollToBottom();
  },
);

onMounted(() => {
  void scrollToBottom();
});
</script>

<template>
  <div class="chat-route">
    <section class="chat-surface" aria-label="对话">
      <div ref="messageList" class="message-list">
        <MessageBubble
          v-for="(message, index) in agentState.messages"
          :key="`${message.role}-${index}`"
          :message="message"
        />
      </div>

      <v-form class="composer" @submit.prevent="handleSend">
        <v-textarea
          v-model="draft"
          auto-grow
          class="composer-input"
          density="comfortable"
          :disabled="agentState.isSending"
          hide-details
          max-rows="5"
          placeholder="输入任务"
          rows="2"
          @keydown.ctrl.enter.prevent="handleSend"
          @keydown.meta.enter.prevent="handleSend"
        />
        <v-btn
          class="send-btn"
          color="primary"
          :disabled="!canSend"
          :loading="agentState.isSending"
          prepend-icon="mdi-send"
          size="large"
          type="submit"
          variant="flat"
        >
          发送
        </v-btn>
      </v-form>
    </section>

    <aside class="desktop-trace" aria-label="ReAct">
      <div class="panel-heading">
        <div>
          <div class="section-title">ReAct</div>
          <h2>工具轨迹</h2>
        </div>
        <v-btn icon="mdi-arrow-expand" size="small" to="/trace" variant="text" />
      </div>
      <TraceList />
    </aside>
  </div>
</template>
