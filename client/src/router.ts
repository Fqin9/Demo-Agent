import { createRouter, createWebHashHistory } from "vue-router";

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    {
      path: "/",
      redirect: "/chat",
    },
    {
      path: "/chat",
      name: "chat",
      component: () => import("@/views/ChatView.vue"),
    },
    {
      path: "/sessions",
      name: "sessions",
      component: () => import("@/views/SessionsView.vue"),
    },
    {
      path: "/tools",
      name: "tools",
      component: () => import("@/views/ToolsView.vue"),
    },
    {
      path: "/trace",
      name: "trace",
      component: () => import("@/views/TraceView.vue"),
    },
  ],
});

export default router;
