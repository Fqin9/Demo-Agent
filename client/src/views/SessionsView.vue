<script setup lang="ts">
import SessionList from "@/components/SessionList.vue";
import { createNewSession } from "@/stores/agent";
</script>

<template>
  <div class="view-page">
    <header class="view-header">
      <div>
        <div class="section-title">Sessions</div>
        <h2>会话</h2>
      </div>
      <v-btn color="primary" prepend-icon="mdi-plus" variant="flat" @click="createNewSession">
        新会话
      </v-btn>
    </header>

    <SessionList />
  </div>
</template>
