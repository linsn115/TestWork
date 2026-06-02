<template>
  <div class="shell">
    <aside class="sidebar">
      <div class="brand">
        <div class="brand-kicker">质量工作台</div>
        <h1 class="brand-title">自动化测试平台</h1>
        <p class="brand-copy">
          围绕需求、评审、测试资产、执行、缺陷和报告构建的一体化中文工作台。
        </p>
      </div>
      <nav class="nav-group">
        <RouterLink
          v-for="item in navItems"
          :key="item.to"
          :to="item.to"
          custom
          v-slot="{ href, navigate, isExactActive }"
        >
          <a :href="href" class="nav-card" :class="{ 'is-active': isExactActive }" @click="navigate">
            <div class="nav-card-title">{{ item.title }}</div>
            <div class="nav-card-copy">{{ item.copy }}</div>
          </a>
        </RouterLink>
      </nav>
    </aside>
    <main class="content">
      <div
        v-if="workspace.actionMessage"
        class="notice-bar"
        :class="`is-${workspace.actionTone ?? 'success'}`"
      >
        <span>{{ workspace.actionMessage }}</span>
        <button class="notice-close" type="button" aria-label="关闭提示" @click="workspace.clearActionFeedback">
          ×
        </button>
      </div>
      <RouterView />
    </main>
  </div>
</template>

<script setup lang="ts">
import { useWorkspaceStore } from "@/stores/workspace";

const workspace = useWorkspaceStore();

const navItems = [
  { to: "/", title: "总览", copy: "查看平台指标、主流程和当前交付健康度。" },
  { to: "/projects", title: "项目", copy: "管理项目边界、负责人和需求覆盖范围。" },
  { to: "/requirements", title: "需求", copy: "查看需求版本、基线、评审和关联测试资产。" },
  { to: "/reviews", title: "评审", copy: "跟踪评审任务、评论、问题项和结论。" },
  { to: "/assets", title: "测试资产", copy: "管理测试点、测试用例和生成版本。" },
  { to: "/delivery", title: "交付", copy: "查看执行计划、缺陷和质量报告。" },
];
</script>
