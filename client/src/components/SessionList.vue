<script setup lang="ts">
import { computed } from "vue";

import { agentState, removeSession, selectSession } from "@/stores/agent";
import type { SessionInfo } from "@/types";

const props = defineProps<{
  compact?: boolean;
}>();

const emit = defineEmits<{
  selected: [];
}>();

const sessions = computed(() => agentState.sessions);

function formatTime(value: string): string {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) {
    return "";
  }

  return new Intl.DateTimeFormat("zh-CN", {
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
  }).format(date);
}

async function handleSelect(session: SessionInfo): Promise<void> {
  await selectSession(session.session_id);
  emit("selected");
}

async function handleDelete(session: SessionInfo): Promise<void> {
  await removeSession(session.session_id);
}
</script>

<template>
  <div v-if="sessions.length" class="session-list" :class="{ compact: props.compact }">
    <v-list density="compact" lines="two">
      <v-list-item
        v-for="session in sessions"
        :key="session.session_id"
        :active="session.session_id === agentState.sessionId"
        class="session-item"
        color="primary"
        @click="handleSelect(session)"
      >
        <template #prepend>
          <v-avatar color="primary" size="32" variant="tonal">
            <v-icon icon="mdi-message-text-outline" size="18" />
          </v-avatar>
        </template>

        <v-list-item-title>{{ session.title || "未命名会话" }}</v-list-item-title>
        <v-list-item-subtitle>
          {{ session.message_count }} 条消息 · {{ formatTime(session.updated_at) }}
        </v-list-item-subtitle>

        <template v-if="!props.compact" #append>
          <v-btn
            aria-label="删除会话"
            icon="mdi-delete-outline"
            size="small"
            variant="text"
            @click.stop="handleDelete(session)"
          />
        </template>
      </v-list-item>
    </v-list>
  </div>

  <v-sheet v-else class="empty-state" color="transparent">
    暂无会话
  </v-sheet>
</template>
