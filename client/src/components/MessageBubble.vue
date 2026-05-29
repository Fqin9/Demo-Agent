<script setup lang="ts">
import { computed } from "vue";

import type { ChatMessage } from "@/types";

const props = defineProps<{
  message: ChatMessage;
}>();

const meta = computed(() => {
  if (props.message.role === "user") {
    return { label: "你", icon: "mdi-account-outline" };
  }

  if (props.message.role === "assistant") {
    return { label: "Agent", icon: "mdi-robot-outline" };
  }

  return { label: "系统", icon: "mdi-information-outline" };
});
</script>

<template>
  <div class="message-row" :class="message.role">
    <div class="message-bubble">
      <div class="message-meta">
        <v-icon :icon="meta.icon" size="16" />
        <span>{{ meta.label }}</span>
      </div>
      <div class="message-content">{{ message.content }}</div>
    </div>
  </div>
</template>
