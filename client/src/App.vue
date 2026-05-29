<script setup lang="ts">
import { computed, onMounted, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useDisplay } from "vuetify";

import SessionList from "@/components/SessionList.vue";
import ToolList from "@/components/ToolList.vue";
import { agentState, boot, createNewSession } from "@/stores/agent";

const route = useRoute();
const router = useRouter();
const { mdAndDown } = useDisplay();
const drawer = ref(true);

const navItems = [
  { title: "对话", icon: "mdi-message-text-outline", to: "/chat" },
  { title: "会话", icon: "mdi-history", to: "/sessions" },
  { title: "工具", icon: "mdi-tools", to: "/tools" },
  { title: "ReAct", icon: "mdi-transit-connection-variant", to: "/trace" },
];

const statusColor = computed(() => (agentState.connection.ok ? "success" : "error"));

watch(
  mdAndDown,
  (isCompact) => {
    drawer.value = !isCompact;
  },
  { immediate: true },
);

onMounted(() => {
  void boot();
});

async function go(to: string): Promise<void> {
  await router.push(to);
  if (mdAndDown.value) {
    drawer.value = false;
  }
}

async function handleNewSession(): Promise<void> {
  await createNewSession();
  await go("/chat");
}

function handleSessionSelected(): void {
  void go("/chat");
}
</script>

<template>
  <v-app>
    <v-app-bar class="app-bar" color="surface" flat height="72">
      <v-app-bar-nav-icon class="d-lg-none" @click="drawer = !drawer" />

      <div class="brand">
        <div class="brand-mark">DA</div>
        <div class="brand-copy">
          <h1>Demo Agent</h1>
          <v-chip
            class="status-chip"
            :color="statusColor"
            size="small"
            variant="tonal"
          >
            {{ agentState.connection.text }}
          </v-chip>
        </div>
      </div>

      <v-spacer />

      <div class="top-nav d-none d-md-flex">
        <v-btn
          v-for="item in navItems"
          :key="item.to"
          :color="route.path === item.to ? 'primary' : undefined"
          :prepend-icon="item.icon"
          :variant="route.path === item.to ? 'tonal' : 'text'"
          @click="go(item.to)"
        >
          {{ item.title }}
        </v-btn>
      </div>

      <v-btn
        aria-label="新会话"
        class="new-session-btn"
        color="primary"
        prepend-icon="mdi-plus"
        :loading="agentState.isCreatingSession"
        variant="flat"
        @click="handleNewSession"
      >
        新会话
      </v-btn>
    </v-app-bar>

    <v-navigation-drawer
      v-model="drawer"
      class="app-drawer"
      :permanent="!mdAndDown"
      :temporary="mdAndDown"
      width="320"
    >
      <div class="drawer-section">
        <div class="section-title">路由</div>
        <v-list density="comfortable" nav>
          <v-list-item
            v-for="item in navItems"
            :key="item.to"
            :active="route.path === item.to"
            :prepend-icon="item.icon"
            :title="item.title"
            @click="go(item.to)"
          />
        </v-list>
      </div>

      <v-divider />

      <div class="drawer-section">
        <div class="section-title">会话</div>
        <SessionList compact @selected="handleSessionSelected" />
      </div>

      <v-divider />

      <div class="drawer-section">
        <div class="section-title">工具</div>
        <ToolList compact />
      </div>
    </v-navigation-drawer>

    <v-main class="app-main">
      <router-view />
    </v-main>
  </v-app>
</template>
