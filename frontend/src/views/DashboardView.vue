<template>
  <div>
    <header class="content-head">
      <div class="headline">
        <h2 class="headline-title">平台总览</h2>
        <p class="headline-copy">
          当前工作台已经接入稳定的后端资源，覆盖项目、需求、评审、测试资产、执行、缺陷和报告。
        </p>
      </div>
      <div class="headline-badge">
        <div class="metric-label">同步状态</div>
        <div class="metric-value">{{ workspace.loading ? "同步中" : "已连接" }}</div>
        <div class="metric-note">
          {{ workspace.error ? workspace.error : "后端 API 资源已加载到当前工作台。" }}
        </div>
      </div>
    </header>

    <section class="metric-grid">
      <article class="metric-card">
        <div class="metric-label">项目</div>
        <div class="metric-value">{{ workspace.projects.length }}</div>
        <div class="metric-note">当前纳入平台统一管理的项目数量。</div>
      </article>
      <article class="metric-card">
        <div class="metric-label">需求</div>
        <div class="metric-value">{{ workspace.requirements.length }}</div>
        <div class="metric-note">已经进入平台主链路的需求和活动版本数量。</div>
      </article>
      <article class="metric-card">
        <div class="metric-label">测试资产</div>
        <div class="metric-value">{{ workspace.totalAssets }}</div>
        <div class="metric-note">测试点和测试用例的合计数量。</div>
      </article>
      <article class="metric-card">
        <div class="metric-label">交付项</div>
        <div class="metric-value">
          {{ workspace.executionJobs.length + workspace.bugs.length + workspace.reports.length }}
        </div>
        <div class="metric-note">执行任务、缺陷和报告的合计数量。</div>
      </article>
    </section>

    <section class="panel-grid" style="margin-top: 18px;">
      <div class="wide-panel stack">
        <ResourceSection
          title="评审链路"
          copy="查看最近的评审任务、问题项和当前结论。"
          :count="workspace.reviews.length"
          :items="reviewCards"
        />
      </div>
      <div class="side-panel stack">
        <section class="panel">
          <h2 class="panel-title">当前推进方向</h2>
          <p class="panel-copy">
            后端接口已经稳定，前端工作台正在进一步收敛为轻量、统一、全中文的表格操作界面。
          </p>
        </section>
        <section class="panel">
          <h2 class="panel-title">已接入资源</h2>
          <p class="panel-copy">
            `projects`、`requirements`、`review-tasks`、`test-points`、`test-cases`、`executions`、`bugs`、`reports`
          </p>
        </section>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted } from "vue";

import ResourceSection from "@/components/ResourceSection.vue";
import { useWorkspaceStore } from "@/stores/workspace";

const workspace = useWorkspaceStore();

onMounted(() => {
  if (!workspace.projects.length && !workspace.loading) {
    void workspace.bootstrap();
  }
});

const reviewCards = computed(() =>
  workspace.reviews.slice(0, 6).map((item) => ({
    id: item.review_task_id,
    title: item.title,
    badge: item.status,
    meta: `需求 #${item.requirement_id}`,
    copy: item.conclusion ? `结论：${item.conclusion}` : "当前仍在等待最终评审结论。",
  })),
);
</script>
