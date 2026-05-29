import "@mdi/font/css/materialdesignicons.css";
import "vuetify/styles";
import "./styles/main.css";

import { createApp } from "vue";
import { createVuetify } from "vuetify";
import * as components from "vuetify/components";
import * as directives from "vuetify/directives";
import { aliases, mdi } from "vuetify/iconsets/mdi";

import App from "./App.vue";
import router from "./router";

const vuetify = createVuetify({
  components,
  directives,
  icons: {
    defaultSet: "mdi",
    aliases,
    sets: { mdi },
  },
  defaults: {
    VBtn: {
      rounded: "sm",
    },
    VCard: {
      rounded: "sm",
      elevation: 0,
    },
    VSheet: {
      rounded: "sm",
      elevation: 0,
    },
    VTextField: {
      variant: "outlined",
    },
    VTextarea: {
      variant: "outlined",
    },
  },
  theme: {
    defaultTheme: "demoLight",
    themes: {
      demoLight: {
        dark: false,
        colors: {
          background: "#f6f8fb",
          surface: "#ffffff",
          primary: "#1a73e8",
          secondary: "#0f9d58",
          error: "#c5221f",
          warning: "#fbbc04",
          info: "#0b8043",
          success: "#0f9d58",
        },
      },
    },
  },
});

createApp(App).use(router).use(vuetify).mount("#app");
