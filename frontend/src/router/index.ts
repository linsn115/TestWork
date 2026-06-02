import { createRouter, createWebHistory } from "vue-router";

const AppShell = () => import("@/layouts/AppShell.vue");
const DashboardView = () => import("@/views/DashboardView.vue");
const ProjectsView = () => import("@/views/ProjectsView.vue");
const RequirementsView = () => import("@/views/RequirementsView.vue");
const ReviewsView = () => import("@/views/ReviewsView.vue");
const TestAssetsView = () => import("@/views/TestAssetsView.vue");
const DeliveryView = () => import("@/views/DeliveryView.vue");

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: "/",
      component: AppShell,
      children: [
        { path: "", name: "dashboard", component: DashboardView },
        { path: "projects", name: "projects", component: ProjectsView },
        { path: "requirements", name: "requirements", component: RequirementsView },
        { path: "reviews", name: "reviews", component: ReviewsView },
        { path: "assets", name: "assets", component: TestAssetsView },
        { path: "delivery", name: "delivery", component: DeliveryView },
      ],
    },
  ],
});
